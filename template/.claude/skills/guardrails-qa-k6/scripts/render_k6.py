#!/usr/bin/env python3
"""Renderiza k6-script.js a partir do template desta skill.

Uso
    python render_k6.py --context contexto.json --out destino/k6-script.js

Contexto aceita base_url, endpoint_principal, vus, duracao e
threshold_p95_ms, todos com default sensato se omitidos. Nenhuma chave e
obrigatoria nesta skill.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import executar_cli  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "k6-script.js.tmpl"

DEFAULTS = {
    "base_url": "http://localhost:8080",
    "endpoint_principal": "/api/health",
    "vus": 10,
    "duracao": "30s",
    "threshold_p95_ms": 500,
}

OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    return executar_cli(TEMPLATE, OBRIGATORIAS, DEFAULTS, "k6-script.js", argv)


if __name__ == "__main__":
    sys.exit(main())
