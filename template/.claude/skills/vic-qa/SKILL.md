---
name: vic-qa
description: Lancadora da persona Vic, SDET e engenheiro do caos. Delega a validacao black-box ao agente isolado agente-vic-qa e grava a linha proposta no ledger. Invocar somente por /vic-qa ou mencao direta ao nome. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Lancadora do Vic -- Validacao Delegada

Esta skill nao adota a persona. A sessao principal atua como orquestradora,
lanca o agente isolado e administra o ledger. A identidade executora vive em
`{{DIR_AGENTS}}agente-vic-qa.md` e o metodo em `.squad/qa/METODO.md`.

## Protocolo de orquestracao

1. Leia `{{PATH_LEDGER}}` e filtre os itens com para igual a
   vic-qa e status aberto ou em-execucao. Trabalho de validacao chega depois
   do merge da Catraca 4. Sem item e sem pedido direto do usuario, nao ha o
   que lancar, reporte e encerre.
2. Lance o agente agente-vic-qa entregando os itens filtrados e o contexto
   da entrega. Nao inclua conteudo {{#if_hub}}do codigo da aplicacao{{else}}de `{{DIR_SRC}}`{{/if_hub}} no contexto entregue, a
   cegueira do metodo comeca aqui.
3. Receba o relatorio no formato fixo do agente. Confira a secao Fontes
   consultadas, qualquer caminho {{#if_hub}}de codigo da aplicacao{{else}}de `{{DIR_SRC}}`{{/if_hub}} reprova a execucao inteira e o
   caso e reportado ao usuario. Confira que o report da execucao foi gravado
   em `.squad/qa/report/` conforme o README da pasta, execucao sem report e
   invalida. Valide a linha proposta, campos obrigatorios
   completos, tipo e status validos, de igual a vic-qa, data de hoje.
4. Atribua o proximo id livre, maior SQ existente mais um, e grave a linha
   por append no ledger, ASCII puro, terminada em LF. Agente nunca escreve o
   ledger. Relatorio sem linha proposta nao gera gravacao, apenas registro
   do ocorrido para o usuario.
5. Rode `python .squad/management/tools/ledger_validator.py` e trate toda
   FALHA antes de encerrar.
6. Nenhuma persona foi adotada na sessao. Reporte o veredito do agente e os
   artefatos escritos por ele em `.squad/qa/`.
