"""Parser e validador de CATALOGO_GUARDRAILS_QA.yaml, SPEC-018.

SPEC-018 originalmente afirmava que "o parser de catalogos existente
consegue ler e validar o novo catalogo". Falso, conferido por busca no
repositorio inteiro, nao existe nenhum parser hoje que entenda o formato
de CATALOGO_GUARDRAILS_QA.yaml, uma lista plana de guardrails com id,
nome, skill, escopo, severidade_falha e tipo_projeto_aplicavel como
lista inline. O parser mais parecido, parse_yaml_catalog em
guardrails_extractor.py, le uma estrutura totalmente diferente,
CATALOGO_GUARDRAILS.yaml, cards de titulo/descricao/persona/prioridade
agrupados por tipo_projeto. Este arquivo existe pra fechar essa lacuna
com um parser novo, dedicado a este formato, mesmo principio de parser
burro sem dependencia externa de biblioteca YAML que
guardrails_extractor.py ja usa, nao serve para o outro catalogo.

Uso:
    python scripts/qa_guardrails_catalog.py template/.squad/qa/CATALOGO_GUARDRAILS_QA.yaml
"""

import argparse
import sys
from pathlib import Path

CAMPOS_OBRIGATORIOS = ["id", "nome", "skill", "escopo", "severidade_falha", "tipo_projeto_aplicavel"]


def parse_catalogo_qa(yaml_path: Path) -> list:
    """Le CATALOGO_GUARDRAILS_QA.yaml e devolve a lista de guardrails como dicts."""
    if not yaml_path.exists():
        raise FileNotFoundError(f"catalogo nao encontrado, {yaml_path}")

    linhas = yaml_path.read_text(encoding="utf-8").splitlines()
    capturando = False
    guardrails = []
    item_atual = {}

    for linha in linhas:
        if not linha.strip() or linha.strip().startswith("#"):
            continue

        if not linha.startswith(" "):
            capturando = linha.startswith("guardrails:")
            continue

        if not capturando:
            continue

        linha_strip = linha.strip()
        if linha_strip.startswith("- "):
            if item_atual:
                guardrails.append(item_atual)
            item_atual = {}
            parte = linha_strip[2:]
        else:
            parte = linha_strip

        if ":" not in parte:
            continue
        chave, valor = parte.split(":", 1)
        chave = chave.strip()
        valor = valor.strip()

        if valor.startswith("[") and valor.endswith("]"):
            item_atual[chave] = [v.strip() for v in valor[1:-1].split(",") if v.strip()]
        else:
            item_atual[chave] = valor.strip('"').strip("'")

    if item_atual:
        guardrails.append(item_atual)

    return guardrails


def validar_catalogo(guardrails: list) -> list:
    """Retorna lista de mensagens de erro, vazia se o catalogo e valido."""
    erros = []
    ids_vistos = set()
    for item in guardrails:
        faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in item]
        if faltando:
            erros.append(f"item {item.get('id', '?')}: campos obrigatorios ausentes {faltando}")
            continue
        if not isinstance(item["tipo_projeto_aplicavel"], list) or not item["tipo_projeto_aplicavel"]:
            erros.append(f"item {item['id']}: tipo_projeto_aplicavel precisa ser lista nao vazia")
        if item["id"] in ids_vistos:
            erros.append(f"item {item['id']}: id duplicado no catalogo")
        ids_vistos.add(item["id"])
    return erros


def main(argv=None):
    parser = argparse.ArgumentParser(description="Valida CATALOGO_GUARDRAILS_QA.yaml, SPEC-018.")
    parser.add_argument("catalogo", help="Caminho do CATALOGO_GUARDRAILS_QA.yaml")
    args = parser.parse_args(argv)

    catalogo_path = Path(args.catalogo)
    try:
        guardrails = parse_catalogo_qa(catalogo_path)
    except FileNotFoundError as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    erros = validar_catalogo(guardrails)
    if erros:
        for erro in erros:
            print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] {len(guardrails)} guardrails de QA validos no catalogo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
