#!/usr/bin/env python3
"""Renderiza Java25ConventionsTest.java para dentro do modulo da aplicacao.

Uso
    python render_archunit_java.py --context contexto.json --module-root caminho/do/modulo

Escreve em <module-root>/src/test/java/<base_package>/Java25ConventionsTest.java,
Maven e Gradle so descobrem teste que esta ali, nunca em .squad/. Squad com
mais de um microservico roda este renderer uma vez por modulo, com o
--module-root e o base_package de cada um.

Contexto exige base_package, o pacote raiz real do codigo do projeto, por
exemplo com.acme.lojavirtual. Nunca preencha com um pacote de exemplo,
colete o fato real do build antes de renderizar. Nenhum outro fato e
necessario, as quatro regras sao agnosticas de layout interno de pacotes.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import executar_cli_classe_java  # noqa: E402

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "Java25ConventionsTest.java.tmpl"

DEFAULTS: dict = {}
OBRIGATORIAS: list[str] = []


def main(argv: list[str] | None = None) -> int:
    return executar_cli_classe_java(TEMPLATE, OBRIGATORIAS, DEFAULTS, "Java25ConventionsTest", argv)


if __name__ == "__main__":
    sys.exit(main())
