#!/usr/bin/env python3
"""Renderiza spotbugs-config.xml e spotbugs-exclude.xml desta skill.

Uso
    python render_spotbugs.py --context contexto.json --out-dir destino/

Gera dois arquivos dentro de --out-dir, spotbugs-config.xml, o trecho para
colar no build, e spotbugs-exclude.xml, o filtro de exclusao nativo, vazio
de proposito. Contexto aceita effort, threshold, failThreshold,
findsecbugs_version, excludeFilterFile e base_package_regex, todos com
default sensato.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import (  # noqa: E402
    GuardrailRenderError,
    carregar_contexto,
    escrever_saida,
    exigir_chaves,
    mesclar_com_defaults,
    renderizar,
)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
CONFIG_TEMPLATE = TEMPLATES_DIR / "spotbugs-config.xml.tmpl"
EXCLUDE_TEMPLATE = TEMPLATES_DIR / "spotbugs-exclude.xml.tmpl"

DEFAULTS = {
    "effort": "Max",
    "threshold": "Low",
    "failThreshold": "Medium",
    "findsecbugs_version": "1.13.0",
    "excludeFilterFile": "${maven.multiModuleProjectDirectory}/.squad/code_review/guardrails/spotbugs/spotbugs-exclude.xml",
    "base_package_regex": "com\\.exemplo\\.pacote",
}

OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Renderiza os artefatos SpotBugs desta skill")
    parser.add_argument("--context", required=True, type=Path)
    parser.add_argument("--out-dir", type=Path, default=Path("."))
    args = parser.parse_args(argv)

    try:
        contexto = mesclar_com_defaults(DEFAULTS, carregar_contexto(args.context))
        exigir_chaves(contexto, OBRIGATORIAS)

        alvos = ((CONFIG_TEMPLATE, "spotbugs-config.xml"), (EXCLUDE_TEMPLATE, "spotbugs-exclude.xml"))
        for template_path, _ in alvos:
            if not template_path.is_file():
                raise GuardrailRenderError(f"template nao encontrado, {template_path}")

        # Os dois artefatos sao renderizados antes de qualquer escrita
        # comecar, pra nunca sobrar spotbugs-config.xml sozinho no disco
        # se spotbugs-exclude.xml falhar depois.
        renderizados = [
            (nome_saida, renderizar(template_path.read_text(encoding="utf-8"), contexto))
            for template_path, nome_saida in alvos
        ]
        for nome_saida, conteudo in renderizados:
            escrever_saida(args.out_dir / nome_saida, conteudo)
    except GuardrailRenderError as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] spotbugs-config.xml e spotbugs-exclude.xml gerados em {args.out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
