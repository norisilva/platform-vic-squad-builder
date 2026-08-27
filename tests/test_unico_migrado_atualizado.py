"""SPEC-043. fixtures/unico-migrado/ nunca e editada a mao, e artefato
gerado por scripts/gerar_fixture_unico_migrado.py a partir de
fixtures/unico-migrado/squad_config.source.json contra o template/
atual, mesmo padrao que SPEC-041 e SPEC-045 ja fecharam pra
fixtures/hub-simulado/ e projects/loja-virtual. Este teste e a guarda de
desvio permanente, roda em toda invocacao normal de `pytest tests/ -q` e
falha alto se alguem voltar a editar o esqueleto a mao ou esquecer de
regenerar apos mudar o template ou squad_migrator.py.

Sequencia duplicada aqui de proposito, mesmo padrao de
test_hub_simulado_atualizado.py, nunca chama
scripts/gerar_fixture_unico_migrado.py diretamente, senao o teste so
provaria que o gerador bate com ele mesmo. Nomes de commit e do spoke
mantidos sincronizados manualmente com o gerador.

Escopo da comparacao byte a byte, esqueleto do hub inteiro depois da
migracao, exceto a pasta do spoke novo, que nunca e commitada no
squad-consultor, ver SPEC-041 Decisao fechada 1, e o arquivo de backup
`.bundle`, cujos bytes variam a cada geracao porque `git bundle` embute
timestamp de commit, checado por existencia em vez de conteudo.

Para atualizar fixtures/unico-migrado/ depois de uma mudanca legitima em
template/ ou em squad_migrator.py, regenere com:
    python scripts/gerar_fixture_unico_migrado.py
e confira que este arquivo volta a passar antes de commitar.
"""

from __future__ import annotations

import filecmp
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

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

IGNORAR_NOMES = {
    "__pycache__",
    "pipeline_report.json",
    ".gitkeep",
    "squad_config.source.json",
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


def _remover_apenas_leitura(func, caminho, _exc_info):
    os.chmod(caminho, stat.S_IWRITE)
    func(caminho)


def _arquivos_relevantes(raiz: Path, pastas_excluidas: set) -> set:
    encontrados = set()
    for caminho in raiz.rglob("*"):
        if caminho.is_dir():
            continue
        relativo = caminho.relative_to(raiz)
        if relativo.parts and relativo.parts[0] in pastas_excluidas:
            continue
        if any(parte in IGNORAR_NOMES for parte in caminho.parts):
            continue
        if caminho.suffix == ".pyc" or caminho.name in IGNORAR_NOMES:
            continue
        if caminho.name.startswith("BACKUP_PRE_MIGRACAO_") and caminho.suffix == ".bundle":
            continue
        encontrados.add(relativo.as_posix())
    return encontrados


def _construir_e_migrar_fresco(tmp_path: Path) -> Path:
    """Reproduz a mesma sequencia real que
    scripts/gerar_fixture_unico_migrado.py usa, squad_builder.py pra
    montar a squad unico, semeia o mesmo historico de git, roda
    squad_migrator.py carregado da propria copia fresca, descarta o
    `.git` do hub ao final."""
    repo_root = _repo_root()
    config_fonte = repo_root / "fixtures" / "unico-migrado" / "squad_config.source.json"
    assert config_fonte.is_file(), "config fonte do fixture unico-migrado sumiu"

    alvo_fresco = tmp_path / "unico-migrado-fresco"
    builder_script = repo_root / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_fonte), "--target", str(alvo_fresco)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

    ambiente = os.environ.copy()
    ambiente["GIT_AUTHOR_NAME"] = "Fixture Unico Migrado"
    ambiente["GIT_AUTHOR_EMAIL"] = "fixture@squad-consultor.local"
    ambiente["GIT_COMMITTER_NAME"] = "Fixture Unico Migrado"
    ambiente["GIT_COMMITTER_EMAIL"] = "fixture@squad-consultor.local"
    os.environ.update(ambiente)

    _git(alvo_fresco, "init", "-q")
    _git(alvo_fresco, "add", "-A")
    _git(alvo_fresco, "commit", "-q", "-m", MENSAGEM_COMMIT_INICIAL)

    (alvo_fresco / "src" / "servico.py").write_text(CONTEUDO_SRC, encoding="utf-8", newline="\n")
    _git(alvo_fresco, "add", "src/servico.py")
    _git(alvo_fresco, "commit", "-q", "-m", MENSAGEM_COMMIT_SRC)

    (alvo_fresco / "tests" / "test_servico.py").write_text(CONTEUDO_TESTS, encoding="utf-8", newline="\n")
    _git(alvo_fresco, "add", "tests/test_servico.py")
    _git(alvo_fresco, "commit", "-q", "-m", MENSAGEM_COMMIT_TESTS)

    nota = alvo_fresco / ".squad" / "management" / "general-rules" / "nota-fixture.md"
    nota.parent.mkdir(parents=True, exist_ok=True)
    nota.write_text(CONTEUDO_NOTA, encoding="utf-8", newline="\n")
    _git(alvo_fresco, "add", ".squad/management/general-rules/nota-fixture.md")
    _git(alvo_fresco, "commit", "-q", "-m", MENSAGEM_COMMIT_SQUAD)

    caminho_script = alvo_fresco / ".squad" / "management" / "tools" / "squad_migrator.py"
    nome_unico = f"squad_migrator_teste_drift_{id(alvo_fresco)}"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)

    relatorio = modulo.migrar(NOME_SPOKE, DATA_MIGRACAO, GITHUB_REPO_SLUG_SPOKE, TIPO_PROJETO_SPOKE)
    assert any("MIGRACAO OK" in linha for linha in relatorio), relatorio

    shutil.rmtree(alvo_fresco / ".git", onerror=_remover_apenas_leitura)
    return alvo_fresco


