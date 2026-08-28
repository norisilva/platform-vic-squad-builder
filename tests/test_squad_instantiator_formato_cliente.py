"""SPEC-062, item 2 do Plano de testes. Cobre a materializacao condicional
de `.github/agents/*.agent.md` pros tres agentes isolados de produto que
`scripts/squad_instantiator.py` ganhou com `--formato-cliente`.

Os oito subitens rodam contra o `template/` real, sem mock, mesmo padrao
de `tests/test_pipeline_e2e.py`. O subitem 8, cenario raro de alvo sem
`.claude/agents/`, chama `_materializar_agentes_isolados_copilot` direto,
os outros sete passam pelo `main()` de verdade via subprocess.
"""

import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import squad_instantiator as si  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTANTIATOR_SCRIPT = REPO_ROOT / "scripts" / "squad_instantiator.py"

AGENTES_ISOLADOS = [
    "agente-vic-reviewer",
    "agente-vic-qa",
    "agente-vic-reviewer-guardrails",
]


def _config_data():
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


def _rodar_instantiator(config_path: Path, target_dir: Path, formato_cliente=None):
    cmd = [sys.executable, str(INSTANTIATOR_SCRIPT), "--config", str(config_path), "--target", str(target_dir)]
    if formato_cliente is not None:
        cmd += ["--formato-cliente", formato_cliente]
    return __import__("subprocess").run(cmd, capture_output=True, text=True)


def _linha_tools(conteudo, nome):
    m = re.search(r"^tools:\s*(.+)$", conteudo, re.MULTILINE)
    assert m is not None, f"{nome} sem linha tools"
    return m.group(1).strip()


def test_2_1_formato_claude_default_nao_gera_github_agents():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res = _rodar_instantiator(config_path, target_dir)
        assert res.returncode == 0, res.stderr
        assert not (target_dir / ".github" / "agents").exists()

        # Omitido tambem, mesmo default.
        target_dir_2 = base / "alvo2"
        res2 = _rodar_instantiator(config_path, target_dir_2, formato_cliente=None)
        assert res2.returncode == 0, res2.stderr
        assert not (target_dir_2 / ".github" / "agents").exists()


def test_2_2_formato_copilot_gera_tres_agent_md_corretos():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res = _rodar_instantiator(config_path, target_dir, formato_cliente="copilot")
        assert res.returncode == 0, res.stderr

        agents_copilot_dir = target_dir / ".github" / "agents"
        for nome in AGENTES_ISOLADOS:
            destino = agents_copilot_dir / f"{nome}.agent.md"
            assert destino.exists(), f"{destino} nao foi gerado"
            conteudo = destino.read_text(encoding="utf-8")
            linha = _linha_tools(conteudo, nome)
            assert linha.startswith("[") and linha.endswith("]"), f"{nome}: tools nao e array: {linha!r}"
            assert "disable-model-invocation: true" in conteudo
            assert "user-invocable: true" in conteudo
            assert not re.search(r"^infer:", conteudo, re.MULTILINE), f"{nome} ainda tem infer: sobrando"


def test_2_3_claude_agents_permanece_intocado_aditivo():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")

        target_so_claude = base / "alvo_claude"
        res1 = _rodar_instantiator(config_path, target_so_claude, formato_cliente="claude")
        assert res1.returncode == 0, res1.stderr

        target_com_copilot = base / "alvo_copilot"
        res2 = _rodar_instantiator(config_path, target_com_copilot, formato_cliente="copilot")
        assert res2.returncode == 0, res2.stderr

        for nome in AGENTES_ISOLADOS:
            fonte_so_claude = (target_so_claude / ".claude" / "agents" / f"{nome}.md").read_text(encoding="utf-8")
            fonte_com_copilot = (target_com_copilot / ".claude" / "agents" / f"{nome}.md").read_text(encoding="utf-8")
            assert fonte_so_claude == fonte_com_copilot, f"{nome}: .claude/agents mudou por causa do formato copilot"


def test_2_4_ambos_os_diretorios_presentes_e_corretos():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res = _rodar_instantiator(config_path, target_dir, formato_cliente="claude,copilot")
        assert res.returncode == 0, res.stderr

        for nome in AGENTES_ISOLADOS:
            assert (target_dir / ".claude" / "agents" / f"{nome}.md").exists()
            assert (target_dir / ".github" / "agents" / f"{nome}.agent.md").exists()


def test_2_5_formato_copilot_nao_duplica_skills():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res = _rodar_instantiator(config_path, target_dir, formato_cliente="copilot")
        assert res.returncode == 0, res.stderr
        assert not (target_dir / ".github" / "skills").exists()


def test_2_6_idempotencia_dois_runs_seguidos_conteudo_identico():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res1 = _rodar_instantiator(config_path, target_dir, formato_cliente="copilot")
        assert res1.returncode == 0, res1.stderr
        conteudos_1 = {
            nome: (target_dir / ".github" / "agents" / f"{nome}.agent.md").read_text(encoding="utf-8")
            for nome in AGENTES_ISOLADOS
        }

        res2 = _rodar_instantiator(config_path, target_dir, formato_cliente="copilot")
        assert res2.returncode == 0, res2.stderr
        conteudos_2 = {
            nome: (target_dir / ".github" / "agents" / f"{nome}.agent.md").read_text(encoding="utf-8")
            for nome in AGENTES_ISOLADOS
        }

        assert conteudos_1 == conteudos_2


def test_2_7_regressao_de_formato_remove_orfaos():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        config_path = base / "squad_config.json"
        config_path.write_text(json.dumps(_config_data()), encoding="utf-8")
        target_dir = base / "alvo"

        res1 = _rodar_instantiator(config_path, target_dir, formato_cliente="claude,copilot")
        assert res1.returncode == 0, res1.stderr
        agents_copilot_dir = target_dir / ".github" / "agents"
        for nome in AGENTES_ISOLADOS:
            assert (agents_copilot_dir / f"{nome}.agent.md").exists()

        res2 = _rodar_instantiator(config_path, target_dir, formato_cliente="claude")
        assert res2.returncode == 0, res2.stderr
        for nome in AGENTES_ISOLADOS:
            assert not (agents_copilot_dir / f"{nome}.agent.md").exists(), (
                f"{nome}.agent.md orfao nao foi removido na regressao copilot->claude"
            )


def test_2_8_alvo_sem_claude_agents_nao_quebra_so_avisa(capsys):
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo_sem_claude_agents"
        target_dir.mkdir()

        si._materializar_agentes_isolados_copilot(str(target_dir), "copilot")

        captured = capsys.readouterr()
        assert "AVISO" in captured.err
        assert not (target_dir / ".github" / "agents").exists()
