#!/usr/bin/env python3
"""Renderiza pmd-ruleset.xml a partir do template desta skill.

Uso
    python render_pmd.py --context contexto.json --out destino/pmd-ruleset.xml

Contexto aceita nome_ruleset, max_cyclomatic_complexity,
max_npath_complexity, max_method_length, max_class_length, max_parametros
e max_literais_duplicados, todos com default sensato se omitidos.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import executar_cli  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "pmd-ruleset.xml.tmpl"

DEFAULTS = {
    "nome_ruleset": "java-backend-guardrails",
    "max_cyclomatic_complexity": 10,
    "max_npath_complexity": 200,
    "max_method_length": 60,
    "max_class_length": 1500,
    "max_parametros": 5,
    "max_literais_duplicados": 3,
}

OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    return executar_cli(TEMPLATE, OBRIGATORIAS, DEFAULTS, "pmd-ruleset.xml", argv)


if __name__ == "__main__":
    sys.exit(main())
