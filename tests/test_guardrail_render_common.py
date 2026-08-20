"""Testes do motor comum de renderizacao usado pelas skills guardrails-backend-*.

Cobre o modulo diretamente, sem passar pela CLI, TDD granular por funcao.
"""

import importlib.util
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
COMMON_PATH = (
    REPO_ROOT
    / "template"
    / ".claude"
    / "skills"
    / "guardrails-backend-construtor"
    / "scripts"
    / "guardrail_render_common.py"
)


def _carregar_modulo():
    spec = importlib.util.spec_from_file_location("guardrail_render_common", COMMON_PATH)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


grc = _carregar_modulo()


def test_carregar_contexto_le_json_valido(tmp_path):
    caminho = tmp_path / "contexto.json"
    caminho.write_text('{"a": 1}', encoding="utf-8")
    assert grc.carregar_contexto(caminho) == {"a": 1}


def test_carregar_contexto_arquivo_ausente(tmp_path):
    with pytest.raises(grc.GuardrailRenderError):
        grc.carregar_contexto(tmp_path / "nao-existe.json")


def test_carregar_contexto_json_invalido(tmp_path):
    caminho = tmp_path / "contexto.json"
    caminho.write_text("{invalido", encoding="utf-8")
    with pytest.raises(grc.GuardrailRenderError):
        grc.carregar_contexto(caminho)


def test_carregar_contexto_raiz_nao_objeto(tmp_path):
    caminho = tmp_path / "contexto.json"
    caminho.write_text("[1, 2, 3]", encoding="utf-8")
    with pytest.raises(grc.GuardrailRenderError):
        grc.carregar_contexto(caminho)


def test_exigir_chaves_falta_uma():
    with pytest.raises(grc.GuardrailRenderError):
        grc.exigir_chaves({"a": 1}, ["a", "b"])


def test_exigir_chaves_valor_vazio_conta_como_faltando():
    with pytest.raises(grc.GuardrailRenderError):
        grc.exigir_chaves({"a": ""}, ["a"])


def test_exigir_chaves_completo_nao_levanta():
    grc.exigir_chaves({"a": 1, "b": 2}, ["a", "b"])


def test_renderizar_substitui_chave():
    assert grc.renderizar("valor ${x}", {"x": "42"}) == "valor 42"


def test_renderizar_converte_valor_nao_textual():
    assert grc.renderizar("valor ${x}", {"x": 42}) == "valor 42"


def test_renderizar_chave_ausente_levanta():
    with pytest.raises(grc.GuardrailRenderError):
        grc.renderizar("valor ${x}", {})


def test_escrever_saida_normaliza_quebra_de_linha_e_cria_pasta(tmp_path):
    destino = tmp_path / "sub" / "arquivo.txt"
    grc.escrever_saida(destino, "linha1\r\nlinha2")
    conteudo = destino.read_bytes()
    assert b"\r\n" not in conteudo
    assert conteudo.endswith(b"\n")


