"""Parser deterministico do formulario de processo da persona vic-biz, SPEC-030.

Nunca roda LLM. So enxerga o formulario ja preenchido em disco. A funcao
validar implementa em codigo puro Python as mesmas regras publicadas em
schemas/processo.schema.json, hand-rolled, sem dependencia da biblioteca
jsonschema, mesmo principio de scripts/brd_parser.py, Estagio 1. Formulario
invalido produz linhas PENDENTE e nunca escreve nada em disco. Formulario
valido produz processo.json, processo.md e processo.mmd deterministicos,
o mesmo dicionario sempre produz o mesmo trio de arquivos, byte a byte.

Dependencia dura, so roda se .squad/planning/discovery/<slug>/brd.json ja
existir. O processo reusa o slug do BRD por design, nunca gera slug
proprio, entao a colisao silenciosa de slug do Achado 2 de SPEC-029 nao
existe aqui por construcao, ha teste de regressao explicito confirmando.

Decisoes de design fechadas por esta SPEC, documentadas aqui porque o
texto da SPEC pedia decisao explicita em vez de suposicao silenciosa

- Passo tipo inicio usa o campo proximo do mesmo jeito que tipo acao,
  um unico sucessor obrigatorio. Passo tipo fim nunca usa proximo, e o
  fim do caminho.
- Passo tipo decisao com proximo_se_sim ou proximo_se_nao vazio vira
  PENDENTE obrigatorio. Nunca assume caminho implicito pro proximo
  passo sequencial, mesma filosofia de "nunca inventa" que rege toda
  regra desta persona.
- Ciclo no grafo, passo A aponta pra B que aponta de volta pra A, e
  aceito, nao e erro de validacao. BPMN real permite loop de
  retrabalho. O renderer nunca percorre o grafo recursivamente, so
  enumera a lista plana de passos e emite uma aresta por proximo
  declarado, entao um ciclo nunca pode causar recursao infinita, por
  construcao, nao por checagem em tempo de execucao.

Uso
    python processo_parser.py <arquivo_form> --slug <slug-do-brd> --out-dir .squad/planning/discovery
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Import de modulo irmao antes de qualquer escrita em disco, de proposito.
# Falha de import, render_bpmn_mermaid.py ausente ou quebrado, precisa
# derrubar o processo inteiro antes que processo.json ou processo.md
# cheguem a existir, senao artefato parcial fica no disco.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_bpmn_mermaid import renderizar_mermaid  # noqa: E402
from formulario_parser_common import (  # noqa: E402
    extrair_bloco_unico,
    extrair_todos_blocos,
    parse_chave_valor,
    remover_blocos,
)

TIPOS_VALIDOS = ["inicio", "acao", "decisao", "fim"]
TIPOS_FLUXO_VALIDOS = ["as-is", "to-be"]
CAMPOS_CONHECIDOS_PASSO = {"id", "tipo", "ator", "descricao", "proximo", "proximo_se_sim", "proximo_se_nao"}
RE_RAIA_VALIDA = re.compile(r"^[a-zA-Z0-9_-]+$")
RE_ID_VALIDO = re.compile(r"^[a-zA-Z0-9_-]+$")
RAIAS_RESERVADAS = {"end"}


def parse_form(texto: str) -> dict:
    """Le o formulario e devolve um dict cru, sem aplicar nenhuma regra de negocio.

    Campo ausente vira string vazia no dict cru, a funcao validar e a
    unica responsavel por decidir o que e obrigatorio pra cada tipo de
    passo, mesma separacao de brd_parser.py.
    """
    corpo = extrair_bloco_unico(texto, "PROCESSO_FORM_INICIO", "PROCESSO_FORM_FIM")
    if corpo is None:
        return {"_erro_estrutural": "bloco PROCESSO_FORM_INICIO/PROCESSO_FORM_FIM nao encontrado"}

    blocos_ator = extrair_todos_blocos(corpo, "ATOR_INICIO", "ATOR_FIM")
    blocos_passo = extrair_todos_blocos(corpo, "PASSO_INICIO", "PASSO_FIM")
    blocos_regra = extrair_todos_blocos(corpo, "REGRA_INICIO", "REGRA_FIM")

    corpo_escalar = remover_blocos(corpo, "ATOR_INICIO", "ATOR_FIM")
    corpo_escalar = remover_blocos(corpo_escalar, "PASSO_INICIO", "PASSO_FIM")
    corpo_escalar = remover_blocos(corpo_escalar, "REGRA_INICIO", "REGRA_FIM")
    dados_planos = parse_chave_valor(corpo_escalar)

    dados = {
        "tipo_fluxo": dados_planos.get("tipo_fluxo", "").strip(),
        "atores": [parse_chave_valor(bloco) for bloco in blocos_ator],
        "passos": [parse_chave_valor(bloco) for bloco in blocos_passo],
        "regras": [parse_chave_valor(bloco) for bloco in blocos_regra],
    }
    return dados


def validar(dados: dict) -> list:
    """Retorna lista de linhas PENDENTE, vazia se dados esta completo e valido.

    Mesma forma de brd_parser.validar, funcao pura, checa presenca de
    campo, tipo valido, e integridade de grafo, todo proximo aponta pra
    id que existe, todo ator casa com raia declarada, id de passo e
    raia de ator nunca duplicados.
    """
    if "_erro_estrutural" in dados:
        return [f"PENDENTE: formulario ({dados['_erro_estrutural']})"]

    pendencias = []

    tipo_fluxo = dados.get("tipo_fluxo", "").strip()
    if tipo_fluxo not in TIPOS_FLUXO_VALIDOS:
        pendencias.append(f"PENDENTE: tipo_fluxo ({tipo_fluxo!r}, use um de {TIPOS_FLUXO_VALIDOS})")

    atores = dados.get("atores", [])
    if not atores:
        pendencias.append("PENDENTE: atores (nenhum bloco ATOR_INICIO/ATOR_FIM encontrado, minimo 1)")

    raias_vistas: dict = {}
    for indice, ator in enumerate(atores, start=1):
        nome = ator.get("nome", "").strip()
        raia = ator.get("raia", "").strip()
        if not nome:
            pendencias.append(f"PENDENTE: ator {indice} nome (vazio)")
        if not raia:
            pendencias.append(f"PENDENTE: ator {indice} raia (vazio)")
        elif not RE_RAIA_VALIDA.match(raia):
            pendencias.append(f"PENDENTE: ator {indice} raia ({raia!r}, use so letra, numero, hifen e underscore)")
        elif raia.lower() in RAIAS_RESERVADAS:
            pendencias.append(f"PENDENTE: ator {indice} raia ({raia!r}, palavra reservada do Mermaid, escolha outro valor)")
        elif raia in raias_vistas:
            pendencias.append(f"PENDENTE: raia {raia} duplicada entre ator {raias_vistas[raia]} e ator {indice}")
        else:
            raias_vistas[raia] = indice

    raias_declaradas = set(raias_vistas.keys())

    passos = dados.get("passos", [])
    if len(passos) < 2:
        pendencias.append("PENDENTE: passos (minimo 2, um inicio e um fim, encontrado menos que isso)")

    ids_vistos: dict = {}
    for indice, passo in enumerate(passos, start=1):
        id_passo = passo.get("id", "").strip()
        tipo = passo.get("tipo", "").strip()
        ator = passo.get("ator", "").strip()
        descricao = passo.get("descricao", "").strip()

        if not id_passo:
            pendencias.append(f"PENDENTE: passo {indice} id (vazio)")
        elif not RE_ID_VALIDO.match(id_passo):
            pendencias.append(f"PENDENTE: passo {indice} id ({id_passo!r}, use so letra, numero, hifen e underscore)")
        elif id_passo in ids_vistos:
            pendencias.append(f"PENDENTE: id de passo duplicado ({id_passo!r}, passo {ids_vistos[id_passo]} e passo {indice})")
        else:
            ids_vistos[id_passo] = indice

        if tipo not in TIPOS_VALIDOS:
            pendencias.append(f"PENDENTE: passo {indice} tipo ({tipo!r}, use um de {TIPOS_VALIDOS})")
        if not ator:
            pendencias.append(f"PENDENTE: passo {indice} ator (vazio)")
        elif raias_declaradas and ator not in raias_declaradas:
            pendencias.append(f"PENDENTE: passo {indice} ator ({ator!r}) nao casa com nenhuma raia declarada")
        if not descricao:
            pendencias.append(f"PENDENTE: passo {indice} descricao (vazio)")

        desconhecidos = set(passo.keys()) - CAMPOS_CONHECIDOS_PASSO
        if desconhecidos:
            pendencias.append(f"PENDENTE: passo {indice} campos desconhecidos ({sorted(desconhecidos)})")

        if tipo == "acao" or tipo == "inicio":
            if not passo.get("proximo", "").strip():
                pendencias.append(f"PENDENTE: passo {indice} proximo (vazio, obrigatorio pra tipo {tipo!r})")
        elif tipo == "decisao":
            if not passo.get("proximo_se_sim", "").strip():
                pendencias.append(f"PENDENTE: passo {indice} proximo_se_sim (vazio, obrigatorio pra tipo decisao)")
            if not passo.get("proximo_se_nao", "").strip():
                pendencias.append(f"PENDENTE: passo {indice} proximo_se_nao (vazio, obrigatorio pra tipo decisao)")

    if passos and not any(p.get("tipo", "").strip() == "inicio" for p in passos):
        pendencias.append("PENDENTE: passos (nenhum com tipo inicio, minimo 1 obrigatorio)")
    if passos and not any(p.get("tipo", "").strip() == "fim" for p in passos):
        pendencias.append("PENDENTE: passos (nenhum com tipo fim, minimo 1 obrigatorio)")

    ids_declarados = set(ids_vistos.keys())
    for indice, passo in enumerate(passos, start=1):
        for campo_ref in ("proximo", "proximo_se_sim", "proximo_se_nao"):
            alvo = passo.get(campo_ref, "").strip()
            if alvo and alvo not in ids_declarados:
                pendencias.append(f"PENDENTE: passo {indice} {campo_ref} ({alvo!r}) aponta pra id de passo que nao existe, passo orfao")

    regras = dados.get("regras", [])
    for indice, regra in enumerate(regras, start=1):
        if not regra.get("condicao", "").strip():
            pendencias.append(f"PENDENTE: regra {indice} condicao (vazio)")
        if not regra.get("acao", "").strip():
            pendencias.append(f"PENDENTE: regra {indice} acao (vazio)")

    return pendencias


def normalizar(dados: dict) -> dict:
    """Aplica so normalizacao de formato, nunca decide o que e obrigatorio.

    Chamado apos validar() confirmar dados completos.
    """
    passos_normalizados = []
    for p in dados["passos"]:
        tipo = p["tipo"].strip()
        passo = {
            "id": p["id"].strip(),
            "tipo": tipo,
            "ator": p["ator"].strip(),
            "descricao": p["descricao"].strip(),
        }
        if tipo in ("inicio", "acao"):
            passo["proximo"] = p["proximo"].strip()
        elif tipo == "decisao":
            passo["proximo_se_sim"] = p["proximo_se_sim"].strip()
            passo["proximo_se_nao"] = p["proximo_se_nao"].strip()
        passos_normalizados.append(passo)

    return {
        "tipo_fluxo": dados["tipo_fluxo"].strip(),
        "atores": [
            {"nome": a["nome"].strip(), "raia": a["raia"].strip()}
            for a in dados["atores"]
        ],
        "passos": passos_normalizados,
        "regras": [
            {"condicao": r["condicao"].strip(), "acao": r["acao"].strip()}
            for r in dados["regras"]
        ],
    }


def _escapar_markdown(texto: str) -> str:
    """Escapa o pipe que quebraria coluna de tabela markdown, mesmo risco do Achado 1 de SPEC-029."""
    return texto.replace("|", "\\|")


def renderizar_markdown(dados: dict) -> str:
    """Gera processo.md deterministico a partir do dict normalizado.

    Fluxograma entra tambem aqui, dentro de um bloco cercado por
    ```mermaid, alem de continuar saindo puro em processo.mmd. BUG-010,
    .mmd solto nao renderiza nas extensoes de preview Mermaid mais
    comuns do VSCode, que so ativam sobre bloco cercado dentro de
    markdown. processo.md vira o jeito universal de ver o desenho,
    processo.mmd continua servindo quem consome o Mermaid puro.
    """
    linhas = ["# Processo", "", f"**Tipo de fluxo:** {dados['tipo_fluxo']}", "", "## Atores", "", "| nome | raia |", "|---|---|"]
    linhas.extend(f"| {_escapar_markdown(a['nome'])} | {_escapar_markdown(a['raia'])} |" for a in dados["atores"])
    linhas.append("")

    linhas.append("## Fluxograma")
    linhas.append("")
    linhas.append("```mermaid")
    linhas.append(renderizar_mermaid(dados).rstrip("\n"))
    linhas.append("```")
    linhas.append("")

    linhas.append("## Passos")
    linhas.append("")
    linhas.append("| id | tipo | ator | descricao | proximo |")
    linhas.append("|---|---|---|---|---|")
    for p in dados["passos"]:
        if p["tipo"] == "decisao":
            proximo = f"sim -> {p['proximo_se_sim']}, nao -> {p['proximo_se_nao']}"
        elif p["tipo"] == "fim":
            proximo = "-"
        else:
            proximo = p["proximo"]
        linhas.append(
            f"| {_escapar_markdown(p['id'])} | {p['tipo']} | {_escapar_markdown(p['ator'])} | "
            f"{_escapar_markdown(p['descricao'])} | {_escapar_markdown(proximo)} |"
        )
    linhas.append("")

    linhas.append("## Regras de Negocio")
    linhas.append("")
    if dados["regras"]:
        linhas.append("| condicao | acao |")
        linhas.append("|---|---|")
        linhas.extend(f"| {_escapar_markdown(r['condicao'])} | {_escapar_markdown(r['acao'])} |" for r in dados["regras"])
    else:
        linhas.append("Nenhuma regra de negocio explicita registrada.")
    linhas.append("")

    return "\n".join(linhas)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Parser deterministico do formulario de processo, SPEC-030.")
    parser.add_argument("arquivo_form", help="Caminho do formulario de processo preenchido")
    parser.add_argument("--slug", required=True, help="Slug do BRD do Estagio 1 ja existente")
    parser.add_argument("--out-dir", required=True, help="Pasta base de saida, tipicamente .squad/planning/discovery")
    args = parser.parse_args(argv)

    out_dir = Path(args.out_dir)
    brd_json_path = out_dir / args.slug / "brd.json"
    if not brd_json_path.is_file():
        print(
            f"[ERRO] brd.json nao encontrado para o slug {args.slug}, rode o Estagio 1 primeiro",
            file=sys.stderr,
        )
        return 2

    caminho_form = Path(args.arquivo_form)
    if not caminho_form.is_file():
        print(f"[ERRO] formulario nao encontrado, {caminho_form}", file=sys.stderr)
        return 2

    try:
        texto = caminho_form.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print("[ERRO] formulario nao esta em UTF-8 valido", file=sys.stderr)
        return 2

    dados_crus = parse_form(texto)
    pendencias = validar(dados_crus)

    if pendencias:
        for pendencia in pendencias:
            print(pendencia)
        return 1

    dados = normalizar(dados_crus)

    # Os tres artefatos sao renderizados antes de qualquer escrita em
    # disco comecar, pra nunca sobrar artefato parcial se um deles falhar.
    texto_json = json.dumps(dados, indent=2, ensure_ascii=False) + "\n"
    texto_md = renderizar_markdown(dados)
    texto_mmd = renderizar_mermaid(dados)

    destino_dir = out_dir / args.slug
    destino_dir.mkdir(parents=True, exist_ok=True)

    processo_json_path = destino_dir / "processo.json"
    processo_md_path = destino_dir / "processo.md"
    processo_mmd_path = destino_dir / "processo.mmd"
    processo_json_path.write_text(texto_json, encoding="utf-8")
    processo_md_path.write_text(texto_md, encoding="utf-8")
    processo_mmd_path.write_text(texto_mmd, encoding="utf-8")

    # Correcao de rumo, SPEC-045/046. Mesma disciplina de limpeza que
    # brd_parser.py ganhou, SKILL.md ja prometia isso desde o Estagio 2.
    if caminho_form.suffix == ".tmp":
        caminho_form.unlink(missing_ok=True)

    print(f"[OK] {processo_json_path}, {processo_md_path} e {processo_mmd_path} gerados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
