---
name: guardrails-backend-pmd
description: Construtor de guardrails PMD para complexidade, codigo morto e design de classes em backend java. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails PMD

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend`.

## Regras construidas

1. Rulesets ativos, `category/java/bestpractices.xml`, `category/java/design.xml`, `category/java/errorprone.xml`, `category/java/codestyle.xml` restrito as regras de estrutura, nao de nome, e `category/java/multithreading.xml`.
2. `CyclomaticComplexity` maximo 10 por metodo, `NPathComplexity` maximo 200, `NcssCount` com `methodReportLevel` maximo 60 linhas. Acima disso falha o build.
3. `ExcessiveParameterList` maximo 5 parametros por metodo. Metodo com mais parametros falha, use objeto de parametro.
4. `TooManyFields`, `GodClass` e `NcssCount` com `classReportLevel` maximo 1500 linhas ativos para apontar classe sobrecarregada, falha aciona revisao de responsabilidade unica, nao so warning.
5. `UnusedPrivateField`, `UnusedPrivateMethod`, `UnusedLocalVariable`, `UnusedFormalParameter` ativos, codigo morto falha o build.
6. `EmptyCatchBlock`, `AvoidCatchingGenericException`, `AvoidThrowingRawExceptionTypes` ativos, excecao generica capturada ou lancada sem tipo especifico falha.
7. `AvoidDuplicateLiterals` ativo, string literal repetida mais de 3 vezes no mesmo arquivo falha, extrair para constante.
8. Build falha em prioridade 1 e 2 do PMD, prioridade 3 a 5 reporta sem falhar, para nao afogar o time em ruido no inicio.

## Artefatos

- Template em `templates/pmd-ruleset.xml.tmpl`, renderer em `scripts/render_pmd.py`. O agente nunca escreve o `pmd-ruleset.xml` a mao, sempre roda o renderer, contexto opcional, `max_cyclomatic_complexity`, `max_npath_complexity`, `max_method_length`, `max_class_length`, `max_parametros`, `max_literais_duplicados`, todos com default.
- Saida em `.squad/code_review/guardrails/`, na subpasta `pmd`, arquivo `pmd-ruleset.xml`.
- Entrada no catalogo sob `java_backend`, persona `vic-reviewer`, prioridade `P0`.
- Nivel basico por decisao, `guardrails-setup` nao oferece esta skill no catalogo padrao, so constroi se o usuario pedir explicitamente.
- `NcssCount` substitui `ExcessiveMethodLength` e `ExcessiveClassLength`, ambas removidas do PMD 7, achado real verificado contra o plugin Maven durante o desenvolvimento deste guardrail.

## Sobreposicao com Checkstyle

PMD cobre design e complexidade, Checkstyle cobre estilo e formatacao. Nao duplique `LineLength` nem `ImportOrder` aqui, essas ficam em `guardrails-backend-checkstyle`.
