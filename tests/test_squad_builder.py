"""SPEC-012 e SPEC-025.

squad_builder.py precisa produzir exatamente o mesmo resultado que os
quatro primeiros estagios de squad_pipeline.py sempre produziram, e
precisa reusar o resolvedor de hooks corrigido, nunca reimplementar a
resolucao de diretorio do zero. Os dois testes de hook mais sensiveis,
core.hooksPath customizado e squad aninhada sem `.git` proprio, sao
espelhados aqui de proposito, mesmo padrao de squad_aninhada em
test_pipeline_e2e.py, para provar que a extracao nao perdeu a correcao
de SPEC-004.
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
        "{{TIPO_PROJETO}}": "python_backend",
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


def _git_init(target_dir: Path):
    target_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=target_dir, check=True)


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _builder_script():
    return _repo_root() / "scripts" / "squad_builder.py"


def test_builder_golden_via_config_e_target():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[PIPELINE OK]" in res.stdout

        report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
        assert report_path.exists()
        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert [e["stage"] for e in report] == ["validate", "instantiate", "install_hook", "verify"]
        assert all(e["status"] == "ok" for e in report)


def test_builder_via_run_file():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        run_file_path = Path(temp_dir) / "squad_run.json"
        run_file_path.write_text(json.dumps({
            "config": str(config_path),
            "target": str(target_dir),
            "board": "none",
        }), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--run-file", str(run_file_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert (target_dir / ".squad" / "management" / "pipeline_report.json").exists()


def test_builder_run_file_incompleto_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        run_file_path = Path(temp_dir) / "squad_run.json"
        run_file_path.write_text(json.dumps({"target": "algum_lugar"}), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--run-file", str(run_file_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2


def test_builder_sem_run_file_nem_config_e_target_retorna_2():
    cmd = [sys.executable, str(_builder_script())]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 2


def test_builder_validate_falha_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        data = get_config_data()
        del data["{{TIPO_PROJETO}}"]
        config_path.write_text(json.dumps(data), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2

        report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
        assert report_path.exists()
        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert report[-1]["stage"] == "validate"
        assert report[-1]["status"] == "falha"


def test_builder_install_hook_respeita_core_hookspath_configurado():
    # Regressao SPEC-025, mesma prova que ja existe para squad_pipeline.py
    # em test_pipeline_e2e.py, repetida aqui para provar que squad_builder.py
    # nao reimplementou a resolucao de diretorio do zero.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)
        subprocess.run(["git", "config", "core.hooksPath", ".githooks-empresa"], cwd=target_dir, check=True)

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert not (target_dir / ".git" / "hooks" / "pre-commit").exists()
        hook_customizado = target_dir / ".githooks-empresa" / "pre-commit"
        assert hook_customizado.is_file()
        assert "squad_validator.py" in hook_customizado.read_text(encoding="utf-8")


def test_builder_sem_flag_git_init_nao_cria_repositorio():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert not (target_dir / ".git").exists()
        report = json.loads((target_dir / ".squad" / "management" / "pipeline_report.json").read_text(encoding="utf-8"))
        assert "git_init" not in [e["stage"] for e in report]
        install_hook = next(e for e in report if e["stage"] == "install_hook")
        assert "nao e reconhecido como raiz de repositorio git" in install_hook["summary"]


def test_builder_com_flag_git_init_cria_repositorio_e_instala_hook():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir), "--git-init"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert (target_dir / ".git").exists()
        report = json.loads((target_dir / ".squad" / "management" / "pipeline_report.json").read_text(encoding="utf-8"))
        assert [e["stage"] for e in report] == ["validate", "instantiate", "git_init", "install_hook", "verify"]
        git_init_stage = next(e for e in report if e["stage"] == "git_init")
        assert git_init_stage["status"] == "ok"
        assert "inicializado" in git_init_stage["summary"]
        install_hook = next(e for e in report if e["stage"] == "install_hook")
        assert install_hook["status"] == "ok"
        assert (target_dir / ".git" / "hooks" / "pre-commit").exists()


def test_builder_com_flag_git_init_em_alvo_ja_versionado_pula_sem_recriar():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir), "--git-init"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        report = json.loads((target_dir / ".squad" / "management" / "pipeline_report.json").read_text(encoding="utf-8"))
        git_init_stage = next(e for e in report if e["stage"] == "git_init")
        assert git_init_stage["status"] == "ok"
        assert "ja e raiz de repositorio git" in git_init_stage["summary"]


def test_builder_repassa_formato_cliente_copilot_pro_instantiator():
    # SPEC-062, item 5 do Plano de correcao. squad_builder.py so repassa
    # --formato-cliente pro subprocess de squad_instantiator.py, quem
    # materializa de verdade e o instanciador, ja coberto em
    # tests/test_squad_instantiator_formato_cliente.py. Aqui confirma so
    # que a flag chega inteira ate o alvo final.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [
            sys.executable, str(_builder_script()),
            "--config", str(config_path), "--target", str(target_dir),
            "--formato-cliente", "copilot",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        agents_copilot_dir = target_dir / ".github" / "agents"
        for nome in ("agente-vic-reviewer", "agente-vic-qa", "agente-vic-reviewer-guardrails"):
            assert (agents_copilot_dir / f"{nome}.agent.md").exists(), (
                f"{nome}.agent.md nao foi materializado, --formato-cliente nao chegou no instantiator"
            )


def test_builder_sem_flag_formato_cliente_preserva_default_claude():
    # Retrocompatibilidade de chamada direta sem a flag nova.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert not (target_dir / ".github" / "agents").exists()


def test_builder_install_hook_nao_escreve_no_repo_de_fora_quando_squad_aninhada_sem_git_proprio():
    # Regressao SPEC-025, mesma prova de squad_pipeline.py, repetida aqui.
    with tempfile.TemporaryDirectory() as temp_dir:
        monorepo = Path(temp_dir) / "monorepo"
        _git_init(monorepo)
        target_dir = monorepo / "squad_aninhada"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(_builder_script()), "--config", str(config_path), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert not (monorepo / ".git" / "hooks" / "pre-commit").exists()
        assert not (target_dir / ".git").exists()
