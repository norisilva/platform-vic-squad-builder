"""SPEC-027, teste de unidade do frontmatter gerado por instalar.py pro cliente Claude.

Roda instalar.instalar(...) de verdade contra um diretorio temporario,
sem mock, e confere que o frontmatter final de cada agente bate com o
formato que a fixture golden ja documenta como correto,
fixtures/squad-saudavel/.claude/agents/squad-consultor.agent.md linhas
4 a 14, tools sem colchetes nem aspas, disable-model-invocation em vez
de infer.
"""

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalar  # noqa: E402


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _instalar_para_claude(temp_dir: Path):
    base = Path(temp_dir)
    clientes = [("claude", base / ".claude")]
    instalar.instalar(clientes, is_global=False)
    return base / ".claude" / "agents"


def test_tools_gerado_sem_colchetes_nem_aspas():
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_claude(Path(temp_dir))
        for agent_file in agents_dir.glob("*.agent.md"):
            conteudo = agent_file.read_text(encoding="utf-8")
            m = re.search(r"^tools:\s*(.+)$", conteudo, re.MULTILINE)
            assert m is not None, f"{agent_file.name} sem linha tools"
            assert m.group(1) == "Read, Grep, Glob, Bash, Write", f"{agent_file.name}: {m.group(1)!r}"
            assert "[" not in m.group(1) and "'" not in m.group(1)


def test_disable_model_invocation_presente_quando_fonte_tem_infer_false():
    fonte_dir = _repo_root() / "agent"
    fontes_com_infer_false = [
        p.name for p in fonte_dir.glob("*.agent.md")
        if re.search(r"^infer:\s*false", p.read_text(encoding="utf-8"), re.MULTILINE)
    ]
    assert fontes_com_infer_false, "esperava pelo menos um agente fonte com infer: false pra este teste fazer sentido"

    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_claude(Path(temp_dir))
        for nome in fontes_com_infer_false:
            conteudo = (agents_dir / nome).read_text(encoding="utf-8")
            assert "disable-model-invocation: true" in conteudo, f"{nome} sem disable-model-invocation"
            assert not re.search(r"^infer:", conteudo, re.MULTILINE), f"{nome} ainda tem infer: sobrando"


def test_frontmatter_tools_e_disable_model_invocation_batem_com_fixture():
    """Compara so os dois campos de frontmatter que SPEC-027 corrige,
    tools e disable-model-invocation, contra a fixture golden. Nao compara
    o corpo do agente, a fixture descreve um sistema de seis invariantes
    incompativel com o dispatcher atual, ver "Achado Critico" em SPEC-013,
    so o formato de frontmatter e reaproveitado aqui, nunca o conteudo.
    """
    fixture_path = _repo_root() / "fixtures" / "squad-saudavel" / ".claude" / "agents" / "squad-consultor.agent.md"
    fixture_texto = fixture_path.read_text(encoding="utf-8")
    fixture_tools = re.search(r"^tools:\s*(.+)$", fixture_texto, re.MULTILINE).group(1)
    assert "disable-model-invocation: true" in fixture_texto

    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_claude(Path(temp_dir))
        gerado = (agents_dir / "squad-triagem.agent.md").read_text(encoding="utf-8")
        gerado_tools = re.search(r"^tools:\s*(.+)$", gerado, re.MULTILINE).group(1)
        assert gerado_tools == fixture_tools
        assert "disable-model-invocation: true" in gerado
