"""Testes de staging_guard.py, SPEC-004.

Cobre o bug real, squad instanciada que nao e sua propria raiz de
repositorio git, por exemplo aninhada dentro de um monorepo ou de um
ambiente de teste, recebia de git diff --cached --name-only caminhos
relativos a raiz fisica do .git, que nunca batiam com os prefixos do
DOMINIOS.yaml daquela squad.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (
    REPO_ROOT / "template" / ".squad" / "management" / "tools" / "staging_guard.py"
)

DOMINIOS_YAML = """\
dominios:
  - caminho: "src/"
    dono: brad-dev
  - caminho: ".squad/code_review/"
    dono: brad-reviewer
"""


def _git(cwd: Path, *args: str):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


def _preparar_squad(raiz: Path):
    (raiz / ".squad" / "management").mkdir(parents=True, exist_ok=True)
    (raiz / ".squad" / "management" / "DOMINIOS.yaml").write_text(DOMINIOS_YAML, encoding="utf-8")
    (raiz / "src").mkdir(parents=True, exist_ok=True)
    (raiz / ".squad" / "code_review").mkdir(parents=True, exist_ok=True)


def _rodar_guard(cwd_repo_git: Path, squad_root: Path):
    script_copiado = squad_root / ".squad" / "management" / "tools" / "staging_guard.py"
    script_copiado.parent.mkdir(parents=True, exist_ok=True)
    script_copiado.write_bytes(SCRIPT.read_bytes())
    resultado = subprocess.run(
        [sys.executable, str(script_copiado)],
        cwd=cwd_repo_git,
        capture_output=True,
        text=True,
    )
    return resultado


def test_squad_e_propria_raiz_git_caminho_unico_sem_dono_ainda_falha(tmp_path):
    # Caso ja coberto antes da correcao, precisa continuar funcionando.
    raiz = tmp_path / "squad"
    _preparar_squad(raiz)
    _git(raiz, "init", "-q")
    (raiz / "sem_dono.txt").write_text("x", encoding="utf-8")
    _git(raiz, "add", "sem_dono.txt")

    resultado = _rodar_guard(raiz, raiz)
    assert resultado.returncode == 1
    assert "sem dono" in resultado.stdout


def test_squad_e_propria_raiz_git_dominio_unico_passa(tmp_path):
    raiz = tmp_path / "squad"
    _preparar_squad(raiz)
    _git(raiz, "init", "-q")
    (raiz / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(raiz, "add", "src/Arquivo.java")

    resultado = _rodar_guard(raiz, raiz)
    assert resultado.returncode == 0


def test_squad_aninhada_sem_git_proprio_reconhece_dominio_unico(tmp_path):
    # Regressao direta do bug, squad vive dentro de um monorepo maior,
    # sem .git proprio. git diff --cached --name-only devolve caminho
    # prefixado, "squad/src/Arquivo.java", que precisa ser normalizado
    # de volta pra "src/Arquivo.java" antes de casar com DOMINIOS.yaml.
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "squad/src/Arquivo.java")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    assert "caminho sem dono" not in resultado.stdout


def test_squad_aninhada_sem_git_proprio_ainda_detecta_cruzamento_de_dominio(tmp_path):
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    (squad_root / ".squad" / "code_review" / "regra.yaml").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "squad/src/Arquivo.java", "squad/.squad/code_review/regra.yaml")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 1
    assert "cruza dominios" in resultado.stdout
    # o caminho exibido no diagnostico precisa estar normalizado, sem o
    # prefixo "squad/", senao o operador nao acha o arquivo real
    assert "squad/src/Arquivo.java" not in resultado.stdout
    assert "src/Arquivo.java" in resultado.stdout


def test_arquivo_fora_da_arvore_da_squad_no_mesmo_monorepo_e_ignorado(tmp_path):
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (monorepo / "outro_projeto").mkdir()
    (monorepo / "outro_projeto" / "coisa.txt").write_text("x", encoding="utf-8")
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "outro_projeto/coisa.txt", "squad/src/Arquivo.java")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
