"""SPEC-029.

brd_parser.py e skill de produto, mora em
template/.claude/skills/vic-biz/scripts/, testado exatamente como as
skills guardrails-backend-* ja sao, contra squad real construida por
squad_builder.py, subprocess de verdade, nunca mock, nunca import
direto do modulo do template.
"""

import sys
import json
import subprocess
import tempfile
from pathlib import Path


def get_config_data():
    return {
        "{{PATH_LEDGER}}": ".squad/management/LEDGER.jsonl",
        "{{PATH_DOMINIOS}}": ".squad/management/DOMINIOS.yaml",
        "{{PATH_ADVISORS}}": ".squad/integration/ADVISORS.yaml",
        "{{PATH_QUALITY_GATES}}": ".squad/management/general-rules/QUALITY_GATES.md",
        "{{PATH_PROCESS}}": ".squad/management/general-rules/PROCESS.md",
        "{{PATH_PROTOCOLO_WORKTREES}}": ".squad/management/PROTOCOLO_WORKTREES.md",
        "{{PATH_FEATURE_SPEC_TEMPLATE}}": ".squad/planning/templates/FEATURE_SPEC_TEMPLATE.md",
        "{{DIR_DOCS_FEATURES}}": "docs/features/",
        "{{DIR_DOCS_ARCH}}": "docs/architecture/",
        "{{DIR_DOCS_GUIDES}}": "docs/guides/",
        "{{DIR_SKILLS}}": ".claude/skills/",
        "{{DIR_AGENTS}}": ".claude/agents/",
        "{{DIR_SRC}}": "src/",
        "{{DIR_TESTS}}": "tests/",
        "{{DIR_QA}}": ".squad/qa/",
        "{{DIR_CODE_REVIEW}}": ".squad/code_review/",
        "{{DIR_TOOLS}}": ".squad/management/tools/",
        "{{NOME_DO_PROJETO}}": "Nome Real do Projeto",
        "{{GITHUB_REPO_SLUG}}": "owner/repo-teste",
        "{{TIPO_PROJETO}}": "java_backend",
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _build_squad(temp_dir: Path) -> Path:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

    builder_script = _repo_root() / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_path), "--target", str(target_dir)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def _brd_parser_script(target_dir: Path) -> Path:
    return target_dir / ".claude" / "skills" / "vic-biz" / "scripts" / "brd_parser.py"


FORM_VALIDO = """BRD_FORM_INICIO
titulo: Reduzir Atrito no Checkout
problema: Usuarios abandonam o carrinho na etapa de pagamento porque o formulario pede dado demais antes de mostrar o preco final.
objetivos_negocio: Reduzir abandono de carrinho em 20 por cento em 90 dias; Aumentar conversao de checkout em 10 por cento
escopo_incluido: Redesenho do formulario de pagamento; Exibicao antecipada do preco final
escopo_excluido: Mudanca de gateway de pagamento
restricoes: Prazo de 90 dias por decisao da diretoria
STAKEHOLDER_INICIO
nome: Maria Souza
papel: Head de Produto
poder_decisao: alto
STAKEHOLDER_FIM
STAKEHOLDER_INICIO
nome: Joao Lima
papel: Gerente de Pagamentos
poder_decisao: medio
STAKEHOLDER_FIM
METRICA_INICIO
nome: Taxa de abandono de carrinho
meta: Reduzir de 68 por cento para 54 por cento em 90 dias
METRICA_FIM
BRD_FORM_FIM
"""


def test_brd_parser_formulario_valido_gera_json_e_md_deterministicos():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        form_path = Path(temp_dir) / "form.tmp"
        form_path.write_text(FORM_VALIDO, encoding="utf-8")

        out_dir = target_dir / ".squad" / "planning" / "discovery"
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout

        # slug deterministico do titulo, sem acento, minusculo, hifen
        slug_dir = out_dir / "reduzir-atrito-no-checkout"
        brd_json = json.loads((slug_dir / "brd.json").read_text(encoding="utf-8"))
        assert brd_json["titulo"] == "Reduzir Atrito no Checkout"
        assert len(brd_json["objetivos_negocio"]) == 2
        assert len(brd_json["stakeholders"]) == 2
        assert brd_json["stakeholders"][0] == {"nome": "Maria Souza", "papel": "Head de Produto", "poder_decisao": "alto"}
        assert brd_json["escopo_excluido"] == ["Mudanca de gateway de pagamento"]
        assert len(brd_json["metricas_sucesso"]) == 1

        brd_md = (slug_dir / "brd.md").read_text(encoding="utf-8")
        assert "# BRD, Reduzir Atrito no Checkout" in brd_md
        assert "Maria Souza" in brd_md
        assert "Taxa de abandono de carrinho" in brd_md

        # roda de novo com o mesmo formulario, saida byte a byte identica,
        # prova de que o parser e deterministico, nao so "funciona uma vez".
        # form_path some apos o [OK] da primeira rodada, disciplina de
        # limpeza de arquivo temporario, entao reescreve antes de repetir.
        form_path.write_text(FORM_VALIDO, encoding="utf-8")
        res_2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res_2.returncode == 0
        assert (slug_dir / "brd.json").read_text(encoding="utf-8") == json.dumps(brd_json, indent=2, ensure_ascii=False) + "\n"


