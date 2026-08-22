---
name: guardrails-setup
description: Orquestra a construcao inicial ou incremental de guardrails de backend para o revisor, lancando o agente isolado agente-vic-reviewer-guardrails. Roda como etapa posterior a montagem da squad, sob demanda do usuario. Invocar somente por /guardrails-setup ou mencao direta ao nome. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails Setup

Esta skill nao adota persona. A sessao principal atua como orquestradora,
apresenta o catalogo de skills disponiveis, confirma a selecao com o
usuario, lanca o agente isolado e administra o ledger. A identidade
executora vive em `.claude/agents/agente-vic-reviewer-guardrails.md`.

## Quando rodar

Depois que `squad-montador` confirmou a instanciacao com sucesso. Esta
skill nao faz parte do fluxo de montagem nem do fluxo continuo de revisao
de codigo, e uma etapa isolada, disparada quando o usuario quer equipar ou
reforcar os guardrails de backend da squad.

## Catalogo de skills

Escopo atual `java_backend`, as demais linguagens ainda nao tem skills de
guardrail. Apresente ao usuario a lista abaixo e pergunte quais deseja
construir nesta execucao, nenhuma e obrigatoria.

- `guardrails-backend-archunit-java`, praticas modernas de Java 25+.
- `guardrails-backend-archunit-springboot`, Spring Boot 4+.
- `guardrails-backend-archunit-geral`, baseline sem padrao arquitetural declarado.
- `guardrails-backend-checkstyle`, `guardrails-backend-pmd`,
  `guardrails-backend-spotbugs`, analise estatica, nivel basico, nao
  ofereca por padrao, so construa se o usuario pedir explicitamente.
- `guardrails-backend-nomenclatura`, `guardrails-backend-comentarios`,
  convencao.

Arquitetura hexagonal e MVC em camadas ficam fora do catalogo por decisao,
a empresa ja cobre esses padroes em outra camada, guardrails-setup nao
duplica.

## Protocolo de orquestracao

1. Confirme o `tipo_projeto` da squad no metadata de
   `.squad/management/DOMINIOS.yaml`. `squad_config.json` nunca esta
   presente neste ponto, apagado pelo cleanup da pipeline antes desta
   skill poder rodar. Diferente de `java_backend`, informe que o escopo
   atual nao cobre esse tipo e encerre.
2. Apresente o catalogo acima, confirme com o usuario a selecao de skills
   para esta execucao.
3. As skills `guardrails-backend-archunit-*` e `guardrails-backend-nomenclatura`
   escrevem uma classe de teste dentro do modulo da aplicacao, nunca em
   `.squad/`. Se a squad tiver mais de um microservico, mais de um `pom.xml`
   ou `build.gradle` no repositorio, confirme com o usuario em quais
   modulos construir, um por um ou todos.
4. Lance o agente `agente-vic-reviewer-guardrails` entregando a selecao
   confirmada, o `tipo_projeto`, o modulo ou modulos alvo e, se esta for
   uma segunda rodada depois de o usuario responder uma pendencia
   anterior, `decisoes_previas`. O agente isolado nunca pergunta nada ao
   usuario diretamente nem espera resposta sincrona, quem pergunta e
   sempre voce, orquestrador, depois de receber o relatorio.
5. Receba o relatorio no formato fixo do agente. Confira que o report de
   cada skill executada, mesmo quando o resultado foi pausa por conflito
   ou deferir ao global, foi gravado em `.squad/code_review/report/`
   com o nome temporario `PENDENTE-<slugs>.md` descrito no arquivo do
   agente. Renomeie esse report pro padrao definitivo
   `AAAA-MM-DD-<id-do-item>.md` assim que atribuir o id real no passo 7.
   Havendo conflito no campo 3 do relatorio ainda sem `decisoes_previas`
   correspondente, pare aqui, leve a pergunta ao usuario, e quando ele
   responder, relance o agente numa segunda rodada com
   `decisoes_previas` preenchido pra aquela capability, `seguir-local`
   ou `deferir-global`, antes de prosseguir para o ledger.
6. Relatorio sem linha proposta, nada a gravar, so relate o ocorrido ao
   usuario e encerre. Relatorio com linha proposta, valide campos
   obrigatorios completos, tipo e status validos. Tipo `handoff`, de
   `vic-reviewer` para `vic-dev`, quando algum guardrail foi construido
   nesta rodada. Tipo `decisao`, de e para `vic-reviewer`, quando o
   usuario decidiu deferir ao global sem construir nada localmente.
7. Atribua o proximo id livre, maior SQ existente mais um, grave por append
   no ledger, ASCII puro, terminada em LF. Agente nunca escreve o ledger.
8. Rode `python .squad/management/tools/ledger_validator.py` e trate toda
   FALHA antes de encerrar.
9. Reporte ao usuario o `.squad/code_review/CATALOGO_GUARDRAILS.yaml`
   atualizado e os artefatos escritos.
