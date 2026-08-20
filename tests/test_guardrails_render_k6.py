"""Testes do renderer da skill guardrails-qa-k6, SPEC-020."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT
    / "template"
    / ".claude"
    / "skills"
    / "guardrails-qa-k6"
    / "scripts"
    / "render_k6.py"
)

NODE_DISPONIVEL = shutil.which("node") is not None


def _rodar(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    saida_path = tmp_path / "k6-script.js"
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
    assert "vus: 10" in texto
    assert "duration: '30s'" in texto
    assert "p(95)<500" in texto
    assert "http://localhost:8080/api/health" in texto


def test_render_usa_contexto_customizado_de_threshold(tmp_path):
    resultado, saida = _rodar(tmp_path, {"threshold_p95_ms": 250, "vus": 50})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert "p(95)<250" in texto
    assert "vus: 50" in texto
    # o que nao foi customizado continua no default
    assert "duration: '30s'" in texto


def test_render_usa_base_url_e_endpoint_customizados(tmp_path):
    resultado, saida = _rodar(tmp_path, {"base_url": "https://staging.acme.com", "endpoint_principal": "/v1/pedidos"})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert "https://staging.acme.com/v1/pedidos" in texto


def test_render_e_deterministico(tmp_path):
    _, saida1 = _rodar(tmp_path / "a", {"vus": 20})
    _, saida2 = _rodar(tmp_path / "b", {"vus": 20})
    assert saida1.read_bytes() == saida2.read_bytes()


@pytest.mark.skipif(not NODE_DISPONIVEL, reason="node ausente neste ambiente, sintaxe JS nao verificada contra motor real")
def test_render_produz_javascript_com_sintaxe_valida(tmp_path):
    _, saida = _rodar(tmp_path, {})
    resultado = subprocess.run(["node", "--check", str(saida)], capture_output=True, text=True)
    assert resultado.returncode == 0, resultado.stderr
