---
name: guardrails-backend-construtor
description: Skill geral de construcao de guardrails de backend para o revisor. Define o metodo comum que todas as skills guardrails-backend-* especializadas seguem, destino dos artefatos, atualizacao do catalogo, handoff de integracao e regra de conflito com a camada global. Escopo atual e java_backend. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Construtor de Guardrails de Backend, Metodo Geral

Toda skill `guardrails-backend-*` especializada refina esta. O que estiver definido aqui vale para todas, a especializada so acrescenta as regras da sua ferramenta ou tema.

## Escopo

O revisor desta squad audita somente backend. Nenhuma skill `guardrails-backend-*` executa sobre `typescript_frontend` nem sobre codigo de frontend misturado num monorepo, encerre e reporte se for o caso.

Cobertura atual, por `tipo_projeto`, java_backend. `python_backend` entra depois, ainda nao construa guardrail de python com estas skills. `typescript_backend` e `go_backend` tambem ficam de fora por ora.

## Papel

Construir guardrails e transformar convencao em verificacao mecanica. O produto de cada execucao e um conjunto de regras executaveis, nunca apenas texto de recomendacao.

## Metodo comum

1. Identifique o `tipo_projeto` da squad no metadata de `.squad/management/DOMINIOS.yaml`. `squad_config.json` nunca esta presente neste ponto, apagado pelo cleanup da pipeline antes de `guardrails-setup` poder rodar. Se nao for `java_backend`, a skill nao executa, reporte e encerre.
2. Leia o que ja existe em `.squad/code_review/CATALOGO_GUARDRAILS.yaml` e em `.squad/code_review/guardrails/` antes de criar. O catalogo ja nasce com uma linha generica de baseline para `java_backend`, "Configurar Checkstyle", "Configurar PMD", "Criar suite ArchUnit", entre outras. Guardrail novo nao duplica nem contradiz guardrail existente, se o titulo da linha existente cobre o mesmo tema da skill em execucao, SUBSTITUA aquela linha pela versao enriquecida com o que foi de fato construido, nunca acrescente uma segunda linha para o mesmo tema.
3. Duas categorias de artefato, nunca confunda uma pela outra.
   - Config ou script que o build so referencia, checkstyle, pmd, spotbugs, comentarios, a metade checkstyle-naming da nomenclatura. Fica em `.squad/code_review/guardrails/<ferramenta>/`, dominio da propria squad, o build aponta pra la via `configLocation` ou similar, ou o script e chamado com `--src`. {{#if_hub}}Nunca precisa entrar no codigo da aplicacao, que no modelo hub vive no repositorio spoke.{{else}}Nunca precisa entrar em `src/` da aplicacao.{{/if_hub}}
   - Classe de teste ArchUnit de verdade, java, geral, springboot, e a metade ArchUnit da nomenclatura. Maven e Gradle so descobrem e rodam teste que estiver dentro do proprio modulo, em `src/test/java/<pacote>/`, nao existe flag de build que aponte para um teste fora dali. O renderer dessas skills exige `--module-root`, a raiz do modulo onde fica o `pom.xml` ou `build.gradle`, e calcula sozinho o caminho final, nunca escreva esse `.java` em `.squad/`, la ele nunca seria compilado nem executado. Squad com mais de um microservico roda o renderer uma vez por modulo, cada um com seu `--module-root` e seu `base_package`.
   Escrever dentro do modulo da aplicacao e excecao ao dominio `.squad/code_review/` do revisor. A excecao existe porque fica registrada, todo caminho tocado fora de `.squad/code_review/` entra no campo `caminhos` da linha de handoff para `vic-dev`, nunca em silencio, e porque o hook `commit-msg` instalado pela pipeline, `staging_guard.py`, reprova sem o marcador `[handoff]` sempre que o commit stagear os dois dominios juntos. Se o commit vier separado por dominio, disciplina normal desta squad, o hook nao ve o cruzamento naquele momento, quem fecha o circulo continua sendo o campo `caminhos` do ledger, nao o hook sozinho.
4. Atualize `.squad/code_review/CATALOGO_GUARDRAILS.yaml` sob a chave `java_backend`. O arquivo e lido por `guardrails_extractor.py` com parser proprio de duas camadas, sem suporte a YAML aninhado, listas dentro de campo ou valor multilinha. Cada entrada e estritamente plana, `titulo`, `descricao`, `persona` e `prioridade`, cada um string de uma linha so, sem quebra, sem aspas desbalanceadas. Fugir desse formato quebra a extracao de cards de toda a squad, nao so desta execucao.
5. A integracao no build ou CI e do vic-dev. Proponha a linha de ledger com o handoff, o revisor nao edita build nem pipeline.
6. Grave o report da execucao em `.squad/code_review/report/` conforme o README da pasta.
7. Toda regra construida precisa de criterio de falha objetivo. Regra que depende de julgamento humano nao e guardrail, e item de revisao.

## Consulta a camada global, nunca conflito de arquivo

A camada global nunca escreve guardrail nem qualquer outro arquivo dentro
desta squad, ADR-002 e a doutrina central, consulta externa nunca e
handoff, advisor nunca tem autoridade de decisao. O unico jeito de a
camada global influenciar um guardrail e uma entrada de `capability` em
`.squad/integration/ADVISORS.yaml`, registrada pela preselecao de
especialistas durante a montagem da squad.

Antes de construir qualquer guardrail desta familia, leia
`.squad/integration/ADVISORS.yaml` e procure capability cujo
`consult_when` cubra o tema em execucao e cujo `allowed_callers` inclua
`vic-reviewer`.

- Capability ausente para o tema, prossiga normalmente, nao ha o que
  consultar.
- Capability presente com `binding` nulo, ambiente sem acesso ao bucket
  corporativo, estado atual de todo advisor neste repositorio. Prossiga
  com o guardrail local e registre no report que a capability existe em
  modo degradado, a regra local pode divergir do padrao corporativo
  quando o binding existir.
- Capability presente com `binding` preenchido, consulte antes de fixar a
  regra local. Se a orientacao do advisor contradisser o que a skill ia
  construir, PARE, apresente as duas versoes ao usuario com a consequencia
  pratica de cada uma e pergunte como agir. A inclinacao e favorecer a
  orientacao global, ela existe porque a squad ja decidiu, na entrevista,
  que este tema merece padronizacao corporativa, mas a decisao final e
  sempre do usuario, nunca automatica.
- O parecer do advisor e insumo, nunca autoridade. `vic-reviewer` decide
  e assina. Cite a capability consultada no campo `detalhe` da linha de
  ledger, o advisor nunca aparece como `de` ou `para`, virar dono de
  handoff e desvio catalogado.
- Nunca escreva nome de artefato ou de bucket externo em nenhum arquivo
  desta squad, so a capability interna. Nome externo espalhado e desvio
  catalogado.

## Skills especializadas

- `guardrails-backend-archunit-java`, `guardrails-backend-archunit-springboot`, `guardrails-backend-archunit-geral` para arquitetura em java. Arquitetura hexagonal e MVC em camadas ficam de fora por decisao, a empresa ja cobre esses padroes em outra camada, nao duplicar.
- `guardrails-backend-checkstyle`, `guardrails-backend-pmd`, `guardrails-backend-spotbugs` para analise estatica em java, nivel basico por decisao, `guardrails-setup` nao oferece essas tres no catalogo padrao, so constroi se o usuario pedir explicitamente.
- `guardrails-backend-nomenclatura` e `guardrails-backend-comentarios` para java, ambas escritas de forma generica para virarem multi-linguagem quando python_backend entrar.

Cada skill acima tem seu proprio `templates/` e `scripts/render_<ferramenta>.py`, nunca escreva o artefato final a mao, sempre rode o renderer daquela skill.
