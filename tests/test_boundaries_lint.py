"""SPEC-024, teste do lint opcional de referencia a docs/AGENT_BOUNDARIES.md."""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import boundaries_lint as bl  # noqa: E402


def test_todos_os_seis_agentes_da_fabrica_citam_o_documento():
    agentes = bl.coletar_agentes_fabrica()
    nomes = {a.name for a in agentes}
    assert bl.AGENTES_FABRICA_OBRIGATORIOS <= nomes, "algum agente obrigatorio nao existe em agent/"
    for a in agentes:
        if a.name in bl.AGENTES_FABRICA_OBRIGATORIOS:
            assert bl._cita_o_documento(a), f"{a.name} nao cita {bl.CITACAO}"


def test_cli_retorna_0_quando_obrigatorios_ok():
    repo_root = Path(__file__).resolve().parent.parent
    script = repo_root / "scripts" / "boundaries_lint.py"
    res = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    assert "[OK]" in res.stdout


def test_deteccao_de_arquivo_sem_referencia(tmp_path):
    arquivo = tmp_path / "sem-referencia.agent.md"
    arquivo.write_text("---\nname: x\n---\nnada aqui\n", encoding="utf-8")
    assert bl._cita_o_documento(arquivo) is False

    arquivo2 = tmp_path / "com-referencia.agent.md"
    arquivo2.write_text("cita docs/AGENT_BOUNDARIES.md aqui\n", encoding="utf-8")
    assert bl._cita_o_documento(arquivo2) is True
