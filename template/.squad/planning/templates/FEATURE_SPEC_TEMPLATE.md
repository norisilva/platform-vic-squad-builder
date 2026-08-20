# Feature Specification Template

> Copie este arquivo para {{DIR_DOCS_FEATURES}}[EPIC-ID]/[FEATURE-ID].md e preencha cada secao.
> Remova secoes marcadas como "quando aplicavel" se nao forem relevantes para a Feature.

---

## 1. Identificacao

**Epic:**
Nome do Epic ao qual a Feature pertence.

**Feature:**
Nome curto e orientado a capacidade entregue.

**ID:**
Identificador unico da Feature. Exemplo: F3-ACTION-DRS

**Status:**
Discovery | Specifying | Ready | In Progress | Done | Deprecated

**Tipo:**
Functional | Technical | Architectural | Accessibility | Intelligence | Infrastructure

---

## 2. Objetivo

Se esta Feature nasceu de uma descoberta formal de negocio, preencha
esta secao a partir do `brd.json` correspondente em
`.squad/planning/discovery/`, gerado pela persona brad-biz. Feature sem
BRD previo preenche a secao pela conversa direta com brad-pm, normal
pra pedido ja bem definido.

### Problema

Descrever objetivamente qual problema existe hoje.

### Objetivo da Feature

Descrever o que a Feature passa a permitir fazer.

### Valor esperado

Explicar por que essa capacidade e importante para o produto.

---

## 3. User Story

Como [tipo de usuario/sistema]

Quero [capacidade/comportamento]

Para [resultado/beneficio]

---

## 4. Escopo

### Incluido

- Comportamento A
- Comportamento B
- Comportamento C

### Nao incluido

- Comportamento X
- Comportamento Y

O que estiver fora deste escopo nao deve ser implicitamente considerado parte da Feature.

---

## 5. Regras de Negocio

**RN-01**
Descricao da regra.

**RN-02**
Descricao da regra.

**RN-03**
Descricao da regra.

As regras devem ser independentes de implementacao sempre que possivel.

---

## 6. Criterios de Aceite

A Feature somente sera considerada concluida quando todos os criterios forem atendidos.

### CA-01 -- [Nome do criterio]

Dado que [estado inicial],

quando [acao/evento],

entao [resultado esperado].

### CA-02 -- [Nome do criterio]

Dado que [estado inicial],

quando [acao/evento],

entao [resultado esperado].

### CA-03 -- [Nome do criterio]

Dado que [estado inicial],

quando [acao/evento],

entao [resultado esperado].

---

## 7. Cenarios em Linguagem Natural

### Cenario 1 -- Fluxo principal

Dado que o sistema esta em [estado].

Quando o evento [X] ocorre.

Entao o sistema deve [Y].

E o estado resultante deve ser [Z].

### Cenario 2 -- Condicao alternativa

Dado que [estado]

Quando [acao]

Entao [comportamento esperado]

### Cenario 3 -- Condicao de erro

Dado que [estado invalido ou condicao excepcional]

Quando [acao]

Entao [o sistema deve reagir de determinada maneira]

E [o sistema nao deve produzir determinado efeito]

### Cenario 4 -- Recuperacao / Self-Healing (quando aplicavel)

Dado que [o sistema encontra uma condicao recuperavel]

Quando [o mecanismo de recuperacao e acionado]

Entao [o sistema deve se recuperar]

E [o comportamento normal deve ser restabelecido]

---

## 8. Gherkin

```gherkin
Feature: [Nome da Feature]

  Scenario: [Cenario principal]
    Given [estado inicial]
    When [acao]
    Then [resultado esperado]

  Scenario: [Condicao de erro]
    Given [estado invalido]
    When [acao]
    Then [o sistema nao deve produzir efeito indesejado]
```

---

## 9. Requisitos Nao Funcionais

### Performance

- Latencia maxima: [valor]
- Throughput minimo: [valor]
- Impacto maximo permitido no Core: [valor]

### Confiabilidade

- Comportamento esperado em caso de falha: [descricao]
- Estrategia de recuperacao: [descricao]

### Acessibilidade (quando aplicavel)

- [requisito]

