"""Validador de qa_context.json contra o schema publicado, SPEC-019.

Hand-rolled, sem dependencia da biblioteca jsonschema, mesmo principio
de scripts/squad_config_validator.py, o repositorio nunca declara
jsonschema como dependencia do projeto. O schema real, pra documentacao
e interoperabilidade com outras ferramentas, esta publicado em
scripts/schemas/qa_context.schema.json, este script implementa as
mesmas regras em codigo puro Python, unica fonte de verdade executavel.

Uso:
    python scripts/qa_context_validator.py qa_context.json
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from squad_config_constants import TIPOS_PROJETO_VALIDOS as TIPOS_VALIDOS  # noqa: E402

CAMPOS_OBRIGATORIOS = ["squad_root", "tipo_projeto", "guardrails_qa_selecionados"]
CAMPOS_CONHECIDOS = set(CAMPOS_OBRIGATORIOS) | {"contexto_infra"}


def validar(contexto) -> list:
    """Retorna lista de mensagens de erro, vazia se o contexto e valido."""
    if not isinstance(contexto, dict):
        return ["raiz do contexto precisa ser um objeto"]

    erros = []
    faltando = [c for c in CAMPOS_OBRIGATORIOS if c not in contexto]
    if faltando:
        erros.append(f"campos obrigatorios ausentes, {faltando}")
        return erros  # sem os campos base, checagens seguintes nao fazem sentido

    if not isinstance(contexto["squad_root"], str) or not contexto["squad_root"]:
        erros.append("squad_root precisa ser string nao vazia")

    if contexto["tipo_projeto"] not in TIPOS_VALIDOS:
        erros.append(f"tipo_projeto invalido, {contexto['tipo_projeto']!r}, esperado um de {TIPOS_VALIDOS}")

    guardrails = contexto["guardrails_qa_selecionados"]
    if not isinstance(guardrails, list) or not all(isinstance(g, str) for g in guardrails):
        erros.append("guardrails_qa_selecionados precisa ser lista de strings")

    contexto_infra = contexto.get("contexto_infra")
    if contexto_infra is not None and not isinstance(contexto_infra, dict):
        erros.append("contexto_infra precisa ser objeto quando presente")

    desconhecidos = set(contexto.keys()) - CAMPOS_CONHECIDOS
    if desconhecidos:
        erros.append(f"campos desconhecidos, {sorted(desconhecidos)}")

    return erros


def main(argv=None):
    parser = argparse.ArgumentParser(description="Valida qa_context.json contra o schema, SPEC-019.")
    parser.add_argument("context_path", help="Caminho do qa_context.json")
    args = parser.parse_args(argv)

    context_path = Path(args.context_path)
    if not context_path.is_file():
        print(f"[ERRO] arquivo nao encontrado, {context_path}", file=sys.stderr)
        return 1

    try:
        contexto = json.loads(context_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        print(f"[ERRO] JSON invalido, {erro}", file=sys.stderr)
        return 1

    erros = validar(contexto)
    if erros:
        for erro in erros:
            print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print("[OK] qa_context.json valido")
    return 0


if __name__ == "__main__":
    sys.exit(main())
