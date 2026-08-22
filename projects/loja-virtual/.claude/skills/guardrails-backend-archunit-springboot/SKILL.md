---
name: guardrails-backend-archunit-springboot
description: Construtor de guardrails ArchUnit para praticas Spring Boot 4+, injecao por construtor, camada web isolada, retorno explicito de endpoint, sem service locator, configuracao isolada e transacao no lugar certo, em backend java. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails ArchUnit, Spring Boot 4+

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend` com Spring Boot 4 ou superior declarado no build. Se o build declarar Spring Boot 3 ou anterior, reporte a incompatibilidade de versao e encerre sem construir. O agente isolado nunca pergunta nada ao usuario diretamente nem espera resposta sincrona, mesma regra que `guardrails-setup/SKILL.md` ja define pra qualquer skill deste catalogo.

As seis regras abaixo sao verificadas de verdade contra ArchUnit 1.3.0, JUnit 5.11 e Maven Surefire, com fixture violando e fixture conforme, durante o desenvolvimento deste guardrail. As anotacoes Spring sao checadas pelo nome totalmente qualificado, o teste gerado nao precisa importar as classes reais do Spring para as checagens de anotacao, so `ApplicationContext` exige a dependencia real no classpath, ja presente em qualquer projeto Spring Boot.

## Regras construidas

1. Injecao por construtor obrigatoria. Nenhum campo do projeto pode ser anotado com `@Autowired`. Falha, campo anotado.
2. Controller REST so no pacote web. Classe anotada `@RestController` reside em pacote contendo `web` ou `controller`. Falha, `@RestController` fora desses pacotes.
3. Endpoint retorna tipo explicito. Metodo anotado `@GetMapping`, `@PostMapping`, `@PutMapping` ou `@DeleteMapping` nao tem tipo de retorno bruto `Object`. Falha, retorno `Object` num desses metodos.
4. Sem uso de `ApplicationContext` como service locator. Nenhuma classe fora de pacote `config` ou `bootstrap` pode chamar `ApplicationContext.getBean(String)`. Falha, chamada fora desses pacotes. Checagem limitada a sobrecarga `getBean(String)`, `ApplicationContext` tem varias sobrecargas do mesmo metodo, ArchUnit exige assinatura exata por chamada.
5. Configuracao isolada. Classe anotada `@Configuration` so tem metodo publico anotado com `@Bean`, metodo publico sem `@Bean` numa classe de configuracao e logica de negocio vazando. Falha, metodo publico sem `@Bean`.
6. Transacao no lugar certo. Classe com sufixo `Repository` ou `Controller` nao pode ser anotada `@Transactional`. Falha, anotacao numa dessas classes. Checagem no nivel de classe, uso de `@Transactional` em metodo isolado fica fora do alcance mecanico desta regra, tratar por revisao humana do vic-reviewer.

## Artefatos

- Template em `templates/SpringBootConventionsTest.java.tmpl`, renderer em `scripts/render_archunit_springboot.py`. O agente nunca escreve o teste ArchUnit a mao, sempre roda o renderer.
- Contexto obrigatorio, `base_package`, o pacote raiz real do codigo do projeto. Nunca preencha com pacote de exemplo.
- Saida DENTRO do modulo da aplicacao, nunca em `.squad/`. Uso, `python render_archunit_springboot.py --context contexto.json --module-root caminho/do/modulo`, o renderer calcula sozinho `<module-root>/src/test/java/<base_package>/SpringBootConventionsTest.java`, Maven e Gradle so descobrem e rodam teste que esta ali. Squad com mais de um microservico Spring Boot roda o renderer uma vez por modulo, com o `--module-root` e o `base_package` de cada um.
- Entrada no catalogo sob `java_backend`, persona `vic-arch`, prioridade `P1`, `descricao` cita o caminho real onde a classe foi escrita, um por modulo se houver mais de um.

## Composicao

As regras acima sao especificas do framework Spring, nao fiscalizam padrao de camada arquitetural, hexagonal ou MVC, isso fica fora do escopo desta squad por decisao, a empresa ja cobre em outra camada.
