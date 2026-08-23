"""SPEC-038, Fluxo 1. O campo topologia_repositorio escolhido na
entrevista precisa sobreviver dentro da squad instanciada, em
metadata.topologia de DOMINIOS.yaml, mesmo padrao que SPEC-046 ja fechou
pra board em test_board_persistencia.py. squad_validator.py (SPEC-040)
ja le esse campo pra decidir hub versus unico, mas nada ainda produzia
esse campo de verdade, e nenhuma squad hub existia pra ele ler.

Hub tambem nao tem src/ nem tests/ proprios, ver SPEC-032 e SPEC-038.
Isso exige duas coisas ao mesmo tempo, squad_instantiator.py pular a
criacao das pastas DIR_SRC e DIR_TESTS, e DOMINIOS.yaml nao referenciar
esses dois caminhos, senao squad_validator.py falharia com caminho
inexistente pro proprio hub recem nascido, checar_dominios exige que todo
caminho listado exista no disco.

Estes testes provam que o campo atravessa toda a cadeia, entrevista ->
squad_config.json -> instanciacao -> DOMINIOS.yaml real dentro do alvo, e
que o comportamento condicional de hub fecha limpo contra
squad_validator.py real, etapa verify de squad_builder.py, nunca so
alegado.
"""
import json
import subprocess
import sys
import yaml
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def get_config_data(topologia="unico"):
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
        "{{TIPO_PROJETO}}": "python_backend",
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": topologia,
    }


def _build_squad(temp_dir: Path, topologia="unico") -> Path:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data(topologia=topologia)), encoding="utf-8")

    builder_script = _repo_root() / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_path), "--target", str(target_dir)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def test_topologia_hub_persiste_em_dominios_yaml(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="hub")
    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))
    assert dados["metadata"]["topologia"] == "hub"


def test_topologia_unico_persiste_em_dominios_yaml(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="unico")
    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))
    assert dados["metadata"]["topologia"] == "unico"


def test_squad_config_sem_topologia_falha_validacao(tmp_path):
    config_data = get_config_data()
    del config_data["{{TOPOLOGIA_REPOSITORIO}}"]
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    validator_script = _repo_root() / "scripts" / "squad_config_validator.py"
    res = subprocess.run(
        [sys.executable, str(validator_script), str(config_path)],
        capture_output=True, text=True,
    )
    assert res.returncode != 0
    assert "{{TOPOLOGIA_REPOSITORIO}}" in res.stdout


def test_squad_config_topologia_invalida_falha_validacao(tmp_path):
    config_data = get_config_data(topologia="monolito")
    config_path = tmp_path / "squad_config.json"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")

    validator_script = _repo_root() / "scripts" / "squad_config_validator.py"
    res = subprocess.run(
        [sys.executable, str(validator_script), str(config_path)],
        capture_output=True, text=True,
    )
    assert res.returncode != 0
    assert "{{TOPOLOGIA_REPOSITORIO}}" in res.stdout


def test_topologia_hub_nao_cria_dir_src_nem_dir_tests(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="hub")
    assert not (target_dir / "src").exists()
    assert not (target_dir / "tests").exists()


def test_topologia_unico_continua_criando_dir_src_e_dir_tests(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="unico")
    assert (target_dir / "src").is_dir()
    assert (target_dir / "tests").is_dir()


def test_topologia_hub_remove_dominios_de_src_e_tests(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="hub")
    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))
    caminhos = [d["caminho"] for d in dados["dominios"]]
    assert "src/" not in caminhos
    assert "tests/" not in caminhos


def test_topologia_unico_mantem_dominios_de_src_e_tests(tmp_path):
    target_dir = _build_squad(tmp_path, topologia="unico")
    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))
    caminhos = [d["caminho"] for d in dados["dominios"]]
    assert "src/" in caminhos
    assert "tests/" in caminhos


def test_topologia_hub_verify_passa_limpo_no_squad_validator(tmp_path):
    """Prova de ponta a ponta, squad_builder.py roda validate ->
    instantiate -> install_hook -> verify, e squad_validator.py real
    precisa fechar a etapa verify com status ok contra um hub sem
    src/tests, nunca falhar com caminho inexistente pros dois dominios
    que um hub nao tem."""
    target_dir = _build_squad(tmp_path, topologia="hub")
    report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    verify_stage = next(e for e in report if e["stage"] == "verify")
    assert verify_stage["status"] == "ok", verify_stage


def test_intake_parser_grava_topologia_no_squad_config(tmp_path):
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
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: hub
SQUAD_FORM_FIM
""", encoding="utf-8")

    cmd = [sys.executable, str(parser_script), str(input_file)]
    res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)

    config_path = repo_root / "squad_config.json"
    run_file_path = repo_root / "squad_run.json"

    try:
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        assert config["{{TOPOLOGIA_REPOSITORIO}}"] == "hub"
    finally:
        config_path.unlink(missing_ok=True)
        run_file_path.unlink(missing_ok=True)


def test_intake_parser_topologia_vazia_pendente(tmp_path):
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
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
SQUAD_FORM_FIM
""", encoding="utf-8")

    cmd = [sys.executable, str(parser_script), str(input_file)]
    res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)

    assert res.returncode == 1
    assert "PENDENTE: topologia_repositorio" in res.stdout


def test_intake_parser_topologia_invalida_pendente(tmp_path):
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
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: monolito
SQUAD_FORM_FIM
""", encoding="utf-8")

    cmd = [sys.executable, str(parser_script), str(input_file)]
    res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)

    assert res.returncode == 1
    assert "PENDENTE: topologia_repositorio" in res.stdout
