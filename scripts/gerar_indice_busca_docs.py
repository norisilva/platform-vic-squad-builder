"""Gerador deterministico do indice de busca de docs/, SPEC-054.

Le cada docs/*.html, faz backfill de id em heading h1 a h3 que ainda nao
tem id, e escreve docs/assets/search-index.js com o indice extraido,
campo normalizado sem diacritico junto de cada campo original, pra
casar consulta digitada sem acento contra conteudo com acento, decisao
de SPEC-049. So biblioteca padrao, sem BeautifulSoup nem lxml, mesmo
principio de scripts/specs_readme_gerador.py, parser burro de proposito
via regex, nunca reconstroi o documento inteiro, so substitui a
abertura do heading que precisa ganhar id.

Uso:
    python scripts/gerar_indice_busca_docs.py            # dry-run, so mostra diff, nao grava nada
    python scripts/gerar_indice_busca_docs.py --write     # aplica backfill de id e grava o indice real
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"
INDEX_PATH = DOCS_DIR / "assets" / "search-index.js"

PAGINAS = [
    "index.html",
    "comece-aqui.html",
    "instalacao.html",
    "arquitetura.html",
    "fronteiras.html",
    "catracas.html",
    "guia-do-usuario.html",
    "visao-1.0.html",
]

HEADING_RE = re.compile(r"<h([1-3])([^>]*)>(.*?)</h\1>", re.DOTALL | re.IGNORECASE)
ID_ATTR_RE = re.compile(r'\bid\s*=\s*"([^"]*)"', re.IGNORECASE)
TAG_RE = re.compile(r"<[^>]+>")
TITLE_RE = re.compile(r"<title>(.*?)</title>", re.DOTALL | re.IGNORECASE)
P_LI_RE = re.compile(r"<(?:p|li)[^>]*>(.*?)</(?:p|li)>", re.DOTALL | re.IGNORECASE)
CORTE_RE = re.compile(r"<script\b|<footer\b|</body\b", re.IGNORECASE)

MAX_SNIPPET = 240


def normalizar(texto):
    """Remove diacritico e baixa caixa, preservando posicao caractere a caractere.

    Decompoe pra forma NFD e descarta marca de combinacao, categoria Mn,
    mesma transformacao replicada em JavaScript em docs/assets/search.js.
    Precisa ficar identica nos dois lados, senao indice gerado aqui e
    consulta normalizada no navegador nunca batem. A transformacao
    preserva o comprimento e a posicao de cada caractere em relacao ao
    texto original, todo acento do portugues decompoe em exatamente uma
    letra base mais uma marca, nunca mais de uma letra, e por isso o
    indice de destaque calculado sobre o texto normalizado continua
    valido quando aplicado de volta sobre o texto original com acento.
    """
    decomposto = unicodedata.normalize("NFD", texto)
    sem_diacritico = "".join(c for c in decomposto if unicodedata.category(c) != "Mn")
    return sem_diacritico.lower()


def slugify(texto, usados):
    """Gera slug deterministico pra id de heading, desempata contra colisao."""
    base = re.sub(r"[^a-z0-9]+", "-", normalizar(texto)).strip("-") or "secao"
    slug = base
    contador = 2
    while slug in usados:
        slug = f"{base}-{contador}"
        contador += 1
    usados.add(slug)
    return slug


def coletar_ids_existentes(texto_bruto):
    return set(m.group(1) for m in ID_ATTR_RE.finditer(texto_bruto))


def texto_visivel(fragmento_html):
    """Remove tag e entidade HTML de um fragmento, sobra so texto legivel.

    Usado tanto pra extrair o texto de um heading, que pode ter um icone
    SVG inline antes do texto de verdade, quanto pro corpo de paragrafo.
    """
    sem_tag = TAG_RE.sub(" ", fragmento_html)
    return re.sub(r"\s+", " ", html.unescape(sem_tag)).strip()


def extrair_snippet(corpo_bruto):
    """Extrai o trecho de corpo indexavel entre um heading e o proximo.

    Prefere o texto de dentro de <p> e <li>, ignora nav, script e
    footer que por acaso sobrem na janela de corte. Cai pro texto puro
    da janela inteira sem tag so quando nenhum <p>/<li> aparece.
    """
    corte = CORTE_RE.search(corpo_bruto)
    janela = corpo_bruto[: corte.start()] if corte else corpo_bruto
    blocos = P_LI_RE.findall(janela)
    if blocos:
        partes = [texto_visivel(b) for b in blocos]
        texto = " ".join(p for p in partes if p)
    else:
        texto = texto_visivel(janela)
    if len(texto) > MAX_SNIPPET:
        texto = texto[:MAX_SNIPPET].rsplit(" ", 1)[0] + "..."
    return texto


def processar_pagina(nome_arquivo, original):
    """Retorna (html_novo, mudou, secoes) pra uma pagina de docs/ ja lida."""
    ids_usados = coletar_ids_existentes(original)
    mudou = False

    def substituir_heading(m):
        nonlocal mudou
        nivel, attrs, interno = m.group(1), m.group(2), m.group(3)
        if ID_ATTR_RE.search(attrs):
            return m.group(0)
        slug = slugify(texto_visivel(interno), ids_usados)
        mudou = True
        return f'<h{nivel}{attrs} id="{slug}">{interno}</h{nivel}>'

    novo_html = HEADING_RE.sub(substituir_heading, original)

    titulo_match = TITLE_RE.search(novo_html)
    titulo_pagina = texto_visivel(titulo_match.group(1)) if titulo_match else nome_arquivo

    secoes = []
    matches = list(HEADING_RE.finditer(novo_html))
    for i, m in enumerate(matches):
        attrs, interno = m.group(2), m.group(3)
        id_attr = ID_ATTR_RE.search(attrs)
        heading_id = id_attr.group(1) if id_attr else slugify(texto_visivel(interno), ids_usados)
        heading_texto = texto_visivel(interno)
        inicio_corpo = m.end()
        fim_corpo = matches[i + 1].start() if i + 1 < len(matches) else len(novo_html)
        snippet = extrair_snippet(novo_html[inicio_corpo:fim_corpo])
        secoes.append(
            {
                "page": nome_arquivo,
                "pageTitle": titulo_pagina,
                "id": heading_id,
                "heading": heading_texto,
                "text": snippet,
                "pageTitleNorm": normalizar(titulo_pagina),
                "headingNorm": normalizar(heading_texto),
                "textNorm": normalizar(snippet),
            }
        )

    return novo_html, mudou, secoes


def main():
    # Console do Windows as vezes abre stdout numa codepage que nao e utf-8,
    # o que corrompe acento na impressao do diff de dry-run mesmo com o
    # arquivo lido e gravado em utf-8 corretamente. reconfigure existe desde
    # Python 3.7, sem risco pra quem ja roda em ambiente utf-8 nativo.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--write",
        action="store_true",
        help="Aplica o backfill de id em docs/*.html e grava o indice real. Sem essa flag roda em modo dry-run, so mostra diff, nao grava nada.",
    )
    args = parser.parse_args()

    algo_mudou = False
    todas_secoes = []

    for nome in PAGINAS:
        caminho = DOCS_DIR / nome
        if not caminho.exists():
            print(f"aviso, pagina nao encontrada, {caminho}", file=sys.stderr)
            continue
        original = caminho.read_text(encoding="utf-8")
        novo_html, mudou, secoes = processar_pagina(nome, original)
        todas_secoes.extend(secoes)
        if mudou:
            algo_mudou = True
            if args.write:
                caminho.write_text(novo_html, encoding="utf-8")
                print(f"escrito, id novo gravado em {nome}")
            else:
                diff = difflib.unified_diff(
                    original.splitlines(keepends=True),
                    novo_html.splitlines(keepends=True),
                    fromfile=f"a/{nome}",
                    tofile=f"b/{nome}",
                )
                sys.stdout.writelines(diff)

    if not args.write:
        print(f"\ndry-run, {len(todas_secoes)} secao indexavel encontrada em {len(PAGINAS)} pagina.")
        if algo_mudou:
            print("existe id novo proposto acima, rode de novo com --write pra aplicar e gerar o indice real.")
        else:
            print("nenhum id novo necessario, todo heading ja tem id, rode com --write pra gerar o indice real mesmo assim.")
        return

    corpo_js = json.dumps(todas_secoes, ensure_ascii=False, indent=2)
    conteudo = (
        "// Gerado por scripts/gerar_indice_busca_docs.py, SPEC-054.\n"
        "// Nao editar a mao, rode o gerador de novo depois de mudar docs/*.html.\n"
        f"window.SEARCH_INDEX = {corpo_js};\n"
    )
    INDEX_PATH.write_text(conteudo, encoding="utf-8")
    print(f"indice gravado em {INDEX_PATH.relative_to(REPO_ROOT)}, {len(todas_secoes)} secao de {len(PAGINAS)} pagina.")


if __name__ == "__main__":
    main()
