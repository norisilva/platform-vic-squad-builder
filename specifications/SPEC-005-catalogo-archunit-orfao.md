---
id: SPEC-005
titulo: catalogo de guardrails ainda promete checagem de dependencia entre camadas que nenhuma skill viva implementa
severidade: medio
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-18
arquivos_afetados:
  - template/.squad/code_review/CATALOGO_GUARDRAILS.yaml (linhas 31 a 34, chave java_backend, titulo Criar suite ArchUnit)
---

## Sintoma

A entrada de baseline do catalogo, que existe desde a instanciacao
inicial da squad antes de qualquer guardrail ser construido, descreve
"validar dependencias de camada, controller nao acessa repository
direto, etc". Esse e exatamente o tipo de checagem de padrao de camada
que a decisao de escopo excluiu, e que todas as cinco skills que
mencionam o tema, archunit-geral, archunit-java, archunit-springboot,
guardrails-backend-construtor, guardrails-setup, afirmam
consistentemente estar fora do escopo. Nenhuma das tres skills ArchUnit
implementa checagem de controller contra repository. A linha do
catalogo nunca sera substituida por nenhuma skill hoje disponivel,
porque nenhuma delas cobre esse tema, entao fica pendurada como
promessa morta ate alguem editar o YAML a mao.

## Causa raiz

O catalogo de baseline foi escrito antes da decisao de remover
arquitetura hexagonal e MVC em camadas do escopo, e nunca foi
atualizado para refletir a decisao, apesar de toda a documentacao
textual ter sido atualizada.

## Comportamento esperado

A descricao da entrada de baseline deve refletir o escopo real coberto
hoje pelas tres skills ArchUnit disponiveis, ciclo de pacotes, praticas
modernas de Java 25+, convencoes Spring Boot 4+, sem mencionar checagem
de dependencia entre camadas.

## Plano de correcao

1. Reescrever a `descricao` da entrada "Criar suite ArchUnit" em
   `CATALOGO_GUARDRAILS.yaml` para descrever o escopo real, por exemplo
   cobrindo ciclo de pacotes e praticas de codigo moderno, sem prometer
   checagem de camada.
2. Rodar `guardrails_extractor.py --domain code_review` numa squad de
   teste apos a mudanca, confirmar que o card extraido reflete o texto
   novo e que o parser de duas camadas continua aceitando o arquivo.

## Criterios de aceitacao

- Grep por "camada" ou "controller" ou "repository" dentro de
  `CATALOGO_GUARDRAILS.yaml` nao retorna mais nenhuma linha associada a
  suite ArchUnit.
- `pytest tests/test_catalogs.py -q` e qualquer teste que valide o
  catalogo continuam verdes apos a mudanca.
- Instanciacao real de squad `java_backend`, seguida de
  `squad_validator.py`, continua com 8 verificacoes limpas.

## Resolucao

Corrigido diretamente pelo usuario, fora do fluxo de trabalho deste
agente. `descricao` da entrada "Criar suite ArchUnit" em
`CATALOGO_GUARDRAILS.yaml` agora le "Escrever testes JUnit usando
ArchUnit para validar ciclo de pacotes, praticas de codigo moderno em
Java e convencoes", sem mencao a camada, controller ou repository, bate
exatamente com o escopo real das tres skills ArchUnit disponiveis.

Os tres criterios de aceitacao verificados por mim depois do fato.
Grep por camada, controller e repository no catalogo inteiro so
retorna a entrada generica de `outro:`, "Configurar um mecanismo de
analise de dependencias e camadas", bucket de fallback pra linguagem
ainda nao identificada, fora do escopo desta correcao, java_backend e
ArchUnit especificamente, nao e referencia orfa da decisao de remover
hexagonal e MVC. `pytest tests/test_catalogs.py -q` verde. Instanciacao
real de squad `java_backend` seguida de `squad_validator.py` continua
com 8 verificacoes limpas.
