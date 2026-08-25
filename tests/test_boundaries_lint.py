"""SPEC-024, teste do lint informativo de referencia a docs/AGENT_BOUNDARIES.md.

A exigencia de citacao textual nos seis agent.md da Fabrica foi
depreciada, substituida pelas travas deterministicas em codigo. O
lint deixou de falhar o build, estes testes cobrem so o
comportamento informativo que sobrou.
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import boundaries_lint as bl  # noqa: E402


def test_cli_sempre_retorna_0():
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
