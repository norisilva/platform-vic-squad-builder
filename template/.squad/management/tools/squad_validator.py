"""Validador de estado da squad.

Verificacoes deterministicas sobre os artefatos de governanca.

Uso:
    python .squad/management/tools/squad_validator.py
    python .squad/management/tools/squad_validator.py --check pontos --check ledger
    python .squad/management/tools/squad_validator.py --lista
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dominios_loader import carregar_dominios_yaml  # noqa: E402

RAIZ = Path(__file__).resolve().parents[3]

# Arquivos vivos da squad. Historicos como RETROSPECTIVA, ADR, HANDOFFS,
# BARRAGEM, audit_notes e estudos de discovery ficam fora por decisao,
# registro nao se reescreve. Persona congelada em .agents/inactive/ nao
# entra nos globs de proposito, congelada nao e regra viva.
GLOBS_ESCANEADOS = (
    "{{DIR_SKILLS}}*/SKILL.md",
    "{{DIR_AGENTS}}*.md",
    "{{DIR_QA}}METODO.md",
    "CLAUDE.md",
    "{{PATH_QUALITY_GATES}}",
    "{{DIR_DOCS_ARCH}}README.md",
    "{{DIR_DOCS_FEATURES}}README.md",
    "{{DIR_DOCS_GUIDES}}README.md",
    ".squad/README.md",
    ".squad/management/README.md",
)

PREFIXOS_DE_CAMINHO = ("{{DIR_SRC}}", "{{DIR_TESTS}}", "{{DIR_DOCS_ARCH}}", "{{DIR_DOCS_FEATURES}}", "{{DIR_DOCS_GUIDES}}", ".squad/", ".claude/", ".github/")
ARQUIVOS_DE_RAIZ = {
    "ROADMAP.md"
}
CARACTERES_VETADOS = set(" *[]<>(){}|\"'=;$")

ARQUIVO_LEDGER = ".squad/management/LEDGER.jsonl"
ARQUIVO_DOMINIOS = ".squad/management/DOMINIOS.yaml"
DIRETORIO_SKILLS = ".claude/skills"
DIRETORIO_AGENTES = ".claude/agents"
SKILLS_DE_FERRAMENTA = {
    "github-issue-sync",
    "guardrails-setup",
    "registrar-spoke",
    "migrar-para-hub",
    "guardrails-backend-construtor",
    "guardrails-backend-archunit-java",
    "guardrails-backend-archunit-springboot",
    "guardrails-backend-archunit-geral",
    "guardrails-backend-checkstyle",
    "guardrails-backend-pmd",
    "guardrails-backend-spotbugs",
    "guardrails-backend-nomenclatura",
    "guardrails-backend-comentarios",
    "guardrails-qa-k6",
}
# Persona delegada mantem a skill lancadora e exige agente executor em
# .claude/agents/agente-<slug>.md. Ver ADR-003.
PERSONAS_DELEGADAS = {"vic-reviewer", "vic-qa"}

RE_CORRUPCAO = re.compile(r"^\s*\d+:\s")
RE_BACKTICK = re.compile(r"`([^`]+)`")
RE_ARQUIVO_COM_IDENTIDADE = re.compile(r"^(TD_|ADR-|BARRAGEM_)")

BOM_UTF8 = b"\xef\xbb\xbf"


@dataclass
class Contexto:
    """Uma unica varredura de disco compartilhada por todas as checagens."""

    arquivos: list[Path] = field(default_factory=list)
    textos: dict[Path, str] = field(default_factory=dict)
    com_bom: set[Path] = field(default_factory=set)
    dominios: dict[str, Any] | None = None
    erro_dominios: str | None = None
    # SPEC-040. "unico" por default silencioso quando metadata.topologia
    # esta ausente, retrocompativel com toda squad de repositorio unico
    # ja instanciada. Valor presente mas fora de {"hub", "unico"} nunca
    # normaliza sozinho pra "unico", sobrevive intacto ate checar_dominios
    # pra virar falha estrutural real, nunca default silencioso.
    topologia: str = "unico"
    spokes: list[str] = field(default_factory=list)


def carregar_dominios() -> tuple[dict[str, Any] | None, str | None]:
    dados, erro = carregar_dominios_yaml(RAIZ)
    if erro:
        return None, erro
    personas = dados.get("personas")
    if isinstance(personas, list) and not all(
        isinstance(persona, str) for persona in personas
    ):
        return None, "persona nao textual no mapa de dominios"
    return dados, None


def detectar_spokes() -> list[str]:
    """Subpastas diretas de RAIZ, nome sem comecar com ponto, com .git
    proprio. Deliberadamente nao recursivo, SPEC-040, so filho direto do
    hub, nunca aninhamento em qualquer profundidade."""
    spokes = []
    for caminho in sorted(RAIZ.iterdir()):
        if not caminho.is_dir() or caminho.name.startswith("."):
            continue
        if (caminho / ".git").exists():
            spokes.append(caminho.name)
    return spokes


def montar_contexto() -> Contexto:
    contexto = Contexto()
    for padrao in GLOBS_ESCANEADOS:
        for caminho in sorted(RAIZ.glob(padrao)):
            if caminho.is_file():
                contexto.arquivos.append(caminho)
    for arquivo in contexto.arquivos:
        bruto = arquivo.read_bytes()
        if bruto.startswith(BOM_UTF8):
            contexto.com_bom.add(arquivo)
        contexto.textos[arquivo] = bruto.decode("utf-8", errors="replace")
    contexto.dominios, contexto.erro_dominios = carregar_dominios()
    if contexto.dominios is not None:
        metadata = contexto.dominios.get("metadata")
        valor_topologia = metadata.get("topologia") if isinstance(metadata, dict) else None
        # Achado de code review, o comentario do dataclass promete que
        # valor presente e invalido sobrevive intacto ate checar_dominios,
        # nunca normaliza sozinho. So era verdade pra string, int, lista e
        # booleano caiam no default "unico" em silencio. Agora qualquer
        # valor presente e nao nulo sobrevive, independente do tipo,
        # cumprindo a promessa do comentario de verdade.
        if valor_topologia is not None:
            contexto.topologia = valor_topologia
    if contexto.topologia == "hub":
        contexto.spokes = detectar_spokes()
    return contexto


def relativo(arquivo: Path) -> str:
    return arquivo.relative_to(RAIZ).as_posix()


def caminho_candidato(token: str) -> str | None:
    token = token.strip().rstrip(".,")
    if not token or CARACTERES_VETADOS & set(token):
        return None
    if token.startswith(PREFIXOS_DE_CAMINHO) or token in ARQUIVOS_DE_RAIZ:
        return token
    return None


def linhas_fora_de_fence(texto: str):
    linhas = texto.splitlines()
    # Cerca sem par fecha, arquivo malformado. Cair pra tratar o arquivo
    # inteiro como fora de fence em vez de manter dentro=True dali pra
    # frente, senao o resto do arquivo para de ser checado em silencio.
    marcadores = sum(1 for linha in linhas if linha.lstrip().startswith("```"))
    if marcadores % 2 != 0:
        yield from enumerate(linhas, start=1)
        return
    dentro = False
    for numero, linha in enumerate(linhas, start=1):
        if linha.lstrip().startswith("```"):
            dentro = not dentro
            continue
        if not dentro:
            yield numero, linha



def checar_pontos(contexto: Contexto, falhas: list[str]) -> None:
    for arquivo in contexto.arquivos:
        rel = relativo(arquivo)
        for numero, linha in linhas_fora_de_fence(contexto.textos[arquivo]):
            for token in RE_BACKTICK.findall(linha):
                candidato = caminho_candidato(token)
                if candidato is None:
                    continue
                alvo = RAIZ / candidato
                if candidato.endswith("/"):
                    if not alvo.is_dir():
                        falhas.append(
                            f"[FALHA] {rel}:{numero} diretorio citado nao existe, {candidato}"
                        )
                elif not alvo.exists():
                    falhas.append(
                        f"[FALHA] {rel}:{numero} caminho citado nao existe, {candidato}"
                    )


def checar_ledger(contexto: Contexto, falhas: list[str]) -> None:
    """Delegada ao validador dedicado, camadas de bytes, schema e HEAD."""
    try:
        import ledger_validator

        atores, aviso = ledger_validator.atores_do_mapa(contexto.dominios)
        if contexto.dominios is None:
            falhas.append(
                f"[FALHA] {ARQUIVO_LEDGER}:1 de e para nao validados, {contexto.erro_dominios}"
            )
        elif aviso:
            falhas.append(
                f"[FALHA] {ARQUIVO_LEDGER}:1 de e para nao validados, {aviso}"
            )
        falhas.extend(ledger_validator.validar_ledger(RAIZ, atores))
    except Exception as erro:
        falhas.append(
            f"[FALHA] {ARQUIVO_LEDGER}:1 checagem indisponivel, {type(erro).__name__}, {erro}"
        )


def checar_dominios(contexto: Contexto, falhas: list[str]) -> None:
    if contexto.dominios is None:
        falhas.append(f"[FALHA] {ARQUIVO_DOMINIOS}:1 {contexto.erro_dominios}")
        return
    metadata = contexto.dominios.get("metadata")
    if isinstance(metadata, dict):
        valor_topologia = metadata.get("topologia")
        if valor_topologia is not None and valor_topologia not in ("hub", "unico"):
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 metadata.topologia invalida, "
                f"{valor_topologia!r}, use hub ou unico"
            )
    personas = contexto.dominios.get("personas")
    if not isinstance(personas, list) or not personas:
        falhas.append(f"[FALHA] {ARQUIVO_DOMINIOS}:1 lista personas ausente ou vazia")
        personas = []
    dominios = contexto.dominios.get("dominios")
    if not isinstance(dominios, list) or not dominios:
        falhas.append(f"[FALHA] {ARQUIVO_DOMINIOS}:1 lista dominios ausente ou vazia")
        return
    for indice, entrada in enumerate(dominios, start=1):
        rotulo = f"dominio {indice}"
        if (
            not isinstance(entrada, dict)
            or "caminho" not in entrada
            or "dono" not in entrada
        ):
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 {rotulo} precisa de caminho e dono"
            )
            continue
        caminho = entrada["caminho"]
        if not (RAIZ / caminho).exists():
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 {rotulo} aponta para caminho inexistente, {caminho}"
            )
        if entrada["dono"] not in personas:
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 {rotulo} tem dono desconhecido, {entrada['dono']}"
            )
        for codono in entrada.get("codonos", []):
            if codono not in personas:
                falhas.append(
                    f"[FALHA] {ARQUIVO_DOMINIOS}:1 {rotulo} tem codono desconhecido, {codono}"
                )


def checar_personas(contexto: Contexto, falhas: list[str]) -> None:
    """Roster do DOMINIOS.yaml e diretorio de skills precisam casar um a um."""
    if contexto.dominios is None:
        return
    personas = contexto.dominios.get("personas")
    if not isinstance(personas, list):
        return
    pasta_skills = RAIZ / DIRETORIO_SKILLS
    slugs_em_disco = (
        {caminho.name for caminho in pasta_skills.iterdir() if caminho.is_dir()}
        if pasta_skills.is_dir()
        else set()
    )
    for persona in personas:
        if persona not in slugs_em_disco:
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 persona {persona} sem skill em {DIRETORIO_SKILLS}/"
            )
    for slug in sorted(slugs_em_disco - set(personas) - SKILLS_DE_FERRAMENTA):
        falhas.append(
            f"[FALHA] {DIRETORIO_SKILLS}/{slug}:1 skill sem persona no {ARQUIVO_DOMINIOS}"
        )
    for slug in sorted(slugs_em_disco):
        if not (pasta_skills / slug / "SKILL.md").is_file():
            falhas.append(f"[FALHA] {DIRETORIO_SKILLS}/{slug}:1 skill sem SKILL.md")
    for persona in sorted(PERSONAS_DELEGADAS):
        agente = RAIZ / DIRETORIO_AGENTES / f"agente-{persona}.md"
        if not agente.is_file():
            falhas.append(
                f"[FALHA] {DIRETORIO_AGENTES}/agente-{persona}.md:1 "
                "persona delegada sem agente executor"
            )


def checar_identidade(contexto: Contexto, falhas: list[str]) -> None:
    """Artefatos das familias TD, ADR e BARRAGEM carregam Autor e ID."""
    for arquivo in sorted((RAIZ / ".squad").rglob("*.md")):
        if not RE_ARQUIVO_COM_IDENTIDADE.match(arquivo.name):
            continue
        texto = arquivo.read_text(encoding="utf-8", errors="replace")
        rel = relativo(arquivo)
        if "Autor:" not in texto:
            falhas.append(f"[FALHA] {rel}:1 artefato sem linha Autor")
        if "ID:" not in texto:
            falhas.append(f"[FALHA] {rel}:1 artefato sem linha ID")


def checar_corrupcao(contexto: Contexto, falhas: list[str]) -> None:
    for arquivo in contexto.arquivos:
        rel = relativo(arquivo)
        for numero, linha in linhas_fora_de_fence(contexto.textos[arquivo]):
            if RE_CORRUPCAO.match(linha):
                falhas.append(
                    f"[FALHA] {rel}:{numero} prefixo numerico de corrupcao no texto"
                )


def checar_bom(contexto: Contexto, falhas: list[str]) -> None:
    for arquivo in contexto.arquivos:
        if arquivo in contexto.com_bom:
            falhas.append(f"[FALHA] {relativo(arquivo)}:1 arquivo comeca com BOM UTF-8")


def checar_ascii(contexto: Contexto, falhas: list[str]) -> None:
    for arquivo in contexto.arquivos:
        texto = contexto.textos[arquivo]
        if texto.isascii():
            continue
        rel = relativo(arquivo)
        for numero, linha in enumerate(texto.splitlines(), start=1):
            if linha.isascii():
                continue
            caractere = next(c for c in linha if ord(c) > 0x7F)
            falhas.append(
                f"[FALHA] {rel}:{numero} caractere fora de ASCII, {ascii(caractere)}"
            )


# SPEC-040, Fase 2. As tres checagens abaixo so fazem sentido pra squad
# hub, retorno antecipado identico ao padrao que checar_personas ja usa
# quando contexto.dominios e None.
def checar_spokes_orfaos(contexto: Contexto, falhas: list[str]) -> None:
    if contexto.topologia != "hub":
        return
    dominios = contexto.dominios.get("dominios") if contexto.dominios else None
    if not isinstance(dominios, list):
        return
    for spoke in contexto.spokes:
        prefixo = f"{spoke}/"
        tem_entrada = any(
            isinstance(entrada, dict) and str(entrada.get("caminho", "")).startswith(prefixo)
            for entrada in dominios
        )
        if not tem_entrada:
            falhas.append(
                f"[FALHA] {ARQUIVO_DOMINIOS}:1 spoke {spoke} sem entrada "
                "correspondente em DOMINIOS.yaml, spoke orfao"
            )


def _linha_ignora_spoke(linha: str, spoke: str) -> bool:
    """Compara token inteiro apos strip de espaco, comentario e barra
    final, nunca substring solta. Achado de code review, "spoke in
    linha" aceitava "novo-pagamento/" como entrada valida pro spoke
    "pagamento", falso negativo real, "pagamento" e substring de
    "novo-pagamento" sem ser o mesmo spoke."""
    texto = linha.strip()
    if not texto or texto.startswith("#"):
        return False
    return texto.rstrip("/") == spoke


def checar_spokes_gitignore(contexto: Contexto, falhas: list[str]) -> None:
    if contexto.topologia != "hub" or not contexto.spokes:
        return
    arquivo_gitignore = RAIZ / ".gitignore"
    if not arquivo_gitignore.is_file():
        for spoke in contexto.spokes:
            falhas.append(
                f"[FALHA] .gitignore:1 spoke {spoke} sem entrada em .gitignore, "
                "arquivo ausente"
            )
        return
    linhas = arquivo_gitignore.read_text(encoding="utf-8", errors="replace").splitlines()
    for spoke in contexto.spokes:
        if not any(_linha_ignora_spoke(linha, spoke) for linha in linhas):
            falhas.append(
                f"[FALHA] .gitignore:1 spoke {spoke} sem entrada em .gitignore"
            )


def checar_spokes_git(contexto: Contexto, falhas: list[str]) -> None:
    if contexto.topologia != "hub":
        return
    dominios = contexto.dominios.get("dominios") if contexto.dominios else None
    if not isinstance(dominios, list):
        return
    # Achado rodando hub real pela primeira vez, SPEC-038, Fluxo 1. "docs"
    # e pasta estrutural que toda squad ganha na instanciacao, dominios
    # como docs/architecture/ e docs/guides/ sempre existem, mas docs/
    # nunca e spoke, nunca precisa nem deve ter .git proprio. Sem essa
    # entrada, o primeiro segmento de qualquer caminho tipo
    # docs/architecture/ batia no mesmo criterio que servico-pagamento/src/
    # bate, falso positivo real. Mesma lista fechada de pastas estruturais
    # que template/ hoje tem na raiz, .squad, .claude, .github, docs,
    # confirmado por listagem real do template.
    ignorar = {".squad", ".claude", ".github", "docs"}
    vistos: set[str] = set()
    for entrada in dominios:
        if not isinstance(entrada, dict):
            continue
        caminho = str(entrada.get("caminho", ""))
        primeiro_segmento = caminho.split("/", 1)[0]
        if not primeiro_segmento or primeiro_segmento in ignorar or primeiro_segmento in vistos:
            continue
        vistos.add(primeiro_segmento)
        pasta = RAIZ / primeiro_segmento
        if pasta.is_dir() and not (pasta / ".git").exists():
            falhas.append(
                f"[FALHA] {primeiro_segmento}/:1 spoke {primeiro_segmento} virou "
                "pasta comum sem identidade de repositorio, .git proprio ausente"
            )


def checar_spokes_ci(contexto: Contexto, falhas: list[str]) -> None:
    """SPEC-037. So cobra .github/workflows/ci.yml quando o proprio hub
    tem github_repo_slug preenchido em metadata, mesma condicao que
    spoke_registrador.py::escrever_ci_yml usa pra decidir se grava o
    arquivo. Hub sem slug nunca gera ci.yml em nenhum spoke por
    construcao, o `uses` do GitHub Actions nao funciona sem slug real,
    entao cobrar o arquivo nesse caso reclamaria de um estado esperado,
    nunca de um desvio de verdade."""
    if contexto.topologia != "hub":
        return
    metadata = contexto.dominios.get("metadata") if contexto.dominios else None
    slug_hub = metadata.get("github_repo_slug") if isinstance(metadata, dict) else None
    if not slug_hub:
        return
    for spoke in contexto.spokes:
        if not (RAIZ / spoke / ".github" / "workflows" / "ci.yml").is_file():
            falhas.append(
                f"[FALHA] {spoke}/.github/workflows/ci.yml:1 spoke {spoke} sem "
                "ci.yml apontando pro guardrail generico do hub"
            )


CHECAGENS = {
    "pontos": checar_pontos,
    "ledger": checar_ledger,
    "dominios": checar_dominios,
    "personas": checar_personas,
    "identidade": checar_identidade,
    "corrupcao": checar_corrupcao,
    "bom": checar_bom,
    "ascii": checar_ascii,
    "spokes-orfaos": checar_spokes_orfaos,
    "spokes-gitignore": checar_spokes_gitignore,
    "spokes-git": checar_spokes_git,
    "spokes-ci": checar_spokes_ci,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validador de estado da squad")
    parser.add_argument(
        "--check",
        action="append",
        choices=sorted(CHECAGENS),
        dest="checagens",
        help="roda apenas a checagem indicada, repetivel",
    )
    parser.add_argument(
        "--lista",
        action="store_true",
        help="lista os arquivos escaneados e sai",
    )
    argumentos = parser.parse_args(argv)
    # Console cp1252 do Windows nao imprime todo caractere que uma falha
    # pode carregar. Saida degrada em vez de estourar.
    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")

    contexto = montar_contexto()
    if argumentos.lista:
        for arquivo in contexto.arquivos:
            print(relativo(arquivo))
        return 0

    selecionadas = argumentos.checagens or list(CHECAGENS)
    falhas: list[str] = []
    for nome in selecionadas:
        CHECAGENS[nome](contexto, falhas)

    if falhas:
        for falha in falhas:
            print(falha)
        return 1
    print(f"[OK] {len(selecionadas)} verificacoes em {len(contexto.arquivos)} arquivos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
