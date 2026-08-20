"""Testes estruturais do renderer da skill guardrails-backend-spotbugs.

SpotBugs fica no nivel basico por decisao, mesmo criterio de PMD e
checkstyle, sem integracao real pesada aqui.
"""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-spotbugs"
    / "scripts" / "render_spotbugs.py"
)


def _rodar(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    out_dir = tmp_path / "saida"
    cmd = [sys.executable, str(RENDER_SCRIPT), "--context", str(contexto_path), "--out-dir", str(out_dir)]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    return resultado, out_dir


def test_render_gera_os_dois_arquivos_com_defaults(tmp_path):
    resultado, out_dir = _rodar(tmp_path, {})
    assert resultado.returncode == 0, resultado.stderr
    config = (out_dir / "spotbugs-config.xml").read_text(encoding="utf-8")
    exclude = (out_dir / "spotbugs-exclude.xml").read_text(encoding="utf-8")
    assert "<effort>Max</effort>" in config
    assert "<threshold>Low</threshold>" in config
    assert "<failThreshold>Medium</failThreshold>" in config
    assert "${maven.multiModuleProjectDirectory}/.squad/code_review/guardrails/spotbugs/spotbugs-exclude.xml" in config
    assert "FindBugsFilter" in exclude


def test_render_config_e_exclude_sao_xml_bem_formado(tmp_path):
    _, out_dir = _rodar(tmp_path, {})
    ET.parse(out_dir / "spotbugs-exclude.xml")  # levanta ParseError se malformado
    ET.parse(out_dir / "spotbugs-config.xml")


def test_render_usa_contexto_customizado(tmp_path):
    resultado, out_dir = _rodar(tmp_path, {"threshold": "High"})
    assert resultado.returncode == 0, resultado.stderr
    assert "<threshold>High</threshold>" in (out_dir / "spotbugs-config.xml").read_text(encoding="utf-8")


def test_render_e_deterministico(tmp_path):
    _, dir1 = _rodar(tmp_path / "a", {})
    _, dir2 = _rodar(tmp_path / "b", {})
    assert (dir1 / "spotbugs-config.xml").read_bytes() == (dir2 / "spotbugs-config.xml").read_bytes()
