"""SPEC-017.

squad_qa_setup.py e skeleton por design, RENDERERS vazio ate SPEC-018 e
SPEC-020 entregarem a primeira skill guardrails-qa-* de verdade. Estes
testes cobrem o contrato de entrada/saida que SPEC-017 exige hoje, nao
instalacao real de guardrail de QA, isso fica para quando SPEC-020
existir.
"""

import sys
import json
import subprocess
import tempfile
from pathlib import Path


def get_config_data():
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


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _build_squad(temp_dir: Path) -> Path:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

    builder_script = _repo_root() / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_path), "--target", str(target_dir)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def _qa_setup_script():
    return _repo_root() / "scripts" / "squad_qa_setup.py"


def test_qa_setup_selecao_vazia_status_ok():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_qa_selecionados": [],
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "qa_report.json"
        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == []
        assert report["guardrails_ignorados"] == []


def test_qa_setup_k6_instala_de_verdade():
    # SPEC-020 entregou guardrails-qa-k6, RENDERERS deixou de estar vazio,
    # k6 agora e o primeiro guardrail de QA que de fato instala.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_qa_selecionados": ["k6_load_test"],
            "contexto_infra": {"base_url": "http://localhost:8080", "ambiente_alvo": "staging", "vus": 15},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "qa_report.json"
        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == ["k6_load_test"]
        assert report["guardrails_ignorados"] == []

        k6_script = target_dir / ".squad" / "qa" / "guardrails" / "k6" / "k6-script.js"
        assert k6_script.is_file()
        assert "vus: 15" in k6_script.read_text(encoding="utf-8")


def test_qa_setup_playwright_ainda_nao_implementado_vai_para_ignorados():
    # playwright continua catalogo_apenas, SPEC-018, nenhuma skill real
    # existe ainda, mesmo comportamento gracioso que k6 tinha antes de
    # SPEC-020.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "frontend",
            "guardrails_qa_selecionados": ["playwright_e2e"],
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "qa_report.json"
        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "falhou"
        assert report["guardrails_ignorados"] == ["playwright_e2e"]
        assert "ainda nao implementado" in report["erros"][0]


def test_qa_setup_selecao_mista_status_ok_mas_ignorado_visivel_no_relatorio():
    # Achado da auditoria de SPEC-011 a SPEC-027, guardrail instalavel e
    # guardrail sem renderer na mesma chamada nunca tinha teste dedicado.
    # status agregado fica ok porque pelo menos um guardrail instalou,
    # mesma regra do reviewer-setup, mas o guardrail sem renderer precisa
    # continuar visivel em guardrails_ignorados e em erros, nunca some do
    # relatorio so porque outro guardrail da mesma chamada teve sucesso.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_qa_selecionados": ["k6_load_test", "playwright_e2e"],
            "contexto_infra": {"base_url": "http://localhost:8080", "ambiente_alvo": "staging", "vus": 15},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "qa_report.json"
        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == ["k6_load_test"]
        assert report["guardrails_ignorados"] == ["playwright_e2e"]
        assert any("ainda nao implementado" in erro for erro in report["erros"])

        k6_script = target_dir / ".squad" / "qa" / "guardrails" / "k6" / "k6-script.js"
        assert k6_script.is_file()


def test_qa_setup_sem_context_retorna_2():
    cmd = [sys.executable, str(_qa_setup_script())]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 2


def test_qa_setup_context_sem_campo_obrigatorio_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({"squad_root": temp_dir}), encoding="utf-8")

        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2


def test_qa_setup_squad_root_inexistente_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        context_path = Path(temp_dir) / "qa_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(Path(temp_dir) / "nunca_montado"),
            "tipo_projeto": "java_backend",
            "guardrails_qa_selecionados": [],
        }), encoding="utf-8")

        cmd = [sys.executable, str(_qa_setup_script()), "--context", str(context_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
