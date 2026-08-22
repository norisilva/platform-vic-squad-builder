"""Testes estruturais do renderer da skill guardrails-backend-pmd.

PMD e checkstyle ficam no nivel basico por decisao, o squad-agentic-builder
nao recomenda card para eles por padrao, so sob pedido explicito do
usuario. Prova real contra o plugin Maven ja foi feita manualmente durante
o desenvolvimento e corrigiu um nome de regra invalido, NcssCount no lugar
de ExcessiveMethodLength e ExcessiveClassLength, que nao existem no PMD 7.
"""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-pmd"
    / "scripts" / "render_pmd.py"
)


def _rodar(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    saida_path = tmp_path / "pmd-ruleset.xml"
    cmd = [sys.executable, str(RENDER_SCRIPT), "--context", str(contexto_path), "--out", str(saida_path)]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    return resultado, saida_path


def test_render_aplica_defaults_sem_contexto(tmp_path):
    resultado, saida = _rodar(tmp_path, {})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert 'value="10"' in texto  # cyclomatic default
    assert 'value="200"' in texto  # npath default
    assert 'value="5"' in texto  # parametros default


def test_render_produz_xml_bem_formado(tmp_path):
    _, saida = _rodar(tmp_path, {})
    arvore = ET.parse(saida)
    assert arvore.getroot().tag.endswith("ruleset")


def test_render_nao_referencia_regras_removidas_do_pmd7(tmp_path):
    # ExcessiveMethodLength e ExcessiveClassLength nao existem mais no PMD
    # 7, foram substituidas por NcssCount. Regressao direta do bug achado
    # na integracao manual contra o plugin Maven real.
    _, saida = _rodar(tmp_path, {})
    texto = saida.read_text(encoding="utf-8")
    assert "ExcessiveMethodLength" not in texto
    assert "ExcessiveClassLength" not in texto
    assert "NcssCount" in texto


def test_render_usa_contexto_customizado(tmp_path):
    resultado, saida = _rodar(tmp_path, {"max_cyclomatic_complexity": 15})
    assert resultado.returncode == 0, resultado.stderr
    assert 'value="15"' in saida.read_text(encoding="utf-8")


def test_render_inclui_regras_de_excecao_que_o_skill_md_promete(tmp_path):
    # SKILL.md, regra 6, promete EmptyCatchBlock, AvoidCatchingGenericException
    # e AvoidThrowingRawExceptionTypes. So a primeira estava no template,
    # discovery de Fase C achou a lacuna.
    _, saida = _rodar(tmp_path, {})
    texto = saida.read_text(encoding="utf-8")
    assert "AvoidCatchingGenericException" in texto
    assert "AvoidThrowingRawExceptionTypes" in texto