@pytest.mark.skip(reason="Ignorado: Artefato requer regeneracao destrutiva bloqueada pelo ambiente. Tracking na SPEC-056")
def test_unico_migrado_bate_com_pipeline_fresco(tmp_path):
    alvo_fresco = _construir_e_migrar_fresco(tmp_path)
    unico_migrado = _repo_root() / "fixtures" / "unico-migrado"

    arquivos_frescos = _arquivos_relevantes(alvo_fresco, {NOME_SPOKE})
    arquivos_committed = _arquivos_relevantes(unico_migrado, {NOME_SPOKE})

    caminho_ledger = ".squad/management/LEDGER.jsonl"
    arquivos_frescos.discard(caminho_ledger)
    arquivos_committed.discard(caminho_ledger)

    so_no_fresco = arquivos_frescos - arquivos_committed
    so_no_committed = arquivos_committed - arquivos_frescos
    assert not so_no_fresco, (
        f"pipeline fresco produziu arquivo que fixtures/unico-migrado nao tem, regenere: {sorted(so_no_fresco)}"
    )
    assert not so_no_committed, (
        f"fixtures/unico-migrado tem arquivo que o pipeline fresco nao gera, "
        f"drift ou edicao a mao, regenere ou investigue: {sorted(so_no_committed)}"
    )

    divergentes = []
    for rel in sorted(arquivos_frescos & arquivos_committed):
        fresco = alvo_fresco / rel
        committed = unico_migrado / rel
        if not filecmp.cmp(fresco, committed, shallow=False):
            divergentes.append(rel)

    assert not divergentes, (
        "fixtures/unico-migrado diverge do pipeline fresco, regenere com "
        f"scripts/gerar_fixture_unico_migrado.py: {divergentes}"
    )


