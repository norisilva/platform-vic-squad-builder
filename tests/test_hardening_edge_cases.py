"""Suite de resiliencia do Dia 1 do plano de hardening, ver
docs/MVP-HARDENING-PLAN.md. Cobre tres familias de desastre ambiental,
YAML quebrado, permissao negada na instalacao do hook git e caminhos
invalidos passados ao validador e ao montador. O contrato de cada teste
e sempre o mesmo, o sistema tem que falhar de forma previsivel, com
mensagem amigavel, nunca com stack trace cru nem abortando etapas que a
doutrina existente promete nunca abortar sozinhas.

Achados que motivaram correcao cirurgica durante a escrita desta suite:
- pipeline_common.instalar_hooks_git escrevia o hook sem proteger
  `Path.mkdir` nem `Path.open("w")`, PermissionError real na instalacao
  do hook derrubava squad_builder.py inteiro, contradizendo a propria
  docstring de squad_builder.run_builder, "install_hook nunca derruba a
  pipeline sozinho".
- squad_instantiator.main() chamava `os.makedirs(target_dir)` sem
  proteger, `--target` inacessivel ou com permissao negada estourava
  traceback cru em vez de erro amigavel com `sys.exit(1)`.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO_ROOT / "scripts"))
import pipeline_common  # noqa: E402
import squad_instantiator as si  # noqa: E402

sys.path.insert(0, str(REPO_ROOT / "template" / ".squad" / "management" / "tools"))
import dominios_loader  # noqa: E402


# ---------------------------------------------------------------------------
# Caos no YAML, dominios_loader.carregar_dominios_yaml
# ---------------------------------------------------------------------------

def _preparar_raiz_com_dominios(tmp_path: Path, conteudo: str) -> Path:
    management = tmp_path / ".squad" / "management"
    management.mkdir(parents=True)
    (management / "DOMINIOS.yaml").write_text(conteudo, encoding="utf-8")
    return tmp_path


def test_yaml_sintaticamente_quebrado_retorna_erro_amigavel_sem_estourar(tmp_path):
    raiz = _preparar_raiz_com_dominios(tmp_path, "dominios:\n  - a: [1, 2\n  b: nao fecha")

    dados, erro = dominios_loader.carregar_dominios_yaml(raiz)

    assert dados is None
    assert erro is not None
    assert "YAML invalido" in erro


def test_yaml_vazio_retorna_erro_semantico_amigavel(tmp_path):
    raiz = _preparar_raiz_com_dominios(tmp_path, "")

    dados, erro = dominios_loader.carregar_dominios_yaml(raiz)

    assert dados is None
    assert erro == "raiz do DOMINIOS.yaml nao e um mapa"


def test_yaml_com_permissao_de_leitura_negada_nao_propaga_excecao(tmp_path, monkeypatch):
    raiz = _preparar_raiz_com_dominios(tmp_path, "dominios: {}\n")

    def read_text_negado(self, *args, **kwargs):
        raise PermissionError(f"Acesso negado, {self}")

    monkeypatch.setattr(Path, "read_text", read_text_negado)

    dados, erro = dominios_loader.carregar_dominios_yaml(raiz)

    assert dados is None
    assert "DOMINIOS.yaml ilegivel" in erro


def test_dominios_yaml_ausente_retorna_erro_sem_tocar_disco(tmp_path):
    raiz = tmp_path / "sem_squad"
    raiz.mkdir()

    dados, erro = dominios_loader.carregar_dominios_yaml(raiz)

    assert dados is None
    assert erro == "mapa de dominios ausente em .squad/management/DOMINIOS.yaml"


# ---------------------------------------------------------------------------
# Desastre de permissao na instalacao do hook git,
# pipeline_common.instalar_hooks_git
# ---------------------------------------------------------------------------

def _git_init(repo: Path) -> None:
    repo.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True, cwd=str(repo))


def test_instalar_hooks_git_sem_permissao_de_escrita_nao_aborta_a_montagem(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    _git_init(repo)

    open_original = Path.open

    def open_recusa_escrita_do_hook(self, *args, **kwargs):
        modo = args[0] if args else kwargs.get("mode", "r")
        if self.name in pipeline_common.HOOKS and "w" in modo:
            raise PermissionError(f"Acesso negado, {self}")
        return open_original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_recusa_escrita_do_hook)

    report_data = []
    pipeline_common.instalar_hooks_git(report_data, repo)

    estagio = report_data[-1]
    assert estagio["stage"] == "install_hook"
    assert estagio["status"] == "aviso"
    assert "sem permissao para escrever" in estagio["summary"]
    assert not (repo / ".git" / "hooks" / "pre-commit").exists()


def test_instalar_hooks_git_sem_permissao_para_criar_diretorio_de_hooks_nao_aborta(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    _git_init(repo)
    shutil.rmtree(repo / ".git" / "hooks")

    def mkdir_negado(self, *args, **kwargs):
        raise PermissionError(f"Acesso negado, {self}")

    monkeypatch.setattr(Path, "mkdir", mkdir_negado)

    report_data = []
    pipeline_common.instalar_hooks_git(report_data, repo)

    estagio = report_data[-1]
    assert estagio["stage"] == "install_hook"
    assert estagio["status"] == "aviso"
    assert "sem permissao para criar" in estagio["summary"]


def test_instalar_hooks_git_com_permissao_normal_continua_marcando_ok(tmp_path):
    repo = tmp_path / "repo"
    _git_init(repo)

    report_data = []
    pipeline_common.instalar_hooks_git(report_data, repo)

    estagio = report_data[-1]
    assert estagio["status"] == "ok"
    assert (repo / ".git" / "hooks" / "pre-commit").exists()
    assert (repo / ".git" / "hooks" / "commit-msg").exists()


def test_run_builder_conclui_mesmo_com_hook_sem_permissao_de_escrita(tmp_path, monkeypatch):
    """Fim a fim, garante que squad_builder.run_builder de fato nao aborta
    quando so o install_hook falha por permissao, conforme prometido na
    docstring de run_builder."""
    from squad_builder import run_builder

    target_dir = tmp_path / "alvo"
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(_config_valida()), encoding="utf-8")

    open_original = Path.open

    def open_recusa_escrita_do_hook(self, *args, **kwargs):
        modo = args[0] if args else kwargs.get("mode", "r")
        if self.name in pipeline_common.HOOKS and "w" in modo:
            raise PermissionError(f"Acesso negado, {self}")
        return open_original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", open_recusa_escrita_do_hook)

    report_data = []
    run_builder(report_data, config_path, target_dir, REPO_ROOT, git_init=True)

    stages = {e["stage"]: e for e in report_data}
    assert stages["instantiate"]["status"] == "ok"
    assert stages["install_hook"]["status"] == "aviso"
    assert stages["verify"]["status"] == "ok"


# ---------------------------------------------------------------------------
# Caminhos alienigenas, squad_config_validator e squad_instantiator
# ---------------------------------------------------------------------------

def _config_valida() -> dict:
    return {
        "{{PATH_LEDGER}}": ".squad/management/LEDGER.jsonl",
        "{{PATH_DOMINIOS}}": ".squad/management/DOMINIOS.yaml",
        "{{PATH_ADVISORS}}": ".squad/integration/ADVISORS.yaml",
        "{{PATH_QUALITY_GATES}}": ".squad/management/general-rules/QUALITY_GATES.md",
        "{{PATH_PROCESS}}": ".squad/management/general-rules/PROCESS.md",
        "{{PATH_PROTOCOLO_WORKTREES}}": ".squad/management/PROTOCOLO_WORKTREES.md",
        "{{PATH_FEATURE_SPEC_TEMPLATE}}": ".squad/planning/templates/FEATURE_SPEC_TEMPLATE.md",
        "{{DIR_DOCS_FEATURES}}": "docs/features/",
        "{{DIR_DOCS_ARCH}}": "docs/architecture/",
        "{{DIR_DOCS_GUIDES}}": "docs/guides/",
        "{{DIR_SKILLS}}": ".claude/skills/",
        "{{DIR_AGENTS}}": ".claude/agents/",
        "{{DIR_SRC}}": "src/",
        "{{DIR_TESTS}}": "tests/",
        "{{DIR_QA}}": ".squad/qa/",
        "{{DIR_CODE_REVIEW}}": ".squad/code_review/",
        "{{DIR_TOOLS}}": ".squad/management/tools/",
        "{{NOME_DO_PROJETO}}": "Nome Real do Projeto",
        "{{GITHUB_REPO_SLUG}}": "owner/repo-teste",
        "{{TIPO_PROJETO}}": "java_backend",
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


def _rodar_validador(tmp_path: Path, overrides: dict) -> subprocess.CompletedProcess:
    config = _config_valida()
    config.update(overrides)
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")

    validador = REPO_ROOT / "scripts" / "squad_config_validator.py"
    return subprocess.run(
        [sys.executable, str(validador), str(config_path)],
        capture_output=True, text=True,
    )


def test_validador_rejeita_caminho_absoluto_sem_tocar_disco(tmp_path):
    res = _rodar_validador(tmp_path, {"{{DIR_SRC}}": "/etc/absurdo/"})

    assert res.returncode == 2
    assert "caminho relativo, nao absoluto" in res.stdout


def test_validador_rejeita_caminho_absoluto_estilo_windows_sem_tocar_disco(tmp_path):
    res = _rodar_validador(tmp_path, {"{{DIR_SRC}}": "C:/windows/absurdo/"})

    assert res.returncode == 2
    assert "caminho relativo, nao absoluto" in res.stdout


def test_validador_rejeita_traversal_de_diretorio(tmp_path):
    res = _rodar_validador(tmp_path, {"{{DIR_TESTS}}": "../../fora/"})

    assert res.returncode == 2
    assert "traversal" in res.stdout


def test_montador_com_target_em_caminho_absurdo_falha_com_erro_amigavel(tmp_path, monkeypatch):
    """`--target` cujo makedirs estoura OSError, caminho alienigena ou
    sem permissao, precisa terminar com erro amigavel e sys.exit(1),
    nunca com traceback cru."""
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(_config_valida()), encoding="utf-8")
    target_dir = tmp_path / "alvo_absurdo"

    makedirs_original = si.os.makedirs

    def makedirs_negado(caminho, *args, **kwargs):
        if Path(caminho).resolve() == target_dir.resolve():
            raise PermissionError(f"Acesso negado, {caminho}")
        return makedirs_original(caminho, *args, **kwargs)

    monkeypatch.setattr(si.os, "makedirs", makedirs_negado)
    monkeypatch.setattr(sys, "argv", ["squad_instantiator.py", "--config", str(config_path), "--target", str(target_dir)])

    with pytest.raises(SystemExit) as excinfo:
        si.main()

    assert excinfo.value.code == 1
    assert not target_dir.exists()


def test_montador_com_config_inexistente_falha_amigavel_sem_tocar_target(tmp_path, monkeypatch):
    config_path = tmp_path / "nao_existe.json"
    target_dir = tmp_path / "alvo"

    monkeypatch.setattr(sys, "argv", ["squad_instantiator.py", "--config", str(config_path), "--target", str(target_dir)])

    with pytest.raises(SystemExit) as excinfo:
        si.main()

    assert excinfo.value.code == 1
    assert not target_dir.exists()
