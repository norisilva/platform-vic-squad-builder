"""SPEC-062, item 6 do Plano de testes. Prosa de prompt lida por um agente
LLM nao da pra testar comportamento via pytest deterministico, mas o
arquivo `.agent.md` em si e testavel por leitura de texto, mesmo estilo
dos testes de frontmatter ja existentes (tests/test_instalar_copilot.py).

Confirma que o novo Passo 2 existe com a instrucao de fallback pra
`["claude"]` quando o marcador esta ausente, e que a renumeracao dos
passos 2 a 13 para 3 a 14 aconteceu de fato, sem quebrar a referencia
cruzada da secao Aprovacao Educacional dos Cards.
"""

from pathlib import Path

CONTEUDO = (Path(__file__).resolve().parent.parent / "agent" / "squad-montador.agent.md").read_text(encoding="utf-8")


def test_passo_2_le_marcador_de_formato_cliente():
    assert "2. **Ler o formato de cliente instalado" in CONTEUDO
    assert ".squad-consultor/formato_cliente.json" in CONTEUDO


def test_passo_2_tem_fallback_claude_quando_marcador_ausente():
    assert 'Arquivo ausente, trate como `["claude"]`' in CONTEUDO


def test_passo_3_git_init_renumerado_sem_mudar_conteudo():
    assert '3. Pergunte ao humano, nesses termos, "Este diretorio ja possui um repositorio Git?' in CONTEUDO


def test_passo_4_invoca_builder_com_formato_cliente():
    assert "4. Invoque o construtor deterministico" in CONTEUDO
    assert "python scripts/squad_builder.py --run-file squad_run.json --formato-cliente <valor-do-passo-2>" in CONTEUDO


def test_passos_renumerados_ate_14():
    for n in range(5, 15):
        assert f"\n{n}. " in CONTEUDO, f"passo {n} nao encontrado apos renumeracao"


def test_referencias_cruzadas_da_aprovacao_educacional_atualizadas():
    assert "Regra obrigatoria para o passo 10 do Protocolo de Montagem" in CONTEUDO
    assert "So avance pro passo 11 depois de obter a aprovacao" in CONTEUDO
