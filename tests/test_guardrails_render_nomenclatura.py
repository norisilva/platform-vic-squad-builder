"""Testes estruturais do renderer da skill guardrails-backend-nomenclatura.

A prova contra ArchUnit real fica em test_guardrails_nomenclatura_integration.py.
"""

import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-nomenclatura"
    / "scripts" / "render_nomenclatura.py"
)


def _rodar(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    modulo = tmp_path / "modulo"
    out_dir = tmp_path / "saida-squad"
    cmd = [
        sys.executable, str(RENDER_SCRIPT),
        "--context", str(contexto_path),
        "--module-root", str(modulo),
        "--out-dir", str(out_dir),
    ]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    caminho_java = modulo / "src" / "test" / "java" / Path(*contexto.get("base_package", "x").split(".")) / "NomenclaturaTest.java"
    caminho_checkstyle = out_dir / "checkstyle-naming.xml"
    return resultado, caminho_java, caminho_checkstyle


def test_render_falha_sem_base_package(tmp_path):
    resultado, caminho_java, _ = _rodar(tmp_path, {})
    assert resultado.returncode == 1
    assert not caminho_java.exists()
    assert "base_package" in resultado.stderr


def test_render_gera_os_dois_arquivos_em_destinos_diferentes(tmp_path):
    resultado, caminho_java, caminho_checkstyle = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    assert resultado.returncode == 0, resultado.stderr
    java = caminho_java.read_text(encoding="utf-8")
    xml = caminho_checkstyle.read_text(encoding="utf-8")
    assert "package com.acme.lojavirtual;" in java
    assert "TypeName" in xml


def test_render_classe_java_fica_no_modulo_no_squad_nao(tmp_path):
    resultado, caminho_java, caminho_checkstyle = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    assert resultado.returncode == 0, resultado.stderr
    partes_java = caminho_java.relative_to(tmp_path).parts
    assert "modulo" in partes_java and "src" in partes_java and "test" in partes_java
    partes_checkstyle = caminho_checkstyle.relative_to(tmp_path).parts
    assert "saida-squad" in partes_checkstyle
    assert "modulo" not in partes_checkstyle


def test_render_checkstyle_naming_e_xml_bem_formado(tmp_path):
    _, _, caminho_checkstyle = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    ET.parse(caminho_checkstyle)


def test_render_e_deterministico(tmp_path):
    _, java1, _ = _rodar(tmp_path / "a", {"base_package": "com.acme.lojavirtual"})
    _, java2, _ = _rodar(tmp_path / "b", {"base_package": "com.acme.lojavirtual"})
    assert java1.read_bytes() == java2.read_bytes()


def test_render_checkstyle_cobre_campo_e_parametro_alem_de_variavel_local(tmp_path):
    # SKILL.md regra 1 promete casing de "variavel" de forma generica, sem
    # qualificar "local". So LocalVariableName estava no template, campo
    # de instancia e parametro de metodo nunca eram fiscalizados,
    # discovery de Fase C achou a lacuna.
    _, _, caminho_checkstyle = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    xml = caminho_checkstyle.read_text(encoding="utf-8")
    assert "MemberName" in xml
    assert "ParameterName" in xml
