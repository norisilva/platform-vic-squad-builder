"""SPEC-046. O campo board escolhido na entrevista precisa sobreviver
dentro da squad instanciada, em metadata.board de DOMINIOS.yaml, para que
uma persona rodando depois da montagem consiga descobrir qual ferramenta
de board a squad usa sem depender de doutrina hardcoded no SKILL.md.

Antes desta SPEC, squad_config.json nunca carregava o campo board,
carregar_run_file em pipeline_common.py descartava o valor apos a
montagem, e DOMINIOS.yaml nunca ganhava esse dado. Estes testes provam
que o campo agora atravessa toda a cadeia, entrevista -> squad_config.json
-> instanciacao -> DOMINIOS.yaml real dentro do alvo.
"""
import json
import subprocess
import sys
import yaml
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def get_config_data(board="none"):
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
        "{{BOARD}}": board,
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


def _build_squad(temp_dir: Path, board="none") -> Path:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data(board=board)), encoding="utf-8")

    builder_script = _repo_root() / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_path), "--target", str(target_dir)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def test_board_persiste_em_dominios_yaml_apos_instanciacao(tmp_path):
    target_dir = _build_squad(tmp_path, board="jira")

    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))

    assert dados["metadata"]["board"] == "jira"


def test_board_none_tambem_persiste(tmp_path):
    target_dir = _build_squad(tmp_path, board="none")

    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))

    assert dados["metadata"]["board"] == "none"


def test_squad_config_sem_board_falha_validacao(tmp_path):
    """BOARD vira chave obrigatoria, run_file corrompido sem ela precisa
    ser pego cedo pelo validador, nao instanciar squad muda com doutrina
    de board indefinida."""
    config_data = get_config_data()
    del config_data["{{BOARD}}"]
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    validator_script = _repo_root() / "scripts" / "squad_config_validator.py"
    res = subprocess.run(
        [sys.executable, str(validator_script), str(config_path)],
        capture_output=True, text=True,
    )
    assert res.returncode != 0
    assert "{{BOARD}}" in res.stdout


def test_squad_config_board_invalido_falha_validacao(tmp_path):
    config_data = get_config_data(board="trello")
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    validator_script = _repo_root() / "scripts" / "squad_config_validator.py"
    res = subprocess.run(
        [sys.executable, str(validator_script), str(config_path)],
        capture_output=True, text=True,
    )
    assert res.returncode != 0
    assert "{{BOARD}}" in res.stdout


def test_intake_parser_grava_board_no_squad_config(tmp_path):
    """A entrevista ja pergunta e valida board hoje, mas o valor morria
    em squad_run.json. Prova que agora tambem chega em squad_config.json,
    a mesma chave que squad_instantiator.py usa para substituir marcador."""
    repo_root = _repo_root()
    parser_script = repo_root / "scripts" / "intake_parser.py"

    input_file = tmp_path / "input.txt"
    alvo = tmp_path / "alvo"
    input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src/
tests_dir: tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: jira
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")

    cmd = [sys.executable, str(parser_script), str(input_file)]
    res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)

    config_path = repo_root / "squad_config.json"
    run_file_path = repo_root / "squad_run.json"

    try:
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        assert config["{{BOARD}}"] == "jira"
    finally:
        config_path.unlink(missing_ok=True)
        run_file_path.unlink(missing_ok=True)
