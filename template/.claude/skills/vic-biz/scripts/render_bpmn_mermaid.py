"""Renderizador Mermaid deterministico do processo.json, SPEC-030.

Funcao pura, processo.json ja validado entra, string Mermaid
deterministica sai, mesmo processo.json sempre produz o mesmo .mmd byte
a byte. Nunca valida regra de negocio, essa responsabilidade e de
processo_parser.validar, aqui so ha renderizacao.

Nunca percorre o grafo recursivamente. So enumera a lista plana de
passos uma vez pra desenhar os nos e uma segunda vez pra desenhar as
arestas, entao um ciclo no grafo, passo A aponta pra B que aponta de
volta pra A, nunca pode causar recursao infinita, por construcao, nao
por checagem em tempo de execucao. BPMN real permite loop de
retrabalho, o desenho so precisa continuar deterministico mesmo assim.

Rotulo de no e de aresta nasce de texto livre digitado por humano,
`descricao` do passo. Caractere que quebraria a sintaxe Mermaid,
aspas duplas, colchete, chave e pipe, e escapado com entidade numerica
Mermaid antes de entrar no rotulo, mesmo risco do Achado 1 de SPEC-029
pra tabela markdown, tratado aqui de proposito desde o inicio em vez de
descoberto depois.

Forma de no por tipo de passo, decisao explicita, nao no texto da SPEC
- inicio e fim usam forma estadio, `([rotulo])`, marca visual de ponta de fluxo.
- acao usa retangulo, `[rotulo]`, forma padrao do flowchart.
- decisao usa losango, `{rotulo}`, exigido explicitamente pela SPEC.

Uso
    python render_bpmn_mermaid.py <processo.json> --out <processo.mmd>
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ESCAPES_MERMAID = {
    '"': "#34;",
    "[": "#91;",
    "]": "#93;",
    "{": "#123;",
    "}": "#125;",
    "|": "#124;",
}


def escapar_mermaid(texto: str) -> str:
    """Escapa caractere que quebra sintaxe Mermaid em rotulo de no ou de aresta."""
    resultado = texto
    for caractere, entidade in _ESCAPES_MERMAID.items():
        resultado = resultado.replace(caractere, entidade)
    return resultado


def _no_mermaid(passo: dict) -> str:
    # Losango do Mermaid usa chave simples, montado por concatenacao em
    # vez de f-string com chave dobrada, pra nunca ter duas chaves de
    # abertura seguidas no fonte, sequencia que o instantiator trataria
    # como marcador de variavel orfao.
    rotulo = f'"{escapar_mermaid(passo["descricao"])}"'
    if passo["tipo"] in ("inicio", "fim"):
        return f"{passo['id']}([{rotulo}])"
    if passo["tipo"] == "decisao":
        return passo["id"] + "{" + rotulo + "}"
    return f"{passo['id']}[{rotulo}]"


def _arestas_mermaid(passos: list) -> list:
    linhas = []
    for p in passos:
        if p["tipo"] in ("inicio", "acao"):
            linhas.append(f"    {p['id']} --> {p['proximo']}")
        elif p["tipo"] == "decisao":
            linhas.append(f"    {p['id']} -->|Sim| {p['proximo_se_sim']}")
            linhas.append(f"    {p['id']} -->|Nao| {p['proximo_se_nao']}")
    return linhas


def renderizar_mermaid(dados: dict) -> str:
    """Gera a string Mermaid completa, flowchart TD com um subgraph por raia."""
    passos_por_raia: dict = {}
    for passo in dados["passos"]:
        passos_por_raia.setdefault(passo["ator"], []).append(passo)

    linhas = ["flowchart TD"]
    for ator in dados["atores"]:
        raia = ator["raia"]
        nome = escapar_mermaid(ator["nome"])
        linhas.append(f'    subgraph {raia}["{nome}"]')
        for passo in passos_por_raia.get(raia, []):
            linhas.append(f"        {_no_mermaid(passo)}")
        linhas.append("    end")

    linhas.extend(_arestas_mermaid(dados["passos"]))
    return "\n".join(linhas) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Renderizador Mermaid deterministico do processo.json, SPEC-030.")
    parser.add_argument("processo_json", help="Caminho do processo.json ja validado")
    parser.add_argument("--out", help="Caminho de saida do .mmd, imprime no stdout se omitido")
    args = parser.parse_args(argv)

    caminho = Path(args.processo_json)
    if not caminho.is_file():
        print(f"[ERRO] processo.json nao encontrado, {caminho}", file=sys.stderr)
        return 2

    try:
        texto = caminho.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print("[ERRO] processo.json nao esta em UTF-8 valido", file=sys.stderr)
        return 2

    try:
        dados = json.loads(texto)
    except json.JSONDecodeError as erro:
        print(f"[ERRO] processo.json malformado, {erro}", file=sys.stderr)
        return 2
    mermaid = renderizar_mermaid(dados)

    if args.out:
        Path(args.out).write_text(mermaid, encoding="utf-8")
        print(f"[OK] {args.out} gerado")
    else:
        print(mermaid, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
