"""SPEC-062, teste de unidade do modulo scripts/formato_cliente_adapter.py.

Chama as duas funcoes direto, sem tocar disco, mesmo padrao de
tests/test_squad_instantiator_if_hub.py. Cobre o item 1 do Plano de testes
de SPEC-062.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from formato_cliente_adapter import (  # noqa: E402
    tools_claude_para_lista,
    traduzir_agente_isolado_para_copilot,
)

FONTE = """---
name: agente-vic-reviewer
description: Executor isolado da persona Vic, revisor de codigo.
tools: Read, Grep, Glob, Bash, Write
disable-model-invocation: true
author: squad-agentic-builder
version: 1.0.0
---

Corpo do agente, sem alteracao esperada nesta traducao.
"""


def test_tools_claude_para_lista_mapeamento_esperado():
    # Tabela fechada no Limites atualizado de SPEC-062, confirmada contra a
    # doc oficial (exemplo 'tools: [agent, read, search, edit]' na pagina
    # de subagents) e contra o comportamento ja em producao dos agentes da
    # Fabrica ('execute' ja comprovado real pra comando de shell).
    assert tools_claude_para_lista("Read, Grep, Glob, Bash, Write") == [
        "read", "search", "execute", "edit",
    ]


def test_tools_claude_para_lista_dedup_grep_glob():
    # Grep e Glob mapeiam pro mesmo 'search', a lista final nao duplica.
    assert tools_claude_para_lista("Grep, Glob") == ["search"]


def test_traduz_tools_para_colchetes_e_inclui_agent():
    convertido = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    assert "tools: ['read', 'search', 'execute', 'edit', 'agent']" in convertido


def test_traduz_sem_delegacao_nao_inclui_agent():
    convertido = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=False)
    assert "tools: ['read', 'search', 'execute', 'edit']" in convertido
    assert "'agent'" not in convertido


def test_traduz_preserva_disable_model_invocation_exato():
    convertido = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    assert "disable-model-invocation: true" in convertido


def test_traduz_adiciona_user_invocable_true():
    convertido = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    assert "user-invocable: true" in convertido


def test_traduz_corpo_preservado():
    convertido = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    assert "Corpo do agente, sem alteracao esperada nesta traducao." in convertido


def test_traduz_idempotente_agent_nao_duplica():
    primeira = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    segunda = traduzir_agente_isolado_para_copilot(FONTE, delega_de_verdade=True)
    assert primeira == segunda
    assert segunda.count("'agent'") == 1
