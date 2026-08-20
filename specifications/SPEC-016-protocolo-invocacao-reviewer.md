---
id: SPEC-016
titulo: Protocolo de invocacao do squad-reviewer-setup via artefatos em disco
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 2
arquivos_afetados:
  - agent/squad-reviewer-setup.agent.md
  - prompts/setup-reviewer.md
---

## Objetivo

Definir o protocolo completo de comunicacao do agente `squad-reviewer-setup` com o ecossistema: como e invocado, quem prepara o contexto, como repassa o resultado ao proximo estagio, e o comportamento de modo degradado quando skills nao estiverem disponiveis.

## Protocolo Normal

1. O humano (ou o `squad-triagem`) prepara o `reviewer_context.json` e o coloca na raiz da Fabrica.
2. O `squad-reviewer-setup` e invocado via frase em `prompts/setup-reviewer.md`.
3. O agente delega para `scripts/squad_reviewer_setup.py`.
4. O script grava `reviewer_report.json`.
5. O agente apresenta o resumo do relatorio ao humano.

## Modo Degradado

Se o motor da Fabrica nao estiver instalado no repo (modo global), o agente comunica claramente que nao pode rodar, orienta a instalacao por projeto e encerra. Nao improvisa alternativas.

## Frase de Invocacao

Arquivo `prompts/setup-reviewer.md`:
```
Configure os guardrails de review. Use o reviewer_context.json da raiz do squad-consultor para iniciar a montagem. Apos finalizar, me apresente o resumo do relatorio.
```

## Criterio de Saida

- `prompts/setup-reviewer.md` criado.
- `agent/squad-reviewer-setup.agent.md` com protocolo normal e modo degradado documentados.
- Teste de contrato: dado um `reviewer_context.json` valido, o script produz `reviewer_report.json` com `status: ok`.

## Resolucao

`prompts/setup-reviewer.md` criado com a frase de invocacao exata desta
SPEC. `agent/squad-reviewer-setup.agent.md` tem as duas secoes,
Protocolo Normal, quatro passos, e Modo Degradado, orientando
`python instalar.py --destino .` quando o motor da Fabrica nao esta
provisionado no repo. `tests/test_squad_reviewer_setup.py::test_reviewer_setup_instala_checkstyle_pmd_spotbugs`
cobre exatamente o teste de contrato pedido, `reviewer_context.json`
valido produzindo `reviewer_report.json` com `status: ok`.
