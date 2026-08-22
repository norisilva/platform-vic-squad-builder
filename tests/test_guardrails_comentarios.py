"""Testes do guardrail de comentarios objetivos.

Pura Python, sem JDK nem Maven. Cobre o renderer (contrato, deterministico)
e a logica real do script gerado, importado dinamicamente e exercitado
contra fixture violando cada uma das seis regras e fixture conforme.
"""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT / "template" / ".claude" / "skills" / "guardrails-backend-comentarios"
    / "scripts" / "render_comentarios.py"
)


def _rodar_render(tmp_path: Path, contexto: dict):
    tmp_path.mkdir(parents=True, exist_ok=True)
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text(json.dumps(contexto), encoding="utf-8")
    saida_path = tmp_path / "checar_comentarios.py"
    cmd = [sys.executable, str(RENDER_SCRIPT), "--context", str(contexto_path), "--out", str(saida_path)]
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    return resultado, saida_path


def _carregar_modulo_gerado(tmp_path: Path, contexto: dict | None = None):
    _, saida_path = _rodar_render(tmp_path, contexto or {})
    spec = importlib.util.spec_from_file_location("checar_comentarios_gerado", saida_path)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


# --- contrato do renderer ---------------------------------------------

def test_render_aplica_default_sem_contexto(tmp_path):
    resultado, saida = _rodar_render(tmp_path, {})
    assert resultado.returncode == 0, resultado.stderr
    assert "MAX_COMENTARIO_LINHA = 200" in saida.read_text(encoding="utf-8")


def test_render_usa_contexto_customizado(tmp_path):
    resultado, saida = _rodar_render(tmp_path, {"max_comment_length": 120})
    assert resultado.returncode == 0, resultado.stderr
    assert "MAX_COMENTARIO_LINHA = 120" in saida.read_text(encoding="utf-8")


def test_render_produz_python_sintaticamente_valido(tmp_path):
    _, saida = _rodar_render(tmp_path, {})
    compile(saida.read_text(encoding="utf-8"), str(saida), "exec")


def test_render_e_deterministico(tmp_path):
    _, saida1 = _rodar_render(tmp_path / "a", {})
    _, saida2 = _rodar_render(tmp_path / "b", {})
    assert saida1.read_bytes() == saida2.read_bytes()


# --- logica real do script gerado, cada regra isolada -------------------

