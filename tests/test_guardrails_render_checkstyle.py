"""Testes do renderer da skill guardrails-backend-checkstyle."""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT
    / "template"
    / ".claude"
    / "skills"
    / "guardrails-backend-checkstyle"
    / "scripts"
    / "render_checkstyle.py"
)


def _rodar(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    saida_path = tmp_path / "checkstyle.xml"
    cmd = [
        sys.executable, str(RENDER_SCRIPT),
        "--context", str(contexto_path),
        "--out", str(saida_path),
    ]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    return resultado, saida_path


def test_render_aplica_defaults_sem_contexto(tmp_path):
    resultado, saida = _rodar(tmp_path, {})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert '<property name="max" value="120"/>' in texto
    assert '<property name="max" value="500"/>' in texto
    assert '<property name="max" value="60"/>' in texto
    assert 'severity" value="error"' in texto


def test_render_usa_contexto_customizado(tmp_path):
    resultado, saida = _rodar(tmp_path, {"max_line_length": 100})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert '<property name="max" value="100"/>' in texto
    # os outros dois continuam no default, contexto so sobrescreve o que veio
    assert '<property name="max" value="500"/>' in texto
    assert '<property name="max" value="60"/>' in texto


def test_render_produz_xml_bem_formado(tmp_path):
    _, saida = _rodar(tmp_path, {})
    arvore = ET.parse(saida)  # levanta ParseError se malformado
    raiz = arvore.getroot()
    assert raiz.tag == "module"
    assert raiz.attrib["name"] == "Checker"


def test_render_e_deterministico(tmp_path):
    _, saida1 = _rodar(tmp_path / "a", {"max_line_length": 90})
    _, saida2 = _rodar(tmp_path / "b", {"max_line_length": 90})
    assert saida1.read_bytes() == saida2.read_bytes()


def test_render_nunca_hardcoda_regra_essencial_fora_do_template(tmp_path):
    # As regras estruturais (UnusedImports, ImportOrder, EmptyCatchBlock)
    # nao sao parametrizaveis por contexto, vem do template fixo, isso e
    # esperado, sao convencao da skill, nao fato variavel do projeto.
    _, saida = _rodar(tmp_path, {"max_line_length": 80, "max_method_length": 40, "max_file_length": 300})
    texto = saida.read_text(encoding="utf-8")
    for modulo in ("UnusedImports", "RedundantImport", "AvoidStarImport", "ImportOrder", "EmptyCatchBlock", "EmptyBlock", "MagicNumber", "JavadocMethod"):
        assert f'<module name="{modulo}"' in texto
