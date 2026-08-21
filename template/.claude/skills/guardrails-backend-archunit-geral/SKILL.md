---
name: guardrails-backend-archunit-geral
description: Construtor de guardrails ArchUnit genericos para backend java, ciclo de pacotes, classe utilitaria, sufixo de excecao, prefixo de interface e vazamento de dependencia de teste, sem assumir nenhum padrao de camada. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails ArchUnit, Baseline Geral

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend`. Baseline generica de higiene arquitetural, nao assume dominio, hexagonal, MVC ou qualquer outro layout de pacote, padrao de camada fica fora do escopo desta squad por decisao, a empresa ja cobre em outra camada.

As cinco regras abaixo sao agnosticas de layout interno de pacotes, verificadas de verdade contra ArchUnit 1.3.0, JUnit 5.11 e Maven Surefire, com fixture violando e fixture conforme, durante o desenvolvimento deste guardrail. Quatro delas usam `allowEmptyShould(true)`, ausencia de caso, projeto jovem sem classe utilitaria, sem excecao customizada, sem interface ainda, nao e violacao, so falta de amostra.

## Regras construidas

1. Sem ciclo de pacotes. Nenhum subpacote direto do pacote base pode formar ciclo de dependencia com outro. Falha, ciclo detectado.
2. Classe utilitaria correta. Classe cujo nome termina em `Utils` ou `Helper` tem modificador `final`. Falha, classe utilitaria sem `final`.
3. Excecao customizada com sufixo correto. Classe assinalavel a `RuntimeException` tem sufixo `Exception` no nome simples. Falha, subclasse de `RuntimeException` sem o sufixo. Checagem limitada a um salto de heranca, `RuntimeException` direto, ArchUnit nao resolve a cadeia completa ate `Exception` quando a classe alvo esta fora do escopo analisado, achado real durante o desenvolvimento.
4. Interface sem prefixo `I`. Nenhuma interface do projeto comeca com `I` maiusculo seguido de outra maiuscula. Falha, interface `IFoo` em vez de `Foo`.
5. Sem dependencia de teste em codigo de producao. Pacote de producao nunca depende de `org.junit` ou `org.mockito`. Falha, dependencia detectada fora do classpath de teste.

## Artefatos

- Template em `templates/ArquiteturaGeralTest.java.tmpl`, renderer em `scripts/render_archunit_geral.py`. O agente nunca escreve o teste ArchUnit a mao, sempre roda o renderer.
- Contexto obrigatorio, `base_package`, o pacote raiz real do codigo do projeto. Nunca preencha com pacote de exemplo.
- Saida DENTRO do modulo da aplicacao, nunca em `.squad/`. Uso, `python render_archunit_geral.py --context contexto.json --module-root caminho/do/modulo`, o renderer calcula sozinho `<module-root>/src/test/java/<base_package>/ArquiteturaGeralTest.java`, Maven e Gradle so descobrem e rodam teste que esta ali. Squad com mais de um microservico roda o renderer uma vez por modulo, com o `--module-root` e o `base_package` de cada um.
- Entrada no catalogo sob `java_backend`, persona `vic-arch`, prioridade `P2`, baseline e mais generica que skills especificas de framework, `descricao` cita o caminho real onde a classe foi escrita, um por modulo se houver mais de um.

Esta e a unica skill ArchUnit de proposito arquitetural geral desta squad, nao ha escalada para skill de camada especifica, isso ficou fora por decisao.