def test_deteccao_codigo_comentado(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto("// int total = 5;\n")
    assert any(v["regra"] == "codigo-comentado" for v in violacoes)


def test_codigo_comentado_nao_dispara_em_comentario_narrativo(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto("// Cache local para evitar recalculo em chamadas repetidas.\n")
    assert not any(v["regra"] == "codigo-comentado" for v in violacoes)


def test_deteccao_nao_ascii(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    # caractere fora de ASCII de proposito, acento real, nao a grafia sem
    # acento que o resto deste arquivo usa por convencao do repositorio
    violacoes = mod.verificar_texto("// cálculo com acento de verdade\n")
    assert any(v["regra"] == "nao-ascii" for v in violacoes)


def test_deteccao_todo_sem_id(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto("// TODO arrumar isso depois\n")
    assert any(v["regra"] == "todo-sem-id" for v in violacoes)


def test_todo_com_id_nao_dispara(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto("// TODO(SQ-042): revisar limite de retry\n")
    assert not any(v["regra"] == "todo-sem-id" for v in violacoes)


def test_deteccao_bloco_vazio(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto("/*\n *\n */\n")
    assert any(v["regra"] == "bloco-vazio" for v in violacoes)


def test_deteccao_bloco_so_com_pontuacao(tmp_path):
    # SKILL.md regra 5 promete "bloco vazio ou so com pontuacao", o regex
    # so removia espaco e asterisco, bloco tipo "..." ou "!!!" passava
    # sem disparar, discovery de Fase C achou a lacuna.
    mod = _carregar_modulo_gerado(tmp_path)
    for conteudo in ("/*\n * ...\n */\n", "/*\n * ----\n */\n", "/*\n * !!!\n */\n"):
        violacoes = mod.verificar_texto(conteudo)
        assert any(v["regra"] == "bloco-vazio" for v in violacoes), conteudo


def test_deteccao_javadoc_com_enchimento(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = "/**\n * Basicamente calcula o valor.\n */\n"
    violacoes = mod.verificar_texto(texto)
    assert any(v["regra"] == "javadoc-com-enchimento" for v in violacoes)


def test_javadoc_direto_no_verbo_nao_dispara(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = "/**\n * Calcula o valor combinando o cache com a entrada.\n */\n"
    violacoes = mod.verificar_texto(texto)
    assert not any(v["regra"] == "javadoc-com-enchimento" for v in violacoes)


def test_deteccao_comentario_longo_demais(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path, {"max_comment_length": 20})
    violacoes = mod.verificar_texto("// " + ("a" * 30) + "\n")
    assert any(v["regra"] == "comentario-longo-demais" for v in violacoes)


def test_comentario_curto_nao_dispara_limite(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path, {"max_comment_length": 200})
    violacoes = mod.verificar_texto("// comentario curto\n")
    assert not any(v["regra"] == "comentario-longo-demais" for v in violacoes)


def test_barra_dupla_dentro_de_string_nao_e_comentario(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = 'String s = "nao e // comentario dentro de string";\n'
    violacoes = mod.verificar_texto(texto)
    assert violacoes == []


# --- text block Java 15+, SPEC-001 --------------------------------------

def test_text_block_com_aspas_interna_nao_mascara_violacoes_reais_apos_ele(tmp_path):
    # Regressao direta do achado real, aspas dupla solta dentro do
    # conteudo do text block, comum em SQL embutido, travava o parser em
    # modo string pelo resto do arquivo, engolindo violacoes genuinas.
    mod = _carregar_modulo_gerado(tmp_path)
    texto = (
        'String sql = """\n'
        '    SELECT id FROM tabela WHERE ativo = 1" // nao e comentario\n'
        '    """;\n'
        '// int velho = 10;\n'
        '// TODO revisar essa conta sem id nenhum\n'
    )
    violacoes = mod.verificar_texto(texto)
    regras_disparadas = {v["regra"] for v in violacoes}
    assert "codigo-comentado" in regras_disparadas
    assert "todo-sem-id" in regras_disparadas


def test_text_block_nao_interpreta_proprio_conteudo_como_comentario(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = (
        'String sql = """\n'
        '    SELECT id FROM tabela WHERE ativo = 1" // nao e comentario\n'
        '    """;\n'
    )
    violacoes = mod.verificar_texto(texto)
    assert violacoes == []


def test_text_block_simples_sem_aspas_interna_nao_dispara_nada(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = 'String sql = """\n    SELECT id FROM tabela\n    """;\n'
    violacoes = mod.verificar_texto(texto)
    assert violacoes == []


def test_dois_text_blocks_nao_vazam_estado_entre_si(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = (
        'String a = """\n    valor com "aspas" solta\n    """;\n'
        'String b = """\n    outro valor\n    """;\n'
        '// TODO sem id depois dos dois blocos\n'
    )
    violacoes = mod.verificar_texto(texto)
    assert any(v["regra"] == "todo-sem-id" for v in violacoes)


def test_text_block_com_aspas_escapada_antes_do_fechamento(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = 'String s = """\n    valor com aspas escapada \\"\n    """;\n// TODO sem id\n'
    violacoes = mod.verificar_texto(texto)
    assert any(v["regra"] == "todo-sem-id" for v in violacoes)


def test_text_block_nao_terminado_nao_trava_nem_lanca_excecao(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    texto = 'String s = """\n    nunca fecha\n// isto fica dentro do bloco tambem'
    violacoes = mod.verificar_texto(texto)
    assert violacoes == []


def test_text_block_com_tres_aspas_cruas_seguidas_no_conteudo_ainda_recupera(tmp_path):
    # Caracterizacao do limite conhecido, documentado no docstring de
    # extrair_comentarios. Esse padrao nao compila no javac sem escape,
    # entao nao e garantia formal, so confirma que o caso comum de
    # recuperacao continua funcionando e nao regride em silencio.
    mod = _carregar_modulo_gerado(tmp_path)
    texto = 'String s = """\n    valor""""\n    """;\n// TODO sem id\n'
    violacoes = mod.verificar_texto(texto)
    assert any(v["regra"] == "todo-sem-id" for v in violacoes)


# --- fixtures completos, violando tudo e conforme -----------------------

FIXTURE_VIOLANDO = """\
public class Alvo {
    // int x = 5;
    // TODO arrumar isso depois
    /**
     * Basicamente calcula o valor.
     */
    public int calcular() {
        return 1;
    }
    /*
     *
     */
    public String outro() {
        String s = "nao e // comentario dentro de string";
        return s;
    }
}
"""

FIXTURE_CONFORME = """\
public class Alvo {
    // Cache local para evitar recalculo em chamadas repetidas.
    private int cache;

    /**
     * Calcula o valor combinando o cache com a entrada.
     *
     * @param entrada valor base do calculo
     * @return o resultado combinado
     */
    public int calcular(int entrada) {
        // TODO(SQ-042): revisar overflow quando entrada for muito grande
        return cache + entrada;
    }
}
"""


def test_fixture_violando_dispara_cada_regra_pelo_menos_uma_vez(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    violacoes = mod.verificar_texto(FIXTURE_VIOLANDO)
    regras_disparadas = {v["regra"] for v in violacoes}
    assert regras_disparadas >= {"codigo-comentado", "todo-sem-id", "javadoc-com-enchimento", "bloco-vazio"}


def test_fixture_conforme_nao_dispara_nada(tmp_path):
    mod = _carregar_modulo_gerado(tmp_path)
    assert mod.verificar_texto(FIXTURE_CONFORME) == []


def test_cli_escaneia_diretorio_e_retorna_codigo_de_saida(tmp_path):
    _, script_path = _rodar_render(tmp_path, {})
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    (src_dir / "Violando.java").write_text(FIXTURE_VIOLANDO, encoding="utf-8")

    resultado = subprocess.run(
        [sys.executable, str(script_path), "--src", str(src_dir)],
        capture_output=True, text=True,
    )
    assert resultado.returncode == 1
    assert "[FALHA]" in resultado.stdout

    (src_dir / "Violando.java").write_text(FIXTURE_CONFORME, encoding="utf-8")
    resultado_limpo = subprocess.run(
        [sys.executable, str(script_path), "--src", str(src_dir)],
        capture_output=True, text=True,
    )
    assert resultado_limpo.returncode == 0
    assert "[OK]" in resultado_limpo.stdout