def test_brd_parser_formulario_incompleto_no_gera_nada_e_lista_pendencias():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        form_invalido = """BRD_FORM_INICIO
titulo: Iniciativa Incompleta
problema:
objetivos_negocio:
escopo_incluido: Item unico
escopo_excluido:
restricoes:
STAKEHOLDER_INICIO
nome:
papel: Analista
poder_decisao: extremo
STAKEHOLDER_FIM
BRD_FORM_FIM
"""
        form_path = Path(temp_dir) / "form.tmp"
        form_path.write_text(form_invalido, encoding="utf-8")

        out_dir = target_dir / ".squad" / "planning" / "discovery"
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1

        assert "PENDENTE: problema (vazio)" in res.stdout
        assert "PENDENTE: objetivos_negocio" in res.stdout
        assert "PENDENTE: stakeholder 1 nome (vazio)" in res.stdout
        assert "PENDENTE: stakeholder 1 poder_decisao" in res.stdout
        assert "PENDENTE: metricas_sucesso" in res.stdout

        # nenhuma subpasta criada, formulario invalido nunca escreve em disco
        assert not (out_dir / "iniciativa-incompleta").exists()


def test_brd_parser_formulario_sem_bloco_inicio_fim_retorna_pendencia_estrutural():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        form_path = Path(temp_dir) / "form.tmp"
        form_path.write_text("nada de bloco aqui\n", encoding="utf-8")

        out_dir = target_dir / ".squad" / "planning" / "discovery"
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "PENDENTE: formulario" in res.stdout


def test_brd_parser_arquivo_inexistente_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(Path(temp_dir) / "nunca-existiu.tmp"), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2


def test_squad_validator_aceita_a_squad_com_vic_biz_instalado():
    # vic-biz precisa passar no roster check de DOMINIOS.yaml, mesma
    # checagem que travou qualquer persona nova sem skill correspondente
    # ou dominio apontando pra caminho inexistente.
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        validator_script = target_dir / ".squad" / "management" / "tools" / "squad_validator.py"
        res = subprocess.run([sys.executable, str(validator_script)], capture_output=True, text=True, cwd=str(target_dir))
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout


def test_brd_parser_escapa_pipe_em_tabelas_markdown():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        form_path = Path(temp_dir) / "form.tmp"
        form_path.write_text(FORM_VALIDO.replace("Maria Souza", "Maria | Souza").replace("Taxa de abandono de carrinho", "Taxa | Abandono"), encoding="utf-8")

        out_dir = target_dir / ".squad" / "planning" / "discovery"
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0
        
        brd_md = (out_dir / "reduzir-atrito-no-checkout" / "brd.md").read_text(encoding="utf-8")
        assert "Maria &#124; Souza" in brd_md
        assert "Taxa &#124; Abandono" in brd_md
        assert "Maria | Souza" not in brd_md


def test_brd_parser_falha_em_colisao_de_slug_com_titulo_diferente():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"
        form_path = Path(temp_dir) / "form.tmp"

        # primeira vez passa, cria "reduzir-atrito-no-checkout"
        form_path.write_text(FORM_VALIDO, encoding="utf-8")
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res1 = subprocess.run(cmd, capture_output=True, text=True)
        assert res1.returncode == 0

        # segunda vez com mesmo slug mas titulo diferente deve falhar
        form_colisao = FORM_VALIDO.replace("titulo: Reduzir Atrito no Checkout", "titulo: REDUZIR ATRITO NO CHECKOUT")
        form_path.write_text(form_colisao, encoding="utf-8")
        res2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res2.returncode == 3
        assert "colisao de slug: a pasta 'reduzir-atrito-no-checkout' ja abriga iniciativa com titulo diferente" in res2.stderr


def test_brd_parser_falha_com_erro_limpo_se_arquivo_nao_for_utf8():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"
        form_path = Path(temp_dir) / "form.tmp"

        # escreve texto com encoding ANSI/cp1252 que tem acentos
        form_path.write_bytes("BRD_FORM_INICIO\ntítulo: Ação\n".encode("cp1252"))

        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
        assert "formulario de entrada deve estar salvo em UTF-8" in res.stderr


def test_brd_parser_apaga_formulario_tmp_apos_ok():
    """SKILL.md promete a mesma disciplina de limpeza que intake_parser.py
    aplica ao intake_form.tmp, mas ate esta correcao nenhum unlink existia
    no script, so no texto. Cobre so o nome convencional *.tmp, mesmo
    padrao que todo o resto desta suite ja usa para o formulario."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"
        form_path = Path(temp_dir) / "form.tmp"
        form_path.write_text(FORM_VALIDO, encoding="utf-8")

        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert not form_path.exists()


def test_brd_parser_nao_apaga_formulario_sem_falhar_e_nao_apaga_nome_fora_do_padrao_tmp():
    """Formulario pendente sobrevive para o humano corrigir, e um arquivo
    sem sufixo .tmp nunca e apagado automaticamente, mesma cautela que
    intake_parser.py aplica checando o nome exato antes de apagar."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"

        form_path_pendente = Path(temp_dir) / "form.tmp"
        form_path_pendente.write_text("BRD_FORM_INICIO\ntitulo: X\nBRD_FORM_FIM\n", encoding="utf-8")
        cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path_pendente), "--out-dir", str(out_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert form_path_pendente.exists()

        form_path_nome_real = Path(temp_dir) / "form_definitivo.md"
        form_path_nome_real.write_text(FORM_VALIDO, encoding="utf-8")
        cmd2 = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path_nome_real), "--out-dir", str(out_dir)]
        res2 = subprocess.run(cmd2, capture_output=True, text=True)
        assert res2.returncode == 0, f"{res2.stdout}\n{res2.stderr}"
        assert form_path_nome_real.exists()

