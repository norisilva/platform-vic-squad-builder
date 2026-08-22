#!/usr/bin/env python3
"""Renderiza checar_comentarios.py a partir do template desta skill.

Uso
    python render_comentarios.py --context contexto.json --out destino/checar_comentarios.py

Contexto aceita max_comment_length, com default sensato se omitido.
Nenhuma chave e obrigatoria nesta skill.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import executar_cli  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "checar_comentarios.py.tmpl"

DEFAULTS = {
    "max_comment_length": 200,
}

OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    return executar_cli(TEMPLATE, OBRIGATORIAS, DEFAULTS, "checar_comentarios.py", argv)


if __name__ == "__main__":
    sys.exit(main())
