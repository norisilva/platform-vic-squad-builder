"""SPEC-030.

processo_parser.py e skill de produto, mora em
template/.claude/skills/vic-biz/scripts/, testado exatamente como
brd_parser.py, contra squad real construida por squad_builder.py,
subprocess de verdade, nunca mock, nunca import direto do modulo do
template.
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


def _processo_parser_script(target_dir: Path) -> Path:
    return target_dir / ".claude" / "skills" / "vic-biz" / "scripts" / "processo_parser.py"


FORM_BRD_VALIDO = """BRD_FORM_INICIO
titulo: Aprovacao de Credito
problema: Analista aprova credito manualmente sem criterio documentado, decisao inconsistente entre analistas.
objetivos_negocio: Padronizar criterio de aprovacao em 30 dias
escopo_incluido: Fluxo de aprovacao de credito ate 50 mil
escopo_excluido: Renegociacao de divida existente
restricoes: Nenhuma
STAKEHOLDER_INICIO
nome: Ana Ribeiro
papel: Gerente de Credito
poder_decisao: alto
STAKEHOLDER_FIM
METRICA_INICIO
nome: Tempo medio de aprovacao
meta: Reduzir de 5 dias para 1 dia
METRICA_FIM
BRD_FORM_FIM
"""

SLUG_BRD = "aprovacao-de-credito"

FORM_PROCESSO_VALIDO = """PROCESSO_FORM_INICIO
tipo_fluxo: as-is
ATOR_INICIO
nome: Cliente
raia: cliente
ATOR_FIM
ATOR_INICIO
nome: Analista de Credito
raia: analista
ATOR_FIM
PASSO_INICIO
id: solicita
tipo: inicio
ator: cliente
descricao: Cliente solicita credito
proximo: analisa
PASSO_FIM
PASSO_INICIO
id: analisa
tipo: decisao
ator: analista
descricao: Score acima de 700?
proximo_se_sim: aprova
proximo_se_nao: recusa
PASSO_FIM
PASSO_INICIO
id: aprova
tipo: acao
ator: analista
descricao: Aprova credito
proximo: fim_aprovado
PASSO_FIM
PASSO_INICIO
id: recusa
tipo: acao
ator: analista
descricao: Recusa credito
proximo: fim_recusado
PASSO_FIM
PASSO_INICIO
id: fim_aprovado
tipo: fim
ator: analista
descricao: Credito aprovado
PASSO_FIM
PASSO_INICIO
id: fim_recusado
tipo: fim
ator: analista
descricao: Credito recusado
PASSO_FIM
REGRA_INICIO
condicao: Score maior que 700
acao: Aprovar automaticamente
REGRA_FIM
PROCESSO_FORM_FIM
"""


def _gerar_brd(target_dir: Path, temp_dir: Path) -> Path:
    """Roda o Estagio 1 de verdade, entrega o out_dir com o brd.json ja gravado."""
    form_path = Path(temp_dir) / "brd_form.tmp"
    form_path.write_text(FORM_BRD_VALIDO, encoding="utf-8")
    out_dir = target_dir / ".squad" / "planning" / "discovery"
    cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return out_dir


def test_processo_parser_recusa_sem_brd_json_do_slug():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"

        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(FORM_PROCESSO_VALIDO, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", "slug-sem-brd", "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
        assert "brd.json nao encontrado" in res.stderr
        assert "slug-sem-brd" in res.stderr
        assert not (out_dir / "slug-sem-brd").exists()


def test_processo_parser_formulario_valido_gera_json_md_mmd_deterministicos():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(FORM_PROCESSO_VALIDO, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout

        slug_dir = out_dir / SLUG_BRD
        processo_json = json.loads((slug_dir / "processo.json").read_text(encoding="utf-8"))
        assert processo_json["tipo_fluxo"] == "as-is"
        assert len(processo_json["atores"]) == 2
        assert len(processo_json["passos"]) == 6
        assert len(processo_json["regras"]) == 1

        processo_md = (slug_dir / "processo.md").read_text(encoding="utf-8")
        assert "**Tipo de fluxo:** as-is" in processo_md
        assert "Cliente" in processo_md
        assert "Score maior que 700" in processo_md
        # BUG-010, processo.md embute o fluxograma dentro de bloco cercado
        # pra abrir direto no preview padrao do VSCode, sem depender de
        # extensao dedicada a .mmd solto.
        assert "```mermaid" in processo_md
        assert "flowchart TD" in processo_md
        assert 'subgraph cliente["Cliente"]' in processo_md

        processo_mmd = (slug_dir / "processo.mmd").read_text(encoding="utf-8")
        assert "flowchart TD" in processo_mmd
        assert 'subgraph cliente["Cliente"]' in processo_mmd
        assert "analisa{" in processo_mmd
        assert "analisa -->|Sim| aprova" in processo_mmd
        assert "analisa -->|Nao| recusa" in processo_mmd

        # roda de novo com o mesmo formulario, os tres arquivos saem byte a byte identicos.
        # form_path some apos o [OK] da primeira rodada, disciplina de
        # limpeza de arquivo temporario, entao reescreve antes de repetir.
        json_antes = (slug_dir / "processo.json").read_text(encoding="utf-8")
        md_antes = (slug_dir / "processo.md").read_text(encoding="utf-8")
        mmd_antes = (slug_dir / "processo.mmd").read_text(encoding="utf-8")
        form_path.write_text(FORM_PROCESSO_VALIDO, encoding="utf-8")
        res_2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res_2.returncode == 0
        assert (slug_dir / "processo.json").read_text(encoding="utf-8") == json_antes
        assert (slug_dir / "processo.md").read_text(encoding="utf-8") == md_antes
        assert (slug_dir / "processo.mmd").read_text(encoding="utf-8") == mmd_antes


def test_processo_parser_passo_orfao_vira_pendente_sem_escrever_nada():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_orfao = FORM_PROCESSO_VALIDO.replace("proximo: analisa", "proximo: passo-que-nao-existe")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_orfao, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "passo orfao" in res.stdout
        assert not (out_dir / SLUG_BRD / "processo.json").exists()


def test_processo_parser_ator_com_raia_inexistente_vira_pendente():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_raia_errada = FORM_PROCESSO_VALIDO.replace("ator: cliente\ndescricao: Cliente solicita credito", "ator: raia-fantasma\ndescricao: Cliente solicita credito")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_raia_errada, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "nao casa com nenhuma raia declarada" in res.stdout


def test_processo_parser_id_de_passo_duplicado_vira_pendente():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_id_duplicado = FORM_PROCESSO_VALIDO.replace("id: recusa", "id: aprova")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_id_duplicado, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "id de passo duplicado" in res.stdout


def test_processo_parser_decisao_sem_proximo_se_nao_vira_pendente():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_sem_nao = FORM_PROCESSO_VALIDO.replace("proximo_se_nao: recusa\nPASSO_FIM", "proximo_se_nao: \nPASSO_FIM")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_sem_nao, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "PENDENTE: passo 2 proximo_se_nao (vazio, obrigatorio pra tipo decisao)" in res.stdout


def test_processo_parser_tipo_fluxo_invalido_vira_pendente():
    """Hardening pos SPEC-030, tipo_fluxo mata a ambiguidade as-is/to-be na origem, valor fora do enum nunca gera processo.json."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_tipo_fluxo_invalido = FORM_PROCESSO_VALIDO.replace("tipo_fluxo: as-is", "tipo_fluxo: rascunho")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_tipo_fluxo_invalido, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 1
        assert "PENDENTE: tipo_fluxo ('rascunho', use um de ['as-is', 'to-be'])" in res.stdout
        assert not (out_dir / SLUG_BRD / "processo.json").exists()