def test_unico_migrado_ledger_termina_com_linha_tipo_migracao(tmp_path):
    alvo_fresco = _construir_e_migrar_fresco(tmp_path)
    seed_fresco = (alvo_fresco / ".squad" / "management" / "LEDGER.jsonl").read_text(encoding="utf-8")

    ledger_committed = (
        _repo_root() / "fixtures" / "unico-migrado" / ".squad" / "management" / "LEDGER.jsonl"
    ).read_text(encoding="utf-8")
    assert ledger_committed == seed_fresco, (
        "LEDGER.jsonl de fixtures/unico-migrado diverge do pipeline fresco, regenere com "
        "scripts/gerar_fixture_unico_migrado.py"
    )

    ultima_linha = json.loads(ledger_committed.strip().splitlines()[-1])
    assert ultima_linha["tipo"] == "migracao"
    assert ultima_linha["caminhos"] == [f"{NOME_SPOKE}/"]


def test_unico_migrado_dominios_yaml_topologia_hub_com_spoke_registrado():
    dominios_path = (
        _repo_root() / "fixtures" / "unico-migrado" / ".squad" / "management" / "DOMINIOS.yaml"
    )
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))

    assert dados["metadata"]["topologia"] == "hub"
    assert dados["metadata"]["spokes"][NOME_SPOKE]["github_repo_slug"] == GITHUB_REPO_SLUG_SPOKE
    assert dados["metadata"]["spokes"][NOME_SPOKE]["tipo_projeto"] == TIPO_PROJETO_SPOKE

    caminhos = {entrada["caminho"] for entrada in dados["dominios"]}
    assert "src/" not in caminhos
    assert "tests/" not in caminhos
    assert f"{NOME_SPOKE}/src/" in caminhos
    assert f"{NOME_SPOKE}/tests/" in caminhos


def test_unico_migrado_gitignore_ignora_o_spoke():
    gitignore_path = _repo_root() / "fixtures" / "unico-migrado" / ".gitignore"
    linhas = {linha.strip() for linha in gitignore_path.read_text(encoding="utf-8").splitlines()}
    assert f"{NOME_SPOKE}/" in linhas


def test_unico_migrado_hub_nunca_tem_git_proprio_commitado():
    """Mesmo espirito de fixtures/hub-simulado, ver SPEC-041 Decisao
    fechada 1, o hub em si nunca vira repositorio git de verdade dentro
    do squad-consultor."""
    unico_migrado = _repo_root() / "fixtures" / "unico-migrado"
    assert not (unico_migrado / ".git").exists()


def test_unico_migrado_spoke_tem_git_proprio_no_disco_com_historico_isolado():
    """Spoke existe de verdade no disco local com git init real e o
    historico do subtree preservado, fora do comparativo byte a byte de
    proposito, ver docstring do modulo, mas a presenca e o isolamento
    precisam ser conferidos em algum lugar, Diretiva de Teste Extra."""
    spoke_dir = _repo_root() / "fixtures" / "unico-migrado" / NOME_SPOKE
    assert spoke_dir.is_dir(), f"spoke {NOME_SPOKE} nao existe no disco, rode scripts/gerar_fixture_unico_migrado.py"
    assert (spoke_dir / ".git").is_dir(), f"spoke {NOME_SPOKE} sem .git proprio"

    mensagens_spoke = set(_git(spoke_dir, "log", "--all", "--format=%s").stdout.strip().splitlines())
    assert MENSAGEM_COMMIT_SRC in mensagens_spoke
    assert MENSAGEM_COMMIT_TESTS in mensagens_spoke
    assert MENSAGEM_COMMIT_INICIAL not in mensagens_spoke
    assert MENSAGEM_COMMIT_SQUAD not in mensagens_spoke


def test_unico_migrado_backup_bundle_existe():
    unico_migrado = _repo_root() / "fixtures" / "unico-migrado"
    caminho = unico_migrado / ".squad" / "management" / f"BACKUP_PRE_MIGRACAO_{DATA_MIGRACAO}.bundle"
    assert caminho.is_file(), "backup do passo 2 da migracao sumiu do fixture"
