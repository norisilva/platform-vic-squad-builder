"""SPEC-014, SPEC-015 e SPEC-016.

Todo teste aqui monta o alvo de verdade primeiro chamando squad_builder.py,
sem mock, so entao roda squad_reviewer_setup.py contra a squad real,
mesma disciplina de test_squad_cards_generator.py.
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


def _reviewer_setup_script():
    return _repo_root() / "scripts" / "squad_reviewer_setup.py"


def test_reviewer_setup_instala_checkstyle_pmd_spotbugs():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["checkstyle", "pmd", "spotbugs"],
            "contexto_stack": {"java_version": "21", "spring_boot": False, "multimodulo": False},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[PIPELINE OK]" in res.stdout

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert set(report["guardrails_instalados"]) == {"checkstyle", "pmd", "spotbugs"}
        assert report["guardrails_ignorados"] == []
        assert report["erros"] == []

        # caminho exato que cada SKILL.md ja documentava na secao
        # Artefatos, .squad/code_review/guardrails/<ferramenta>/, nunca a
        # raiz da squad.
        assert (target_dir / ".squad" / "code_review" / "guardrails" / "checkstyle" / "checkstyle.xml").is_file()
        assert (target_dir / ".squad" / "code_review" / "guardrails" / "pmd" / "pmd-ruleset.xml").is_file()
        assert (target_dir / ".squad" / "code_review" / "guardrails" / "spotbugs" / "spotbugs-config.xml").is_file()
        assert (target_dir / ".squad" / "code_review" / "guardrails" / "spotbugs" / "spotbugs-exclude.xml").is_file()


def test_reviewer_setup_archunit_springboot_escreve_classe_java():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["archunit-springboot"],
            "contexto_stack": {"java_version": "21", "spring_boot": True, "base_package": "com.acme.projeto"},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["guardrails_instalados"] == ["archunit-springboot"]

        classe = target_dir / "src" / "test" / "java" / "com" / "acme" / "projeto" / "SpringBootConventionsTest.java"
        assert classe.is_file()


def test_reviewer_setup_nomenclatura_escreve_no_modulo_e_em_out_dir():
    # SPEC-028, achado da auditoria de SPEC-011 a SPEC-027, nomenclatura
    # tinha skill, renderer e SKILL.md completos mas nao estava mapeada em
    # RENDERERS, cai em ignorados como id desconhecido. Modo novo,
    # module_root_e_out_dir, passa --module-root e --out-dir na mesma
    # chamada, unico guardrail que escreve nos dois lugares de uma vez.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["nomenclatura"],
            "contexto_stack": {"java_version": "21", "base_package": "com.acme.projeto"},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == ["nomenclatura"]
        assert report["guardrails_ignorados"] == []

        classe = target_dir / "src" / "test" / "java" / "com" / "acme" / "projeto" / "NomenclaturaTest.java"
        assert classe.is_file()

        # caminho exato que guardrails-backend-nomenclatura/SKILL.md documenta
        # na secao Artefatos, .squad/code_review/guardrails/nomenclatura/.
        config = target_dir / ".squad" / "code_review" / "guardrails" / "nomenclatura" / "checkstyle-naming.xml"
        assert config.is_file()


def test_reviewer_setup_comentarios_escreve_no_caminho_documentado():
    # Mesmo achado de SPEC-028, comentarios tambem tinha skill completa
    # sem entrada em RENDERERS, modo out_file de uso comum, sem novidade
    # de dispatch.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["comentarios"],
            "contexto_stack": {},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == ["comentarios"]
        assert report["guardrails_ignorados"] == []

        # caminho exato que guardrails-backend-comentarios/SKILL.md documenta
        # na secao Artefatos, .squad/code_review/guardrails/comentarios/.
        script = target_dir / ".squad" / "code_review" / "guardrails" / "comentarios" / "checar_comentarios.py"
        assert script.is_file()


def test_reviewer_setup_id_desconhecido_vai_para_ignorados_sem_falhar_o_lote():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["checkstyle", "eslint-nao-existe-em-java"],
            "contexto_stack": {},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "ok"
        assert report["guardrails_instalados"] == ["checkstyle"]
        assert report["guardrails_ignorados"] == ["eslint-nao-existe-em-java"]
        assert len(report["erros"]) == 1


def test_reviewer_setup_todos_ignorados_status_falhou():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(target_dir),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["nao-existe"],
            "contexto_stack": {},
        }), encoding="utf-8")

        report_path = Path(temp_dir) / "reviewer_report.json"
        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path), "--report-out", str(report_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1

        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report["status"] == "falhou"


def test_reviewer_setup_sem_context_retorna_2():
    cmd = [sys.executable, str(_reviewer_setup_script())]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 2


def test_reviewer_setup_squad_root_inexistente_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        context_path = Path(temp_dir) / "reviewer_context.json"
        context_path.write_text(json.dumps({
            "squad_root": str(Path(temp_dir) / "nunca_montado"),
            "tipo_projeto": "java_backend",
            "guardrails_selecionados": ["checkstyle"],
        }), encoding="utf-8")

        cmd = [sys.executable, str(_reviewer_setup_script()), "--context", str(context_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
