---
name: migrar-para-hub
description: Migra uma squad ja instanciada de repositorio unico para hub e spokes, Estrategia 2, extraindo o codigo de producao via git subtree split pro repositorio spoke novo e mantendo .squad/, LEDGER.jsonl e DOMINIOS.yaml exatamente onde sempre estiveram. Executa somente sob autoridade da persona vic-arch, dona da arquitetura e do .squad/management/. Invocar somente por /migrar-para-hub ou mencao direta ao nome. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Migrar Para Hub

Esta skill nao adota persona. A sessao principal atua sob autoridade de
vic-arch, ja ativa quando esta skill roda, e administra o ledger. A
operacao deterministica vive em
`.squad/management/tools/squad_migrator.py`, SPEC-043, Estrategia 2.

## Regra de autoridade

Esta skill executa somente sob autoridade da Vic. Se vic-arch nao esta
ativa na sessao e o usuario nao autorizou em nome dela, nao migre a
squad, informe a exclusividade de arquitetura.

## Quando rodar

So numa squad ainda `metadata.topologia: unico` em
`.squad/management/DOMINIOS.yaml`. Squad ja `hub` nao precisa migrar, use
`registrar-spoke` pra adicionar servico novo. Este e o cenario mais
arriscado do modelo hub e spoke inteiro, mexe em squad real com
`LEDGER.jsonl` e historico de git que nao podem ser perdidos nem
reescritos, confirme com o usuario antes de rodar que ninguem mais tem
commit pendente pra entrar nesta squad enquanto a migracao roda.

## Protocolo de orquestracao

1. Se o nome do spoke novo nao veio explicito na mensagem do usuario,
   pergunte, nunca assuma. `github_repo_slug` e `tipo_projeto` sao
   opcionais, mesma disciplina de `registrar-spoke`, pergunte uma vez
   cada, siga sem eles se o usuario nao souber ainda.
2. Confirme com o usuario que a arvore de trabalho esta limpa, sem
   commit pendente de ninguem, antes de rodar. O script tambem confere
   isso sozinho e recusa se nao estiver, mas perguntar antes evita
   surpresa no meio do passo a passo.
3. Rode
   `python .squad/management/tools/squad_migrator.py --spoke <nome> --data <AAAA-MM-DD> [--github-repo-slug <dono/repo>] [--tipo-projeto <tipo>]`.
   Voce nunca escreve `DOMINIOS.yaml`, `LEDGER.jsonl`, nenhum `SKILL.md`
   nem `agente-*.md` a mao, nunca roda `git subtree` a mao, toda a
   operacao passa pelo script.
4. Saida `[FALHA]` na primeira linha, nada foi gravado alem do que a
   propria mensagem de falha descrever, leve o motivo ao usuario e pare
   aqui. Se a falha citar a tabela de patches das personas, o template
   evoluiu depois que essa tabela foi escrita, isso e trabalho de
   correcao de rumo em `squad_migrator.py` na Fabrica, nunca conserto a
   mao dentro da squad.
5. Se a falha acontecer depois do modo somente leitura ja ter sido
   ativado, o arquivo sinalizador de migracao em andamento dentro de
   `.squad/management/` e o hook `pre-commit` temporario continuam la de
   proposito, ate o problema ser resolvido e a migracao rodar nova vez
   com sucesso. Nunca apague esse sinalizador a mao, ele so existe
   enquanto uma migracao esta de fato em curso.
6. Saida `[MIGRACAO OK]` no final, a validacao final do
   `squad_validator.py` ja fechou sem falha dentro do proprio script,
   modo somente leitura ja foi desativado. Reporte ao usuario o spoke
   novo criado, o backup gravado em
   `.squad/management/BACKUP_PRE_MIGRACAO_<data>.bundle`, e a linha
   marco de migracao gravada no ledger.
7. Confirme ao usuario que o CI do spoke precisa apontar pro remoto novo
   se o repositorio for publicado, o script so grava `ci.yml` local
   quando o hub ja declara `github_repo_slug`.
