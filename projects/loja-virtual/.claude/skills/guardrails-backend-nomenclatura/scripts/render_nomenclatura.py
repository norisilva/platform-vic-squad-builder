#!/usr/bin/env python3
"""Renderiza os artefatos de nomenclatura desta skill.

Uso
    python render_nomenclatura.py --context contexto.json --module-root caminho/do/modulo --out-dir destino/

Gera dois arquivos com destinos diferentes de proposito.
NomenclaturaTest.java e classe de teste ArchUnit de verdade, so funciona
dentro do modulo da aplicacao, escrito em
<module-root>/src/test/java/<base_package>/NomenclaturaTest.java, Maven e
Gradle nao descobrem teste fora dali. checkstyle-naming.xml e config lida
pelo build via configLocation, fica em --out-dir, dentro de
.squad/code_review/guardrails/nomenclatura/, nunca precisa entrar em src/.

Contexto exige base_package. Squad com mais de um microservico roda este
renderer uma vez por modulo, com o --module-root e o base_package de cada
um, o checkstyle-naming.xml pode ser compartilhado entre modulos.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SKILLS_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_SKILLS_DIR / "guardrails-backend-construtor" / "scripts"))
from guardrail_render_common import (  # noqa: E402
    GuardrailRenderError,
    caminho_fonte_java,
    carregar_contexto,
    escrever_saida,
    exigir_chaves,
    mesclar_com_defaults,
    renderizar,
)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
ARCHUNIT_TEMPLATE = TEMPLATES_DIR / "NomenclaturaTest.java.tmpl"
CHECKSTYLE_TEMPLATE = TEMPLATES_DIR / "checkstyle-naming.xml.tmpl"

DEFAULTS = {
    "package_name_format": r"^[a-z]+(\.[a-z][a-z0-9]*)*$",
}
OBRIGATORIAS = ["base_package"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Renderiza os artefatos de nomenclatura desta skill")
    parser.add_argument("--context", required=True, type=Path)
    parser.add_argument(
        "--module-root", required=True, type=Path,
        help="Raiz do modulo ou microservico, onde fica o pom.xml ou build.gradle",
    )
    parser.add_argument(
        "--out-dir", type=Path, default=Path("."),
        help="Pasta de destino do checkstyle-naming.xml, tipicamente dentro de .squad/",
    )
    parser.add_argument("--test-source-root", default=None)
    args = parser.parse_args(argv)

    try:
        contexto = mesclar_com_defaults(DEFAULTS, carregar_contexto(args.context))
        exigir_chaves(contexto, OBRIGATORIAS)

        if not ARCHUNIT_TEMPLATE.is_file():
            raise GuardrailRenderError(f"template nao encontrado, {ARCHUNIT_TEMPLATE}")
        if not CHECKSTYLE_TEMPLATE.is_file():
            raise GuardrailRenderError(f"template nao encontrado, {CHECKSTYLE_TEMPLATE}")

        raiz_relativa = args.test_source_root or contexto.get("test_source_root", "src/test/java")
        destino_java = caminho_fonte_java(args.module_root, contexto["base_package"], "NomenclaturaTest", raiz_relativa)
        destino_checkstyle = args.out_dir / "checkstyle-naming.xml"

        # Os dois artefatos sao renderizados antes de qualquer escrita
        # comecar, pra nunca sobrar NomenclaturaTest.java sozinho no disco
        # se checkstyle-naming.xml falhar depois.
        conteudo_java = renderizar(ARCHUNIT_TEMPLATE.read_text(encoding="utf-8"), contexto)
        conteudo_checkstyle = renderizar(CHECKSTYLE_TEMPLATE.read_text(encoding="utf-8"), contexto)

        escrever_saida(destino_java, conteudo_java)
        escrever_saida(destino_checkstyle, conteudo_checkstyle)
    except GuardrailRenderError as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] {destino_java} e {destino_checkstyle} gerados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
