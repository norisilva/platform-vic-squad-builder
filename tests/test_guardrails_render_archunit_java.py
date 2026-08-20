"""Testes estruturais do renderer da skill guardrails-backend-archunit-java.

A prova contra ArchUnit real, JUnit5 e Maven fica em
test_guardrails_archunit_java_integration.py. Aqui so o contrato do
renderer, em especial que base_package e mesmo obrigatorio e nunca
adivinhado, e que o destino e sempre dentro do modulo, nunca em .squad/.
"""

import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-archunit-java"
    / "scripts" / "render_archunit_java.py"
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
    saida_path = modulo / "src" / "test" / "java" / Path(*contexto.get("base_package", "x").split(".")) / "Java25ConventionsTest.java"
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


def test_render_escreve_dentro_de_src_test_java_do_modulo(tmp_path):
    resultado, saida = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    assert resultado.returncode == 0, resultado.stderr
    partes = saida.relative_to(tmp_path).parts
    assert "modulo" in partes
    assert "src" in partes and "test" in partes and "java" in partes
    assert ".squad" not in partes


def test_render_exclui_a_propria_classe_de_teste_do_escopo(tmp_path):
    # Regressao direta do achado real, o AnalyzeClasses precisa excluir
    # testes, senao a propria classe de teste se autoacusa.
    _, saida = _rodar(tmp_path, {"base_package": "com.acme.lojavirtual"})
    texto = saida.read_text(encoding="utf-8")
    assert "ImportOption.DoNotIncludeTests.class" in texto


def test_render_e_deterministico(tmp_path):
    _, saida1 = _rodar(tmp_path / "a", {"base_package": "com.acme.lojavirtual"}, module_root=tmp_path / "a" / "modulo")
    _, saida2 = _rodar(tmp_path / "b", {"base_package": "com.acme.lojavirtual"}, module_root=tmp_path / "b" / "modulo")
    assert saida1.read_bytes() == saida2.read_bytes()


def test_render_roda_uma_vez_por_modulo_em_squad_com_varios_microservicos(tmp_path):
    contexto = {"base_package": "com.acme.pedidos"}
    _, saida_pedidos = _rodar(tmp_path, contexto, module_root=tmp_path / "servico-pedidos")
    _, saida_pagamentos = _rodar(
        tmp_path, {"base_package": "com.acme.pagamentos"}, module_root=tmp_path / "servico-pagamentos"
    )
    assert saida_pedidos.is_file()
    assert saida_pagamentos.is_file()
    assert saida_pedidos != saida_pagamentos
