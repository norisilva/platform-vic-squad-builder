---
name: guardrails-backend-nomenclatura
description: Construtor de guardrails de convencao de nomes, casing, metodo booleano, nome generico isolado e abreviacao ambigua, em backend java. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails de Nomenclatura

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend` por enquanto, escrita para virar multi-linguagem quando `python_backend` entrar, nao acople a regra a sintaxe java quando o conceito for generico.

Sufixo de excecao e prefixo de interface `I` ja sao guardrails de `guardrails-backend-archunit-geral`, esta skill nao duplica. Padrao de camada, controller versus service versus repository, fica fora do escopo desta squad por decisao, a empresa ja cobre em outra camada.

As duas regras via ArchUnit sao verificadas de verdade contra ArchUnit 1.3.0, JUnit 5.11 e Maven Surefire, com fixture violando e fixture conforme, durante o desenvolvimento deste guardrail. A regra de casing via Checkstyle fica no nivel basico, mesmo criterio de `guardrails-backend-checkstyle`.

## Regras construidas

1. Casing convencional. Classe e interface em PascalCase, metodo, variavel local, campo de instancia e parametro em camelCase, constante em UPPER_SNAKE_CASE, pacote em lowercase. Falha, identificador fora do padrao do proprio tipo. Nivel basico, via Checkstyle.
2. Metodo booleano com prefixo `is`, `has`, `can` ou `should`. Falha, metodo com retorno `boolean` sem um desses prefixos.
3. Nome generico banido como nome completo. Classe chamada exatamente `Manager`, `Helper`, `Util`, `Utils` ou `Processor`, sem nenhum qualificador de dominio, e sinal de responsabilidade mal definida. Falha, simple name igual a um desses termos. `PedidoValidator` ou `PagamentoProcessor` continuam permitidos, so o termo isolado falha.
4. Abreviacao ambigua banida como nome completo. Classe chamada exatamente `mgr`, `svc`, `impl`, `tmp` ou `data`. Falha, simple name igual a um desses termos.

## Artefatos

- Templates em `templates/NomenclaturaTest.java.tmpl` e `templates/checkstyle-naming.xml.tmpl`, renderer unico em `scripts/render_nomenclatura.py`, gera os dois arquivos numa execucao, com destinos diferentes de proposito. O agente nunca escreve esses arquivos a mao, sempre roda o renderer.
- Contexto obrigatorio, `base_package`, o pacote raiz real do codigo do projeto. Contexto opcional, `package_name_format`, regex do nome de pacote, com default.
- Uso, `python render_nomenclatura.py --context contexto.json --module-root caminho/do/modulo --out-dir caminho/dentro/de/.squad`.
- `NomenclaturaTest.java` e classe de teste ArchUnit de verdade, so funciona dentro do modulo, o renderer calcula sozinho `<module-root>/src/test/java/<base_package>/NomenclaturaTest.java`, Maven e Gradle so descobrem teste que esta ali, nunca em `.squad/`.
- `checkstyle-naming.xml` e config lida pelo build via `configLocation`, fica em `--out-dir`, dentro de `.squad/code_review/guardrails/`, na subpasta `nomenclatura`, criada nesta execucao, pode ser compartilhado entre modulos e importado pelo `checkstyle.xml` principal se `guardrails-backend-checkstyle` ja estiver instalada, ou usado isolado.
- Squad com mais de um microservico roda o renderer uma vez por modulo, com o `--module-root` e o `base_package` de cada um, o `checkstyle-naming.xml` pode ser reaproveitado entre eles se a convencao de nome for a mesma.
- Entrada no catalogo sob `java_backend`, persona `vic-reviewer`, prioridade `P1`.
