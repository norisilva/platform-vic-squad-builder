# Arquitetura da Fábrica

`Vic Squad Builder` é um ecossistema de agentes que constrói squads agênticas especializadas, não um agente único dando conselho. A Fábrica, descrita aqui, é a camada que constrói. A squad que ela produz roda sob metodologia ágil com humano no loop, decisão de aprovação, board e advisor sempre com o time, e enforça práticas de engenharia por guardrail determinístico, TDD, revisão de código mecânica, teste automatizado, nunca por sugestão em prosa.

Fonte canônica desta doutrina, [specifications/SPEC-023-documentacao-consolidada.md](../specifications/SPEC-023-documentacao-consolidada.md). Tabelas detalhadas de fronteiras, pode ler/escrever/executar/proibido por agente e por persona, moram em [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md), este documento não duplica, só referencia, pra evitar as duas fontes saindo do sincronismo.

## Topologia

```mermaid
graph TD
    subgraph Fabrica["Camada Fabrica (agent/ + scripts/)"]
        T[squad-triagem] --> E[squad-entrevistador]
        T --> M[squad-montador]
        T --> C[squad-cards]
        T --> RS[squad-reviewer-setup]
        T --> QS[squad-qa-setup]
        E -->|squad_config.json + squad_run.json| M
        M -->|squad instanciada + pipeline_report.json| C
        RS -->|reviewer_report.json| T
        QS -->|qa_report.json| T
    end
    subgraph Produto["Camada Produto (template/.claude/skills/)"]
        BIZ[vic-biz] -->|brd.json| PM[vic-pm]
        PM --> ARCH[vic-arch]
        ARCH --> DEV[vic-dev]
        DEV --> REV[vic-reviewer]
        DEV --> QA[vic-qa]
    end
    Fabrica -->|instanciacao| Produto
```

A Fábrica constrói squads, a Produto opera dentro de uma squad já construída. Nenhum agente da Fábrica roda dentro de uma squad instanciada, nenhuma persona do Produto roda no repositório `Vic Squad Builder`. Doutrina completa em [.agents/rules/fabrica-vs-produto.md](../.agents/rules/fabrica-vs-produto.md).

## Agentes da Fábrica, Entrada, Saída e Script Delegado

| Agente | Entrada | Saída | Script delegado |
|---|---|---|---|
| squad-triagem | Mensagem do humano | Roteamento pra outro agente ou skill | Nenhum, só leitura |
| squad-entrevistador | `prompts/nova-squad.md` preenchido ou entrevista conversacional | `squad_config.json`, `squad_run.json` | `scripts/intake_parser.py` |
| squad-montador | `squad_run.json` | Squad instanciada no disco, `pipeline_report.json` | `scripts/squad_builder.py` |
| squad-cards | Squad já instanciada, catálogos de guardrail | `cards_manifest.json` | `scripts/squad_cards_generator.py` |
| squad-reviewer-setup | `reviewer_context.json` | `reviewer_report.json`, artefatos de guardrail de review na squad alvo | `scripts/squad_reviewer_setup.py` |
| squad-qa-setup | `qa_context.json` | `qa_report.json`, artefatos de guardrail de QA na squad alvo | `scripts/squad_qa_setup.py` |

Detalhe de pode ler/escrever/executar/proibido por agente, [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md#agentes-da-fabrica).

## Personas do Produto, Domínio e Proibições

| Persona | Domínio exclusivo | Proibição central |
|---|---|---|
| vic-biz | `.squad/planning/discovery/`, BRD | Decompor User Story, tocar ROADMAP.md ou Issue |
| vic-pm | Backlog, ROADMAP, Issues | Escrever código de produção |
| vic-arch | Decisão arquitetural, Catracas de Fase | Implementar feature em `src/` no lugar de vic-dev |
| vic-dev | `src/`, `tests/`, TDD | Pular TDD |
| vic-reviewer | Revisão de código, delega ao agente isolado `agente-vic-reviewer` | Escrever código de produção |
| vic-qa | QA black-box, delega ao agente isolado `agente-vic-qa` | Ler `src/` da aplicação |

Detalhe completo, [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md#personas-do-produto).

## Invariantes Transversais

1. Agente isolado nunca escreve no ledger.
2. Nenhuma persona do produto roda na fábrica.
3. Comunicação entre agentes da fábrica é exclusivamente por arquivo JSON em disco.
4. Comunicação entre personas do produto é exclusivamente por linhas no ledger.
5. Board sync é utilitário, não agente nem persona.
6. Todo agente e toda persona declara no próprio `.md` a referência ao mapa de fronteiras.

## Protocolo de Comunicação

Duas camadas, dois protocolos de trânsito, nunca misturados, invariantes 3 e 4 acima.

**Dentro da Fábrica**, artefato em disco, nunca conversa direta entre agentes. `squad-entrevistador` grava `squad_config.json` e `squad_run.json`, `squad-montador` lê esses dois, nunca recebe contexto por mensagem. Mesmo padrão pra `reviewer_context.json`/`reviewer_report.json` e `qa_context.json`/`qa_report.json`. Cada agente sai do processo assim que grava seu artefato, o próximo agente só começa quando o humano o invoca, nunca há encadeamento automático de agente pra agente.

**Dentro de uma squad instanciada, camada Produto**, linha no ledger, `LEDGER.jsonl`. Handoff entre personas, vic-dev pra vic-reviewer por exemplo, é sempre uma linha nova, nunca mensagem direta nem arquivo de fila solto. Agente isolado, como `agente-vic-reviewer`, nunca escreve essa linha, só propõe no relatório final, a skill lançadora, `vic-reviewer`, grava.

**Entre as duas camadas**, só instanciação, unidirecional. A Fábrica escreve a squad inicial no disco, `squad-montador`, e depois disso nunca mais toca esse repositório, toda operação continua é da própria squad, camada Produto, sem volta pra Fábrica exceto quando o humano decide rodar `squad-reviewer-setup` ou `squad-qa-setup` de novo pra reforçar guardrails.
