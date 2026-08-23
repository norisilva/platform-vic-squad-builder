"""SPEC-030.

render_bpmn_mermaid.py e skill de produto, mora em
template/.claude/skills/vic-biz/scripts/, testado exatamente como
brd_parser.py, contra squad real construida por squad_builder.py,
subprocess de verdade, nunca mock, nunca import direto do modulo do
template. Determinismo comprovado por comparacao de string exata
contra fixture fixa, nao so por asserts soltos de substring.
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


def _render_script(target_dir: Path) -> Path:
    return target_dir / ".claude" / "skills" / "vic-biz" / "scripts" / "render_bpmn_mermaid.py"


PROCESSO_FIXTURE = {
    "atores": [
        {"nome": "Cliente", "raia": "cliente"},
        {"nome": "Atendente", "raia": "atendente"},
    ],
    "passos": [
        {"id": "inicio1", "tipo": "inicio", "ator": "cliente", "descricao": "Cliente abre chamado", "proximo": "triagem"},
        {"id": "triagem", "tipo": "decisao", "ator": "atendente", "descricao": "Chamado urgente?", "proximo_se_sim": "escala", "proximo_se_nao": "resolve"},
        {"id": "escala", "tipo": "acao", "ator": "atendente", "descricao": "Escala pro especialista", "proximo": "fim1"},
        {"id": "resolve", "tipo": "acao", "ator": "atendente", "descricao": "Resolve o chamado", "proximo": "fim1"},
        {"id": "fim1", "tipo": "fim", "ator": "atendente", "descricao": "Chamado encerrado"},
    ],
    "regras": [],
}

MERMAID_ESPERADO = (
    'flowchart TD\n'
    '    subgraph cliente["Cliente"]\n'
    '        inicio1(["Cliente abre chamado"])\n'
    '    end\n'
    '    subgraph atendente["Atendente"]\n'
    '        triagem{"Chamado urgente?"}\n'
    '        escala["Escala pro especialista"]\n'
    '        resolve["Resolve o chamado"]\n'
    '        fim1(["Chamado encerrado"])\n'
    '    end\n'
    '    inicio1 --> triagem\n'
    '    triagem -->|Sim| escala\n'
    '    triagem -->|Nao| resolve\n'
    '    escala --> fim1\n'
    '    resolve --> fim1\n'
)


def test_render_bpmn_mermaid_bate_exato_com_fixture_e_e_deterministico():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        processo_json_path = Path(temp_dir) / "processo.json"
        processo_json_path.write_text(json.dumps(PROCESSO_FIXTURE, indent=2, ensure_ascii=False), encoding="utf-8")

        mmd_out = Path(temp_dir) / "processo.mmd"
        cmd = [sys.executable, str(_render_script(target_dir)), str(processo_json_path), "--out", str(mmd_out)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[OK]" in res.stdout

        assert mmd_out.read_text(encoding="utf-8") == MERMAID_ESPERADO

        # roda de novo, .mmd sai byte a byte identico, mesma entrada sempre mesma saida.
        res_2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res_2.returncode == 0
        assert mmd_out.read_text(encoding="utf-8") == MERMAID_ESPERADO


def test_render_bpmn_mermaid_sem_out_imprime_no_stdout():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        processo_json_path = Path(temp_dir) / "processo.json"
        processo_json_path.write_text(json.dumps(PROCESSO_FIXTURE, indent=2, ensure_ascii=False), encoding="utf-8")

        cmd = [sys.executable, str(_render_script(target_dir)), str(processo_json_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert res.stdout == MERMAID_ESPERADO


def test_render_bpmn_mermaid_escapa_caractere_que_quebra_sintaxe():
    """Achado 1 de SPEC-029 era pipe cru quebrando tabela markdown, aqui o mesmo risco existe pro rotulo Mermaid, tratado de proposito."""
    processo_com_caracteres_hostis = json.loads(json.dumps(PROCESSO_FIXTURE))
    processo_com_caracteres_hostis["passos"][2]["descricao"] = 'Escala "urgente" [criterio A|B] {nota alta}'

    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        processo_json_path = Path(temp_dir) / "processo.json"
        processo_json_path.write_text(json.dumps(processo_com_caracteres_hostis, indent=2, ensure_ascii=False), encoding="utf-8")

        cmd = [sys.executable, str(_render_script(target_dir)), str(processo_json_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        linha_escala = next(linha for linha in res.stdout.splitlines() if linha.strip().startswith("escala["))
        assert "#34;urgente#34;" in linha_escala
        assert "#91;criterio A#124;B#93;" in linha_escala
        assert "#123;nota alta#125;" in linha_escala
        # o texto hostil original nunca aparece cru dentro do rotulo, so a forma escapada.
        assert '"urgente"' not in linha_escala
        assert "[criterio A|B]" not in linha_escala
        # a linha ainda abre e fecha com a sintaxe de retangulo valida do Mermaid.
        assert linha_escala.strip().startswith('escala["')
        assert linha_escala.strip().endswith('"]')


def test_render_bpmn_mermaid_processo_json_inexistente_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        cmd = [sys.executable, str(_render_script(target_dir)), str(Path(temp_dir) / "nunca-existiu.json")]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2


def test_render_bpmn_mermaid_processo_json_com_encoding_invalido_retorna_erro_tratado():
    """Achado 3 de SPEC-029 era UnicodeDecodeError virando traceback cru, aqui tratado desde o inicio."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        processo_json_path = Path(temp_dir) / "processo.json"
        processo_json_path.write_bytes(b'{"atores": [], "byte invalido": "\xff\xfe"}')

        cmd = [sys.executable, str(_render_script(target_dir)), str(processo_json_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
        assert "[ERRO] processo.json nao esta em UTF-8 valido" in res.stderr
        assert "Traceback" not in res.stderr
