#!/usr/bin/env python3
"""Renderiza checkstyle.xml a partir do template desta skill.

Uso
    python render_checkstyle.py --context contexto.json --out destino/checkstyle.xml

Contexto aceita max_line_length, max_method_length, max_file_length, todos
com default sensato se omitidos. Nenhuma chave e obrigatoria nesta skill.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import executar_cli  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "checkstyle.xml.tmpl"

DEFAULTS = {
    "max_line_length": 120,
    "max_method_length": 60,
    "max_file_length": 500,
}

OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    return executar_cli(TEMPLATE, OBRIGATORIAS, DEFAULTS, "checkstyle.xml", argv)


if __name__ == "__main__":
    sys.exit(main())
