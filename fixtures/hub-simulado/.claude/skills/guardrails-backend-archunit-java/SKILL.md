---
name: guardrails-backend-archunit-java
description: Construtor de guardrails ArchUnit para as praticas modernas de Java 25+ em backend, api legada banida, threads diretas, estado global mutavel e System.exit fora do main. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails ArchUnit, Java 25+

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend`, projeto declarando baseline de linguagem 25 ou superior no build. Se o build declarar baseline menor, reporte a incompatibilidade e encerre sem construir.

As quatro regras abaixo sao agnosticas de layout interno de pacotes, nenhuma assume subpasta de dominio, evento ou bootstrap, o unico fato de projeto exigido e o pacote base real. Verificadas de verdade contra ArchUnit 1.3.0, JUnit 5.11 e Maven Surefire, com fixture violando e fixture conforme, durante o desenvolvimento deste guardrail.

## Regras construidas

1. API legada banida. Nenhuma classe do projeto pode depender de `java.util.Date`, `java.util.Calendar`, `java.util.Vector`, `java.util.Hashtable` ou `java.util.Stack`. Substitutos, `java.time.*` e as collections modernas. Falha, qualquer dependencia detectada num desses cinco tipos.
2. Threads criadas diretamente. Nenhuma classe do projeto pode depender de `Thread`. Preferir `Executors.newVirtualThreadPerTaskExecutor` ou `StructuredTaskScope`. Falha, qualquer dependencia detectada em `Thread`, instanciacao ou chamada de metodo.
3. Sem campo publico estatico mutavel. Campo `public static` sem `final` e estado global sem controle. Falha, campo publico estatico sem `final`.
4. `System.exit` restrito ao metodo `main`. Nenhuma classe que nao declare um metodo `main(String[])` pode chamar `System.exit`. Falha, chamada de `System.exit` fora de uma classe com `main`.

## Artefatos

- Template em `templates/Java25ConventionsTest.java.tmpl`, renderer em `scripts/render_archunit_java.py`. O agente nunca escreve o teste ArchUnit a mao, sempre roda o renderer.
- Contexto obrigatorio, `base_package`, o pacote raiz real do codigo do projeto. Nunca preencha com pacote de exemplo.
- Saida DENTRO do modulo da aplicacao, nunca em `.squad/`. Uso, `python render_archunit_java.py --context contexto.json --module-root caminho/do/modulo`, o renderer calcula sozinho `<module-root>/src/test/java/<base_package>/Java25ConventionsTest.java`, Maven e Gradle so descobrem e rodam teste que esta ali. Squad com mais de um microservico roda o renderer uma vez por modulo, com o `--module-root` e o `base_package` de cada um.
- Entrada no catalogo sob `java_backend`, persona `vic-arch`, prioridade `P1`, `descricao` cita o caminho real onde a classe foi escrita, um por modulo se houver mais de um.

## Fora de escopo

Regras de camada arquitetural, hexagonal ou MVC, ficam fora do escopo desta squad por decisao, a empresa ja cobre em outra camada, esta skill nao duplica. Regras especificas do framework Spring ja existem em `guardrails-backend-archunit-springboot`, esta skill nao assume padrao de dominio nenhum.
