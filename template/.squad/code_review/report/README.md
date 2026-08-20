# Reports do Revisor

Destino unico dos relatorios de revisao produzidos pelos agentes isolados do revisor, `agente-brad-reviewer` e `agente-brad-reviewer-guardrails`. Esta pasta e instalada pelo template e nao deve ser removida.

## Convencao

- Um arquivo por execucao, em Markdown, ASCII puro.
- Nome no padrao `AAAA-MM-DD-<id-do-item>.md`, ex `2026-08-18-SQ-042.md`. Quando a execucao cobre mais de um item, use o id do item principal e liste os demais no corpo. Execucao por pedido direto sem item de ledger usa um slug curto no lugar do id.
- O id real do ledger so existe depois que o orquestrador processa o relatorio do agente. Enquanto isso, o agente grava com nome temporario `PENDENTE-<slug>.md`, o orquestrador renomeia pro padrao definitivo assim que atribui o id real. Report que fica `PENDENTE-*` sem renomear apos o ciclo terminar e desvio a corrigir.
- O conteudo espelha o relatorio final obrigatorio do agente que gravou, resumo, achados ou guardrails construidos com caminho de arquivo, veredito com destino do handoff quando houver, e a linha proposta ao ledger quando houver.
- O report nao substitui o ledger. A linha de ledger e gravada pelo orquestrador, o report e a evidencia detalhada que sustenta aquela linha.

## Auditoria

Os prompts `verificar-code-review` e `auditar-squad` do squad-agentic-builder usam esta pasta como fonte da verdade da pratica de code review. Ciclo registrado no ledger sem report correspondente aqui conta como desvio.