### Compatibilidade

- [versoes/plataformas/jogos/dispositivos]

### Observabilidade

A Feature deve permitir identificar:

- [evento]
- [erro]
- [latencia]
- [estado]
- [metrica]

---

## 10. Dependencias

### Features

- [Feature dependente]

### Componentes

- [Componente]

### Dados

- [Fonte/modelo]

### Ambiente

- [Dependencia externa]

---

## 11. Contratos e Interfaces

### Entrada

Descrever eventos, comandos, dados ou sinais recebidos.

### Processamento

Descrever somente o comportamento necessario, sem detalhar implementacao.

### Saida

Descrever eventos, comandos, estado ou efeitos produzidos.

### Contratos

- [Contrato/API/IPC/JSON/Lua/etc.]

---

## 12. Impacto Arquitetural

**Componentes afetados:**

- [ ] Client
- [ ] Core
- [ ] Server
- [ ] Lua Bridge
- [ ] Track Mapping
- [ ] AI
- [ ] Storage

**Mudancas arquiteturais:**

Descrever somente mudancas relevantes para a arquitetura.
A implementacao detalhada deve permanecer no SDD/SDA.

---

## 13. Estrategia de Testes

### Testes Funcionais

- [cenario]
- [cenario]
- [cenario]

### Testes de Performance

- [teste]
- [metrica]
- [limite]

### Testes de Resiliencia

- [falha]
- [recuperacao]

### Testes de Contrato

- [contrato]

### Testes E2E

- [fluxo]

### Testes Deterministicos

Definir quais comportamentos devem produzir resultados deterministicos e reproduziveis.

---

## 14. Riscos

| ID   | Risco   | Probabilidade    | Impacto          | Mitigacao   |
|------|---------|------------------|------------------|-------------|
| R-01 | [risco] | Baixa/Media/Alta | Baixo/Medio/Alto | [mitigacao] |
| R-02 | [risco] | Baixa/Media/Alta | Baixo/Medio/Alto | [mitigacao] |

---

## 15. Decisoes e Trade-offs

### DEC-01 -- [Decisao]

**Decisao:** [decisao tomada]

**Motivacao:** [por que]

**Trade-off:** [o que ganhamos e o que sacrificamos]

---

## 16. Observabilidade e Diagnostico

### Logs

[Eventos relevantes que devem ser registrados.]

### Metricas

- [metrica]
- [metrica]

### Tracing (quando aplicavel)

[Quando aplicavel.]

### Diagnostico

Descrever como identificar uma falha da Feature em producao/runtime.

---

## 17. Seguranca e Isolamento (quando aplicavel)

- Validacao de entrada
- Isolamento entre componentes
- Controle de execucao
- Integridade dos dados
- Comportamento em caso de corrupcao
- Limites de recursos

---

## 18. Criterios de Pronto

A Feature pode ser considerada Done quando:

- [ ] Criterios de aceite atendidos
- [ ] Cenarios principais implementados
- [ ] Cenarios de erro implementados
- [ ] Testes deterministicos implementados
- [ ] Testes de performance executados
- [ ] Contratos validados
- [ ] Observabilidade implementada
- [ ] SDD atualizado
- [ ] SDA atualizado
- [ ] Gherkin atualizado
- [ ] Issues relacionadas concluidas
- [ ] Riscos conhecidos tratados ou explicitamente aceitos
- [ ] Validacao de Seguranca Anti-Ban (Ausencia de injeção direta) certificada

---

## 19. Issues Relacionadas

As Issues representam a decomposicao tatica da Feature.

- #000 -- Discovery e refinamento de planejamento
- #000 -- SDD e SDA
- #000 -- Especificacao Gherkin
- #000 -- [Implementacao]
- #000 -- Testes automatizados
- #000 -- Revisao documental

A Feature nao deve conter detalhes de implementacao que pertencam exclusivamente as Issues.

---

## 20. Resultado Esperado

Ao final da Feature, o sistema devera ser capaz de:

> [Descricao objetiva da capacidade entregue em uma ou duas frases.]

Essa frase deve ser suficiente para explicar o resultado da Feature sem entrar em detalhes de implementacao.
