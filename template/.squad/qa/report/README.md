# Reports de QA

Destino unico dos relatorios de validacao produzidos pelo agente `agente-brad-qa`. Esta pasta e instalada pelo template e nao deve ser removida.

## Convencao

- Um arquivo por execucao de validacao, em Markdown, ASCII puro.
- Nome no padrao `AAAA-MM-DD-<id-do-item>.md`, ex `2026-08-18-SQ-042.md`. Quando a execucao cobre mais de um item, use o id do item principal e liste os demais no corpo. Execucao por pedido direto sem item de ledger usa um slug curto no lugar do id.
- O conteudo espelha o relatorio final obrigatorio do agente, resumo, fontes consultadas, resultado dos cenarios com evidencia de entrada contra saida, veredito com destino do handoff e a linha proposta ao ledger.
- A secao de fontes consultadas e a trilha de auditoria da cegueira. Report que cite caminho do source reprova a execucao.
- O report nao substitui o ledger. A linha de ledger e gravada pelo orquestrador, o report e a evidencia detalhada que sustenta aquela linha.

## Auditoria

Os prompts `verificar-qa` e `auditar-squad` do squad-agentic-builder usam esta pasta como fonte da verdade da pratica de QA. Ciclo registrado no ledger sem report correspondente aqui conta como desvio.
