"""SPEC-056. squad_instantiator.py escolhe o perfil de instrucoes do
Copilot pelo valor de {{TIPO_PROJETO}}, grava o escolhido como
.github/copilot-instructions.md no alvo e remove .github/copilot-profiles/
do alvo final, mesmo padrao de invocacao direta de tests/test_squad_builder.py,
so que contra squad_instantiator.py isolado, sem passar pelas outras etapas
da pipeline.
"""

import sys
import json
import subprocess
import tempfile
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _instantiator_script() -> Path:
    return _repo_root() / "scripts" / "squad_instantiator.py"


def get_config_data(tipo_projeto: str) -> dict:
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
        "{{TIPO_PROJETO}}": tipo_projeto,
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


def _rodar_instanciador(temp_dir: str, tipo_projeto: str) -> subprocess.CompletedProcess:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data(tipo_projeto)), encoding="utf-8")

    cmd = [sys.executable, str(_instantiator_script()), "--config", str(config_path), "--target", str(target_dir)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def test_tipo_projeto_java_backend_seleciona_perfil_microsservicos():
    perfil_fonte = _repo_root() / "template" / ".github" / "copilot-profiles" / "java-microservices-agentic.md"
    esperado = perfil_fonte.read_text(encoding="utf-8").replace("{{DIR_DOCS_ARCH}}", "docs/architecture/")

    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _rodar_instanciador(temp_dir, "java_backend")

        instrucoes_path = target_dir / ".github" / "copilot-instructions.md"
        assert instrucoes_path.is_file()
        assert instrucoes_path.read_text(encoding="utf-8") == esperado

        assert not (target_dir / ".github" / "copilot-profiles").exists()


def test_tipo_projeto_diferente_de_java_backend_seleciona_perfil_default():
    perfil_fonte = _repo_root() / "template" / ".github" / "copilot-profiles" / "default.md"
    esperado = perfil_fonte.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _rodar_instanciador(temp_dir, "python_backend")

        instrucoes_path = target_dir / ".github" / "copilot-instructions.md"
        assert instrucoes_path.is_file()
        assert instrucoes_path.read_text(encoding="utf-8") == esperado

        assert not (target_dir / ".github" / "copilot-profiles").exists()
