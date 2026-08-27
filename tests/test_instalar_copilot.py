"""SPEC-057, teste de unidade do frontmatter gerado por instalar.py pro cliente Copilot.

Roda instalar.instalar(...) de verdade contra um diretorio temporario,
sem mock, e confere por leitura dos arquivos gerados os pontos 1 a 6 do
Plano de testes da SPEC-057. O ponto 7, regressao do ramo Claude, e
coberto pelos tres testes ja existentes de tests/test_instalar.py sob
SPEC-027, que devem continuar passando sem alteracao.
"""

import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalar  # noqa: E402

AGENTES_SEM_DELEGACAO_REAL = [
    "squad-entrevistador.agent.md",
    "squad-cards.agent.md",
    "squad-qa-setup.agent.md",
    "squad-reviewer-setup.agent.md",
]

TODOS_OS_AGENTES = AGENTES_SEM_DELEGACAO_REAL + [
    "squad-triagem.agent.md",
    "squad-montador.agent.md",
]


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _instalar_para_copilot(temp_dir: Path):
    base = Path(temp_dir)
    clientes = [("copilot", base / ".github")]
    instalar.instalar(clientes, is_global=False)
    return base / ".github" / "agents"


def _linha_tools(conteudo, nome):
    m = re.search(r"^tools:\s*(.+)$", conteudo, re.MULTILINE)
    assert m is not None, f"{nome} sem linha tools"
    return m.group(1).strip()


def _itens_tools(conteudo, nome):
    linha = _linha_tools(conteudo, nome)
    assert linha.startswith("[") and linha.endswith("]"), f"{nome}: tools nao e array: {linha!r}"
    return [item.strip().strip("'\"") for item in linha[1:-1].split(",") if item.strip()]


def test_triagem_preserva_tools_read_sem_agent():
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        conteudo = (agents_dir / "squad-triagem.agent.md").read_text(encoding="utf-8")
        assert _linha_tools(conteudo, "squad-triagem") == "['read']"


def test_montador_ganha_agent_preservando_lista_original():
    # Igualdade exata contra o fonte mais 'agent' no fim, checagem de mera
    # presenca passaria mesmo com o clobber antigo mantido e 'agent' anexado.
    fonte = (_repo_root() / "agent" / "squad-montador.agent.md").read_text(encoding="utf-8")
    esperado = _linha_tools(fonte, "squad-montador fonte")[:-1] + ", 'agent']"
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        conteudo = (agents_dir / "squad-montador.agent.md").read_text(encoding="utf-8")
        assert _linha_tools(conteudo, "squad-montador") == esperado


def test_nenhum_outro_agente_ganha_agent_e_tools_do_fonte_e_preservado():
    fonte_dir = _repo_root() / "agent"
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        for nome in AGENTES_SEM_DELEGACAO_REAL:
            gerado = (agents_dir / nome).read_text(encoding="utf-8")
            fonte = (fonte_dir / nome).read_text(encoding="utf-8")
            itens_gerados = _itens_tools(gerado, nome)
            assert "agent" not in itens_gerados, f"{nome} ganhou 'agent' indevidamente"
            assert _linha_tools(gerado, nome) == _linha_tools(fonte, nome), (
                f"{nome}: tools do fonte nao foi preservado"
            )


def test_todo_agente_tem_campos_novos_e_nenhum_tem_infer():
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        for nome in TODOS_OS_AGENTES:
            conteudo = (agents_dir / nome).read_text(encoding="utf-8")
            assert re.search(r"^disable-model-invocation:", conteudo, re.MULTILINE), (
                f"{nome} sem disable-model-invocation"
            )
            assert re.search(r"^user-invocable:", conteudo, re.MULTILINE), (
                f"{nome} sem user-invocable"
            )
            assert not re.search(r"^infer:", conteudo, re.MULTILINE), (
                f"{nome} ainda tem infer: sobrando"
            )


def test_triagem_disable_true_os_outros_cinco_false():
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        triagem = (agents_dir / "squad-triagem.agent.md").read_text(encoding="utf-8")
        assert "disable-model-invocation: true" in triagem
        for nome in TODOS_OS_AGENTES:
            if nome == "squad-triagem.agent.md":
                continue
            conteudo = (agents_dir / nome).read_text(encoding="utf-8")
            assert "disable-model-invocation: false" in conteudo, (
                f"{nome} deveria ter disable-model-invocation: false"
            )


def test_todos_os_seis_tem_user_invocable_true():
    with tempfile.TemporaryDirectory() as temp_dir:
        agents_dir = _instalar_para_copilot(Path(temp_dir))
        for nome in TODOS_OS_AGENTES:
            conteudo = (agents_dir / nome).read_text(encoding="utf-8")
            assert "user-invocable: true" in conteudo, f"{nome} sem user-invocable: true"