def test_processo_parser_tipo_fluxo_to_be_e_aceito():
    """to-be e valor valido tanto quanto as-is, schema aceita os dois, so o vazio ou fora do enum vira pendente."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_to_be = FORM_PROCESSO_VALIDO.replace("tipo_fluxo: as-is", "tipo_fluxo: to-be")
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_to_be, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        processo_json = json.loads((out_dir / SLUG_BRD / "processo.json").read_text(encoding="utf-8"))
        assert processo_json["tipo_fluxo"] == "to-be"


def test_processo_parser_ciclo_no_grafo_e_aceito_nao_e_pendente():
    """BPMN real permite loop de retrabalho, ciclo nunca e erro de validacao aqui."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_com_ciclo = FORM_PROCESSO_VALIDO.replace("proximo_se_nao: recusa", "proximo_se_nao: aprova").replace(
            "id: aprova\ntipo: acao\nator: analista\ndescricao: Aprova credito\nproximo: fim_aprovado",
            "id: aprova\ntipo: acao\nator: analista\ndescricao: Aprova credito\nproximo: analisa",
        )
        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(form_com_ciclo, encoding="utf-8")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout


def test_processo_parser_slugs_diferentes_nunca_se_misturam():
    """Achado 2 de SPEC-029 nao se repete aqui, slug e sempre o do brd, nunca gerado a partir de titulo."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = target_dir / ".squad" / "planning" / "discovery"

        form_brd_a = FORM_BRD_VALIDO
        form_brd_b = FORM_BRD_VALIDO.replace("titulo: Aprovacao de Credito", "titulo: Renovacao de Cadastro")

        for form_texto in (form_brd_a, form_brd_b):
            form_path = Path(temp_dir) / "brd_form.tmp"
            form_path.write_text(form_texto, encoding="utf-8")
            cmd = [sys.executable, str(_brd_parser_script(target_dir)), str(form_path), "--out-dir", str(out_dir)]
            res = subprocess.run(cmd, capture_output=True, text=True)
            assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        for slug in (SLUG_BRD, "renovacao-de-cadastro"):
            form_path = Path(temp_dir) / "processo_form.tmp"
            form_path.write_text(FORM_PROCESSO_VALIDO, encoding="utf-8")
            cmd = [
                sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
                "--slug", slug, "--out-dir", str(out_dir),
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert (out_dir / SLUG_BRD / "processo.json").exists()
        assert (out_dir / "renovacao-de-cadastro" / "processo.json").exists()
        # cada slug guarda so o proprio par de brd/processo, nunca vazam entre si.
        assert (out_dir / SLUG_BRD / "brd.json").exists()
        assert (out_dir / "renovacao-de-cadastro" / "brd.json").exists()


def test_processo_parser_formulario_com_encoding_invalido_retorna_erro_tratado():
    """Achado 3 de SPEC-029 era UnicodeDecodeError virando traceback cru, aqui tratado desde o inicio."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_bytes(b"PROCESSO_FORM_INICIO\ndescricao: byte invalido \xff\xfe aqui\nPROCESSO_FORM_FIM\n")

        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
        assert "[ERRO] formulario nao esta em UTF-8 valido" in res.stderr
        assert "Traceback" not in res.stderr


def test_squad_validator_continua_aceitando_a_squad_com_estagio_2_instalado():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        _gerar_brd(target_dir, Path(temp_dir))
        validator_script = target_dir / ".squad" / "management" / "tools" / "squad_validator.py"
        res = subprocess.run([sys.executable, str(validator_script)], capture_output=True, text=True, cwd=str(target_dir))
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout


def test_processo_parser_apaga_formulario_tmp_apos_ok():
    """Mesma disciplina que brd_parser.py ganhou, SKILL.md ja prometia
    isso desde o Estagio 2 ('mesma disciplina do Estagio 1') sem nenhum
    unlink real por tras."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        out_dir = _gerar_brd(target_dir, Path(temp_dir))

        form_path = Path(temp_dir) / "processo_form.tmp"
        form_path.write_text(FORM_PROCESSO_VALIDO, encoding="utf-8")
        cmd = [
            sys.executable, str(_processo_parser_script(target_dir)), str(form_path),
            "--slug", SLUG_BRD, "--out-dir", str(out_dir),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert not form_path.exists()
