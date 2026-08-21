"""Motor comum de renderizacao dos templates de guardrail.

Cada skill guardrails-backend-* importa este modulo para transformar um
template com placeholder ${chave} num artefato final, usando um contexto
de fatos reais do projeto. O motor nunca inventa valor, template ausente,
contexto invalido ou chave faltando falham alto e claro, nunca produzem
saida parcial ou adivinhada.

Uso tipico de um render_<ferramenta>.py concreto, ver
guardrails-backend-checkstyle/scripts/render_checkstyle.py como exemplo.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from string import Template


class GuardrailRenderError(Exception):
    """Erro de renderizacao de guardrail, contexto invalido ou template quebrado."""


def carregar_contexto(caminho: Path) -> dict:
    if not caminho.is_file():
        raise GuardrailRenderError(f"arquivo de contexto nao encontrado, {caminho}")
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        raise GuardrailRenderError(f"contexto nao e JSON valido, {erro}") from erro
    if not isinstance(dados, dict):
        raise GuardrailRenderError("raiz do contexto precisa ser um objeto")
    return dados


def mesclar_com_defaults(defaults: dict, contexto: dict) -> dict:
    """Mescla contexto carregado sobre defaults, sem deixar null apagar default sensato.

    `defaults | contexto` pareceria equivalente, mas o operador de uniao
    de dict sempre da a vitoria ao lado direito pra qualquer chave em
    comum, mesmo quando o valor la e `None`. Um contexto.json com uma
    chave explicitamente nula, digamos `{"effort": null}`, sobrescreveria
    o default sensato em silencio, viraria a string "None" renderizada no
    artefato, contradiz a promessa deste modulo de nunca produzir saida
    adivinhada. Aqui um valor nulo no contexto carregado nunca vence um
    default existente.
    """
    mesclado = dict(defaults)
    for chave, valor in contexto.items():
        if valor is not None:
            mesclado[chave] = valor
    return mesclado


def exigir_chaves(contexto: dict, obrigatorias: list[str]) -> None:
    faltando = [
        chave
        for chave in obrigatorias
        if chave not in contexto or contexto[chave] in (None, "")
    ]
    if faltando:
        raise GuardrailRenderError(
            f"contexto incompleto, faltam as chaves {faltando}. "
            "Nunca preencha com valor adivinhado, colete o fato real do "
            "projeto antes de renderizar."
        )


def renderizar(template_texto: str, contexto: dict) -> str:
    contexto_texto = {chave: str(valor) for chave, valor in contexto.items()}
    try:
        return Template(template_texto).substitute(contexto_texto)
    except KeyError as erro:
        raise GuardrailRenderError(
            f"template referencia chave ausente no contexto, {erro}"
        ) from erro


def caminho_fonte_java(
    raiz_modulo: Path,
    base_package: str,
    nome_classe: str,
    raiz_relativa: str = "src/test/java",
) -> Path:
    """Calcula o caminho convencional Maven/Gradle para uma classe Java.

    <raiz_modulo>/<raiz_relativa>/<pacote como diretorio>/<nome_classe>.java.
    Existe para o agente nunca fazer essa aritmetica de path na mao, calculo
    deterministico a partir do fato real, base_package, nunca adivinhado.
    """
    segmento_pacote = Path(*base_package.split("."))
    return raiz_modulo / raiz_relativa / segmento_pacote / f"{nome_classe}.java"


def escrever_saida(caminho: Path, conteudo: str) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    normalizado = conteudo.replace("\r\n", "\n")
    if not normalizado.endswith("\n"):
        normalizado += "\n"
    caminho.write_text(normalizado, encoding="utf-8", newline="\n")


def executar_cli(
    template_path: Path,
    obrigatorias: list[str],
    defaults: dict,
    saida_default: str,
    argv: list[str] | None = None,
) -> int:
    """Harness de linha de comando compartilhado por todo render_<ferramenta>.py.

    Uso, python render_<ferramenta>.py --context contexto.json [--out caminho]
    """
    parser = argparse.ArgumentParser(
        description="Renderiza guardrail a partir de template e contexto"
    )
    parser.add_argument(
        "--context", required=True, type=Path,
        help="Arquivo JSON com os fatos reais do projeto",
    )
    parser.add_argument(
        "--out", type=Path, default=Path(saida_default),
        help="Arquivo de saida",
    )
    args = parser.parse_args(argv)

    try:
        if not template_path.is_file():
            raise GuardrailRenderError(f"template nao encontrado, {template_path}")
        contexto = mesclar_com_defaults(defaults, carregar_contexto(args.context))
        exigir_chaves(contexto, obrigatorias)
        template_texto = template_path.read_text(encoding="utf-8")
        conteudo = renderizar(template_texto, contexto)
        escrever_saida(args.out, conteudo)
    except GuardrailRenderError as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] {args.out} gerado a partir de {template_path.name}")
    return 0


def executar_cli_classe_java(
    template_path: Path,
    obrigatorias: list[str],
    defaults: dict,
    nome_classe: str,
    argv: list[str] | None = None,
) -> int:
    """Harness de CLI para guardrail que precisa virar classe de teste Java
    de verdade dentro da aplicacao, nunca dentro de `.squad/`.

    Maven e Gradle so descobrem e rodam teste que estiver em
    src/test/java/<pacote>/, nao existe flag de configuracao que aponte o
    build para um teste fora dali, ao contrario de checkstyle, pmd ou
    spotbugs. Por isso este harness exige `--module-root`, a raiz do
    modulo ou microservico onde fica o pom.xml ou build.gradle, e calcula
    sozinho o caminho final, o agente nunca escolhe o caminho na mao.

    Squad com mais de um microservico roda o renderer uma vez por modulo,
    `--module-root` muda a cada rodada, o contexto pode manter o mesmo
    base_package ou trocar, conforme o pacote real de cada modulo.

    Uso, python render_<ferramenta>.py --context contexto.json --module-root caminho/do/modulo
    """
    parser = argparse.ArgumentParser(
        description="Renderiza guardrail Java para dentro do modulo da aplicacao"
    )
    parser.add_argument(
        "--context", required=True, type=Path,
        help="Arquivo JSON com os fatos reais do projeto, exige base_package",
    )
    parser.add_argument(
        "--module-root", required=True, type=Path,
        help="Raiz do modulo ou microservico, onde fica o pom.xml ou build.gradle",
    )
    parser.add_argument(
        "--test-source-root", default=None,
        help="Override de src/test/java, so se o modulo usar layout nao convencional",
    )
    args = parser.parse_args(argv)

    try:
        if not template_path.is_file():
            raise GuardrailRenderError(f"template nao encontrado, {template_path}")
        contexto = mesclar_com_defaults(defaults, carregar_contexto(args.context))
        exigir_chaves(contexto, ["base_package", *obrigatorias])
        raiz_relativa = args.test_source_root or contexto.get("test_source_root", "src/test/java")
        destino = caminho_fonte_java(args.module_root, contexto["base_package"], nome_classe, raiz_relativa)
        template_texto = template_path.read_text(encoding="utf-8")
        conteudo = renderizar(template_texto, contexto)
        escrever_saida(destino, conteudo)
    except GuardrailRenderError as erro:
        print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] {destino} gerado a partir de {template_path.name}")
    return 0