def test_executar_cli_gera_arquivo_com_defaults(tmp_path):
    template_path = tmp_path / "modelo.txt"
    template_path.write_text("linha ${x}", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    saida_path = tmp_path / "saida.txt"

    codigo = grc.executar_cli(
        template_path,
        obrigatorias=[],
        defaults={"x": "default"},
        saida_default=str(saida_path),
        argv=["--context", str(contexto_path), "--out", str(saida_path)],
    )

    assert codigo == 0
    assert saida_path.read_text(encoding="utf-8") == "linha default\n"


def test_executar_cli_contexto_sobrescreve_default(tmp_path):
    template_path = tmp_path / "modelo.txt"
    template_path.write_text("linha ${x}", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"x": "customizado"}', encoding="utf-8")
    saida_path = tmp_path / "saida.txt"

    grc.executar_cli(
        template_path,
        obrigatorias=[],
        defaults={"x": "default"},
        saida_default=str(saida_path),
        argv=["--context", str(contexto_path), "--out", str(saida_path)],
    )

    assert saida_path.read_text(encoding="utf-8") == "linha customizado\n"


def test_executar_cli_chave_obrigatoria_ausente_retorna_erro(tmp_path, capsys):
    template_path = tmp_path / "modelo.txt"
    template_path.write_text("pacote ${base_package}", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    saida_path = tmp_path / "saida.txt"

    codigo = grc.executar_cli(
        template_path,
        obrigatorias=["base_package"],
        defaults={},
        saida_default=str(saida_path),
        argv=["--context", str(contexto_path), "--out", str(saida_path)],
    )

    assert codigo == 1
    assert not saida_path.exists()
    assert "base_package" in capsys.readouterr().err


def test_executar_cli_template_ausente_retorna_erro(tmp_path):
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    saida_path = tmp_path / "saida.txt"

    codigo = grc.executar_cli(
        tmp_path / "nao-existe.tmpl",
        obrigatorias=[],
        defaults={},
        saida_default=str(saida_path),
        argv=["--context", str(contexto_path), "--out", str(saida_path)],
    )

    assert codigo == 1


def test_executar_cli_e_deterministico(tmp_path):
    template_path = tmp_path / "modelo.txt"
    template_path.write_text("linha ${x}", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"x": "fixo"}', encoding="utf-8")
    saida1 = tmp_path / "saida1.txt"
    saida2 = tmp_path / "saida2.txt"

    grc.executar_cli(template_path, [], {}, str(saida1), ["--context", str(contexto_path), "--out", str(saida1)])
    grc.executar_cli(template_path, [], {}, str(saida2), ["--context", str(contexto_path), "--out", str(saida2)])

    assert saida1.read_bytes() == saida2.read_bytes()


def test_caminho_fonte_java_calcula_estrutura_maven():
    caminho = grc.caminho_fonte_java(Path("/modulo"), "com.acme.lojavirtual", "AlvoTest")
    assert caminho == Path("/modulo/src/test/java/com/acme/lojavirtual/AlvoTest.java")


def test_caminho_fonte_java_aceita_raiz_relativa_customizada():
    caminho = grc.caminho_fonte_java(Path("/modulo"), "com.acme", "AlvoTest", raiz_relativa="src/it/java")
    assert caminho == Path("/modulo/src/it/java/com/acme/AlvoTest.java")


def test_executar_cli_classe_java_calcula_caminho_e_escreve(tmp_path):
    template_path = tmp_path / "modelo.java.tmpl"
    template_path.write_text("package ${base_package};\nclass Alvo {}", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"base_package": "com.acme.lojavirtual"}', encoding="utf-8")
    modulo_root = tmp_path / "modulo"

    codigo = grc.executar_cli_classe_java(
        template_path, [], {}, "AlvoTest",
        ["--context", str(contexto_path), "--module-root", str(modulo_root)],
    )

    assert codigo == 0
    destino = modulo_root / "src" / "test" / "java" / "com" / "acme" / "lojavirtual" / "AlvoTest.java"
    assert destino.is_file()
    assert "package com.acme.lojavirtual;" in destino.read_text(encoding="utf-8")


def test_executar_cli_classe_java_falha_sem_base_package(tmp_path, capsys):
    template_path = tmp_path / "modelo.java.tmpl"
    template_path.write_text("package ${base_package};", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")

    codigo = grc.executar_cli_classe_java(
        template_path, [], {}, "AlvoTest",
        ["--context", str(contexto_path), "--module-root", str(tmp_path / "modulo")],
    )

    assert codigo == 1
    assert "base_package" in capsys.readouterr().err


def test_executar_cli_classe_java_respeita_test_source_root_customizado(tmp_path):
    template_path = tmp_path / "modelo.java.tmpl"
    template_path.write_text("package ${base_package};", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"base_package": "com.acme", "test_source_root": "src/it/java"}', encoding="utf-8")
    modulo_root = tmp_path / "modulo"

    grc.executar_cli_classe_java(
        template_path, [], {}, "AlvoTest",
        ["--context", str(contexto_path), "--module-root", str(modulo_root)],
    )

    assert (modulo_root / "src" / "it" / "java" / "com" / "acme" / "AlvoTest.java").is_file()


def test_executar_cli_classe_java_e_deterministico(tmp_path):
    template_path = tmp_path / "modelo.java.tmpl"
    template_path.write_text("package ${base_package};", encoding="utf-8")
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"base_package": "com.acme"}', encoding="utf-8")

    grc.executar_cli_classe_java(
        template_path, [], {}, "AlvoTest",
        ["--context", str(contexto_path), "--module-root", str(tmp_path / "a")],
    )
    grc.executar_cli_classe_java(
        template_path, [], {}, "AlvoTest",
        ["--context", str(contexto_path), "--module-root", str(tmp_path / "b")],
    )

    conteudo_a = (tmp_path / "a" / "src" / "test" / "java" / "com" / "acme" / "AlvoTest.java").read_bytes()
    conteudo_b = (tmp_path / "b" / "src" / "test" / "java" / "com" / "acme" / "AlvoTest.java").read_bytes()
    assert conteudo_a == conteudo_b
