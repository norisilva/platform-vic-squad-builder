"""Testes estruturais do renderer da skill guardrails-backend-archunit-geral.

A prova contra ArchUnit real, JUnit5 e Maven fica em
test_guardrails_archunit_geral_integration.py.
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-archunit-geral"
    / "scripts" / "render_archunit_geral.py"
)


def _rodar(tmp_path: Path, contexto: dict, module_root: Path | None = None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    modulo = module_root or (tmp_path / "modulo")
    cmd = [
        sys.executable, str(RENDER_SCRIPT),
        "--context", str(contexto_path),
        "--module-root", str(modulo),
    ]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    saida_path = modulo / "src" / "test" / "java" / Path(*contexto.get("base_package", "x").split(".")) / "ArquiteturaGeralTest.java"
    return resultado, saida_path


def test_render_falha_sem_base_package(tmp_path):
    resultado, saida = _rodar(tmp_path, {})
    assert resultado.returncode == 1
    assert not saida.exists()
    assert "base_package" in resultado.stderr


def test_render_usa_base_package_do_contexto(tmp_path):
    resultado, saida = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    assert resultado.returncode == 0, resultado.stderr
    texto = saida.read_text(encoding="utf-8")
    assert "package com.acme.lojavirtual;" in texto
    assert '@AnalyzeClasses(packages = "com.acme.lojavirtual"' in texto
    assert "com.acme.lojavirtual.(*).." in texto


def test_render_escreve_dentro_de_src_test_java_do_modulo(tmp_path):
    resultado, saida = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    assert resultado.returncode == 0, resultado.stderr
    partes = saida.relative_to(tmp_path).parts
    assert "src" in partes and "test" in partes and "java" in partes
    assert ".squad" not in partes


def test_render_e_deterministico(tmp_path):
    _, saida1 = _rodar(tmp_path / "a", {"base_package": "com.acme.lojavirtual"}, module_root=tmp_path / "a" / "modulo")
    _, saida2 = _rodar(tmp_path / "b", {"base_package": "com.acme.lojavirtual"}, module_root=tmp_path / "b" / "modulo")
    assert saida1.read_bytes() == saida2.read_bytes()
