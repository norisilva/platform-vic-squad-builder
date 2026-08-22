---
name: guardrails-backend-spotbugs
description: Construtor de guardrails SpotBugs para bugs reais, vazamento de recurso e seguranca em backend java. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails SpotBugs

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend`.

## Regras construidas

1. Plugin `spotbugs-maven-plugin` ou equivalente Gradle configurado com `effort=Max`, `threshold=Low` e `failThreshold=Medium`, build falha em achado de severidade `High` ou `Medium`, achado `Low` so reporta.
2. Plugin `find-sec-bugs` incluido, categoria de seguranca ativa, SQL Injection por concatenacao de string, senha ou chave hardcoded, uso de algoritmo criptografico fraco, deserializacao insegura.
3. Categoria `Correctness` ativa integralmente, `NP_NULL_ON_SOME_PATH`, comparacao de objeto com `==` em vez de `equals`, `equals` sem `hashCode` correspondente.
4. Categoria `Bad Practice` ativa para recurso nao fechado, `Stream`, `Connection`, `InputStream` aberto sem `try-with-resources` ou `close` garantido.
5. Categoria `Multithreaded Correctness` ativa, campo mutavel compartilhado sem sincronizacao, double-checked locking sem `volatile`.
6. Filtro de exclusao versionado. Toda exclusao de achado exige justificativa em comentario no arquivo de filtro, exclusao sem justificativa e tratada como guardrail enfraquecido e deve ser reportada ao usuario antes de aplicar.

## Artefatos

- Templates em `templates/spotbugs-config.xml.tmpl` e `templates/spotbugs-exclude.xml.tmpl`, renderer unico em `scripts/render_spotbugs.py`, gera os dois arquivos numa execucao. O agente nunca escreve esses arquivos a mao, sempre roda o renderer, contexto opcional, `effort`, `threshold`, `failThreshold`, `findsecbugs_version`, `excludeFilterFile`, `base_package_regex`, todos com default. `spotbugs-config.xml` e trecho pronto para colar no build, Maven ou Gradle, SpotBugs nao le arquivo de configuracao solto.
- Saida em `.squad/code_review/guardrails/`, na subpasta `spotbugs`.
- `spotbugs-exclude.xml` nasce vazio de proposito, cada exclusao futura exige comentario de justificativa.
- Entrada no catalogo sob `java_backend`, persona `vic-reviewer`, prioridade `P0`, achado de seguranca e sempre `P0` mesmo que o guardrail geral seja `P1`.
- Nivel basico por decisao, `guardrails-setup` nao oferece esta skill no catalogo padrao, so constroi se o usuario pedir explicitamente.
