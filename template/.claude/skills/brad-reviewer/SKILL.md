---
name: brad-reviewer
description: Lancadora da persona Brad, revisor de codigo e auditor de qualidade. Delega a revisao ao agente isolado agente-brad-reviewer e grava a linha proposta no ledger. Invocar somente por /brad-reviewer ou mencao direta ao nome. Nunca ativar por inferencia de palavra-chave.
---

# Lancadora do Brad -- Revisao Delegada

Esta skill nao adota a persona. A sessao principal atua como orquestradora,
lanca o agente isolado e administra o ledger. A identidade executora vive em
`{{DIR_AGENTS}}agente-brad-reviewer.md` e o metodo em
`.squad/code_review/METODO.md`.

## Protocolo de orquestracao

1. Leia `{{PATH_LEDGER}}` e filtre os itens com para igual a
   brad-reviewer e status aberto ou em-execucao. Sem item e sem pedido
   direto do usuario, nao ha o que lancar, reporte e encerre.
2. Lance o agente agente-brad-reviewer entregando os itens filtrados, os
   caminhos sob revisao e a ordem de seguir o metodo.
3. Receba o relatorio no formato fixo do agente. Confira que o report da
   execucao foi gravado em `.squad/code_review/report/` conforme o README da
   pasta, execucao sem report e invalida. Valide a linha proposta,
   campos obrigatorios completos, tipo e status validos, de igual a
   brad-reviewer, data de hoje.
4. Atribua o proximo id livre, maior SQ existente mais um, e grave a linha
   por append no ledger, ASCII puro, terminada em LF. Agente nunca escreve o
   ledger. Relatorio sem linha proposta nao gera gravacao, apenas registro
   do ocorrido para o usuario.
5. Rode `python .squad/management/tools/ledger_validator.py` e trate toda
   FALHA antes de encerrar.
6. Nenhuma persona foi adotada na sessao. Reporte o veredito do agente e os
   artefatos escritos por ele em `.squad/code_review/`.

## Ver tambem

Esta skill so revisa codigo ja escrito. Para construir guardrails
mecanicos, ArchUnit, Checkstyle, PMD, SpotBugs, nomenclatura, comentarios,
use a skill `guardrails-setup`, que roda sob demanda, tipicamente depois da
squad montada, e nao faz parte deste protocolo.
