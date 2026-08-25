"""Gerador reproduzivel do fixture fixtures/unico-migrado/, SPEC-043.

Nunca editar fixtures/unico-migrado/ a mao. Este script e a fonte unica,
mesmo padrao que SPEC-041 e SPEC-045 ja fecharam pra
fixtures/hub-simulado/ e projects/loja-virtual. Monta uma squad topologia
unico a partir de fixtures/unico-migrado/squad_config.source.json via
scripts/squad_builder.py, semeia historico real de git tocando src/,
tests/ e .squad/ em commits separados, roda
template/.squad/management/tools/squad_migrator.py contra esse historico,
Estrategia 2, e fecha validando o resultado contra squad_validator.py
real, mais uma checagem propria de que o historico do hub sobreviveu
intacto e que o spoke novo recebeu so os commits que de fato tocaram
src/ ou tests/, nunca commit que so tocou .squad/, Diretiva de Teste
Extra da migracao.

O `.git` do proprio hub so existe pra squad_migrator.py rodar operacao
de git de verdade, descartado ao final, mesmo espirito de
fixtures/hub-simulado nunca ter `.git` proprio, ver SPEC-041 Decisao
fechada 1. O spoke novo mantem `.git` real no disco local, historico do
subtree preservado pra quem quiser inspecionar, nunca commitado no
squad-consultor, `.gitignore` cuida disso sozinho porque
squad_migrator.py ja grava a entrada durante a propria migracao.

Uso:
    python scripts/gerar_fixture_unico_migrado.py

Alvo fixo, fixtures/unico-migrado/, sem parametro de caminho. Fixture
unica, nao generica, mesmo padrao de SPEC-041 Decisao fechada 2.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ALVO = REPO_ROOT / "fixtures" / "unico-migrado"
CONFIG_FONTE = ALVO / "squad_config.source.json"

NOME_SPOKE = "servico-produto"
DATA_MIGRACAO = "2026-08-23"
GITHUB_REPO_SLUG_SPOKE = "acme/servico-produto"
TIPO_PROJETO_SPOKE = "python_backend"

MENSAGEM_COMMIT_INICIAL = "Commit inicial da squad, fixture SPEC-043"
MENSAGEM_COMMIT_SRC = "feat: adiciona servico de produto"
MENSAGEM_COMMIT_TESTS = "test: adiciona teste do servico de produto"
MENSAGEM_COMMIT_SQUAD = "docs: nota de arquitetura, nunca vai pro spoke"

CONTEUDO_SRC = '''"""Servico de mentira, fixture SPEC-043. Nunca roda em producao."""


def status() -> str:
    return "ok"
'''

CONTEUDO_TESTS = '''"""Teste trivial de fixture, SPEC-043. Fora da suite do squad-consultor."""


def test_trivial():
    assert True
'''

CONTEUDO_NOTA = (
    "Nota de arquitetura de mentira, fixture SPEC-043. Prova que commit "
    "tocando so .squad/ nunca aparece no historico do spoke depois da "
    "migracao, isolamento do subtree.\n"
)


def _git(cwd: Path, *args: str, permitir_falha: bool = False) -> subprocess.CompletedProcess:
    resultado = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if resultado.returncode != 0 and not permitir_falha:
        print(f"[FALHA] git {' '.join(args)}, {resultado.stderr}", file=sys.stderr)
        sys.exit(1)
    return resultado


def montar_esqueleto_unico() -> None:
    builder = REPO_ROOT / "scripts" / "squad_builder.py"
    resultado = subprocess.run(
        [sys.executable, str(builder), "--config", str(CONFIG_FONTE), "--target", str(ALVO)],
        cwd=REPO_ROOT,
    )
    if resultado.returncode != 0:
        print("[FALHA] squad_builder.py nao completou, abortando geracao", file=sys.stderr)
        sys.exit(resultado.returncode)


def semear_historico_git() -> None:
    os.environ["GIT_AUTHOR_NAME"] = "Fixture Unico Migrado"
    os.environ["GIT_AUTHOR_EMAIL"] = "fixture@squad-consultor.local"
    os.environ["GIT_COMMITTER_NAME"] = "Fixture Unico Migrado"
    os.environ["GIT_COMMITTER_EMAIL"] = "fixture@squad-consultor.local"

    _git(ALVO, "init", "-q")
    _git(ALVO, "add", "-A")
    _git(ALVO, "commit", "-q", "-m", MENSAGEM_COMMIT_INICIAL)

    (ALVO / "src" / "servico.py").write_text(CONTEUDO_SRC, encoding="utf-8", newline="\n")
    _git(ALVO, "add", "src/servico.py")
    _git(ALVO, "commit", "-q", "-m", MENSAGEM_COMMIT_SRC)

    (ALVO / "tests" / "test_servico.py").write_text(CONTEUDO_TESTS, encoding="utf-8", newline="\n")
    _git(ALVO, "add", "tests/test_servico.py")
    _git(ALVO, "commit", "-q", "-m", MENSAGEM_COMMIT_TESTS)

    nota = ALVO / ".squad" / "management" / "general-rules" / "nota-fixture.md"
    nota.parent.mkdir(parents=True, exist_ok=True)
    nota.write_text(CONTEUDO_NOTA, encoding="utf-8", newline="\n")
    _git(ALVO, "add", ".squad/management/general-rules/nota-fixture.md")
    _git(ALVO, "commit", "-q", "-m", MENSAGEM_COMMIT_SQUAD)


def _carregar_squad_migrator():
    caminho_script = ALVO / ".squad" / "management" / "tools" / "squad_migrator.py"
    nome_unico = "squad_migrator_fixture_unico_migrado"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def rodar_migracao(modulo) -> list[str]:
    return modulo.migrar(NOME_SPOKE, DATA_MIGRACAO, GITHUB_REPO_SLUG_SPOKE, TIPO_PROJETO_SPOKE)


def verificar_historico_preservado_e_isolado() -> None:
    """Diretiva de teste extra, confirma que o historico original do hub
    sobrevive intacto e que o spoke novo recebeu so os commits que de
    fato tocaram src/ ou tests/, nunca o commit inicial nem o commit que
    so tocou .squad/."""
    mensagens_hub = set(_git(ALVO, "log", "--format=%s").stdout.strip().splitlines())
    for mensagem in (
        MENSAGEM_COMMIT_INICIAL,
        MENSAGEM_COMMIT_SRC,
        MENSAGEM_COMMIT_TESTS,
        MENSAGEM_COMMIT_SQUAD,
    ):
        if mensagem not in mensagens_hub:
            print(f"[FALHA] historico do hub perdeu o commit {mensagem!r}", file=sys.stderr)
            sys.exit(1)

    spoke_dir = ALVO / NOME_SPOKE
    mensagens_spoke = set(_git(spoke_dir, "log", "--all", "--format=%s").stdout.strip().splitlines())
    problemas = []
    if MENSAGEM_COMMIT_SRC not in mensagens_spoke:
        problemas.append(f"spoke perdeu o commit de src, {MENSAGEM_COMMIT_SRC!r}")
    if MENSAGEM_COMMIT_TESTS not in mensagens_spoke:
        problemas.append(f"spoke perdeu o commit de tests, {MENSAGEM_COMMIT_TESTS!r}")
    if MENSAGEM_COMMIT_INICIAL in mensagens_spoke:
        problemas.append("spoke recebeu o commit inicial, isolamento do subtree quebrado")
    if MENSAGEM_COMMIT_SQUAD in mensagens_spoke:
        problemas.append("spoke recebeu o commit que so tocava .squad/, isolamento do subtree quebrado")
    if problemas:
        for problema in problemas:
            print(f"[FALHA] {problema}", file=sys.stderr)
        sys.exit(1)
    print("[OK] historico do hub preservado, spoke isolado, so commits de src/tests")


def verificar_fixture(modulo) -> None:
    codigo = modulo.squad_validator.main([])
    if codigo != 0:
        print("[FALHA] squad_validator.py nao passou limpo apos a migracao", file=sys.stderr)
        sys.exit(1)


def _remover_apenas_leitura(func, caminho, _exc_info):
    """onerror do shutil.rmtree. Objeto de git no Windows nasce so
    leitura, rmtree sozinho estoura PermissionError e para no meio,
    deixando .git/objects pra tras em silencio se ignore_errors=True
    mascarar o erro. Destrava o atributo e tenta de novo."""
    os.chmod(caminho, stat.S_IWRITE)
    func(caminho)


def limpar_estado_anterior() -> None:
    """Idempotencia. Uma execucao anterior que morreu no meio do caminho
    pode deixar resto no disco, `.git` do hub sem descartar,
    `servico-produto/` do spoke, ou `nota-fixture.md` ja escrito com o
    mesmo conteudo que semear_historico_git() vai tentar commitar de
    novo. Sobra assim faz o commit correspondente falhar com nada a
    submeter porque squad_builder.py em montar_esqueleto_unico() nunca
    apaga o alvo, so sobrepoe. Limpa tudo que este gerador proprio
    recria do zero antes de comecar, pra rodar de novo sempre bater
    limpo em cima de qualquer resto."""
    if (ALVO / ".git").exists():
        shutil.rmtree(ALVO / ".git", onerror=_remover_apenas_leitura)
    spoke_dir = ALVO / NOME_SPOKE
    if spoke_dir.exists():
        shutil.rmtree(spoke_dir, onerror=_remover_apenas_leitura)
    for rel in ("src", "tests"):
        caminho = ALVO / rel
        if caminho.exists():
            shutil.rmtree(caminho, onerror=_remover_apenas_leitura)
    nota = ALVO / ".squad" / "management" / "general-rules" / "nota-fixture.md"
    if nota.exists():
        nota.unlink()


def descartar_git_do_hub() -> None:
    """fixtures/unico-migrado/ em si nunca vira repositorio git de
    verdade no squad-consultor, mesmo espirito de fixtures/hub-simulado
    nunca ter `.git` proprio, ver SPEC-041 Decisao fechada 1. O `.git` do
    hub so existiu pra squad_migrator.py rodar operacao de git de
    verdade, descartado depois de tudo verificado."""
    shutil.rmtree(ALVO / ".git", onerror=_remover_apenas_leitura)
    if (ALVO / ".git").exists():
        print("[FALHA] nao foi possivel remover .git do hub por completo", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    limpar_estado_anterior()
    montar_esqueleto_unico()
    semear_historico_git()
    modulo = _carregar_squad_migrator()
    relatorio = rodar_migracao(modulo)
    for linha in relatorio:
        print(linha)
    verificar_historico_preservado_e_isolado()
    verificar_fixture(modulo)
    descartar_git_do_hub()
    print("\n[FIXTURE OK] fixtures/unico-migrado/ gerado, migracao aplicada, historico verificado.")


if __name__ == "__main__":
    main()
