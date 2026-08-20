# Arquitetura da Fabrica

`squad-agentic-builder` e um ecossistema de agentes que constroi squads agenticas especializadas, nao um agente unico dando conselho. A Fabrica, descrita aqui, e a camada que constroi. A squad que ela produz roda sob metodologia agil com humano no loop, decisao de aprovacao, board e advisor sempre com o time, e enforca praticas de engenharia por guardrail deterministico, TDD, revisao de codigo mecanica, teste automatizado, nunca por sugestao em prosa.

Fonte canonica desta doutrina, [specifications/SPEC-023-documentacao-consolidada.md](../specifications/SPEC-023-documentacao-consolidada.md). Tabelas detalhadas de fronteiras, pode ler/escrever/executar/proibido por agente e por persona, moram em [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md), este documento nao duplica, so referencia, pra evitar as duas fontes saindo do sincronismo.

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
        BIZ[brad-biz] -->|brd.json| PM[brad-pm]
        PM --> ARCH[brad-arch]
        ARCH --> DEV[brad-dev]
        DEV --> REV[brad-reviewer]
        DEV --> QA[brad-qa]
    end
    Fabrica -->|instanciacao| Produto
```

A Fabrica constroi squads, a Produto opera dentro de uma squad ja construida. Nenhum agente da Fabrica roda dentro de uma squad instanciada, nenhuma persona do Produto roda no repositorio `squad-agentic-builder`. Doutrina completa em [.agents/rules/fabrica-vs-produto.md](../.agents/rules/fabrica-vs-produto.md).

## Agentes da Fabrica, Entrada, Saida e Script Delegado

| Agente | Entrada | Saida | Script delegado |
|---|---|---|---|
| squad-triagem | Mensagem do humano | Roteamento pra outro agente ou skill | Nenhum, so leitura |
| squad-entrevistador | `prompts/nova-squad.md` preenchido ou entrevista conversacional | `squad_config.json`, `squad_run.json` | `scripts/intake_parser.py` |
| squad-montador | `squad_run.json` | Squad instanciada no disco, `pipeline_report.json` | `scripts/squad_builder.py` |
| squad-cards | Squad ja instanciada, catalogos de guardrail | `cards_manifest.json` | `scripts/squad_cards_generator.py` |
| squad-reviewer-setup | `reviewer_context.json` | `reviewer_report.json`, artefatos de guardrail de review na squad alvo | `scripts/squad_reviewer_setup.py` |
| squad-qa-setup | `qa_context.json` | `qa_report.json`, artefatos de guardrail de QA na squad alvo | `scripts/squad_qa_setup.py` |

Detalhe de pode ler/escrever/executar/proibido por agente, [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md#agentes-da-fabrica).

## Personas do Produto, Dominio e Proibicoes

| Persona | Dominio exclusivo | Proibicao central |
|---|---|---|
| brad-biz | `.squad/planning/discovery/`, BRD | Decompor User Story, tocar ROADMAP.md ou Issue |
| brad-pm | Backlog, ROADMAP, Issues | Escrever codigo de producao |
| brad-arch | Decisao arquitetural, Catracas de Fase | Implementar feature em `src/` no lugar de brad-dev |
| brad-dev | `src/`, `tests/`, TDD | Pular TDD |
| brad-reviewer | Revisao de codigo, delega ao agente isolado `agente-brad-reviewer` | Escrever codigo de producao |
| brad-qa | QA black-box, delega ao agente isolado `agente-brad-qa` | Ler `src/` da aplicacao |

Detalhe completo, [docs/AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md#personas-do-produto).

## Invariantes Transversais

1. Agente isolado nunca escreve no ledger.
2. Nenhuma persona do produto roda na fabrica.
3. Comunicacao entre agentes da fabrica e exclusivamente por arquivo JSON em disco.
4. Comunicacao entre personas do produto e exclusivamente por linhas no ledger.
5. Board sync e utilitario, nao agente nem persona.
6. Todo agente e toda persona declara no proprio `.md` a referencia ao mapa de fronteiras.

## Protocolo de Comunicacao

Duas camadas, dois protocolos de transito, nunca misturados, invariantes 3 e 4 acima.

**Dentro da Fabrica**, artefato em disco, nunca conversa direta entre agentes. `squad-entrevistador` grava `squad_config.json` e `squad_run.json`, `squad-montador` le esses dois, nunca recebe contexto por mensagem. Mesmo padrao pra `reviewer_context.json`/`reviewer_report.json` e `qa_context.json`/`qa_report.json`. Cada agente sai do processo assim que grava seu artefato, o proximo agente so comeca quando o humano o invoca, nunca ha encadeamento automatico de agente pra agente.

**Dentro de uma squad instanciada, camada Produto**, linha no ledger, `LEDGER.jsonl`. Handoff entre personas, brad-dev pra brad-reviewer por exemplo, e sempre uma linha nova, nunca mensagem direta nem arquivo de fila solto. Agente isolado, como `agente-brad-reviewer`, nunca escreve essa linha, so propoe no relatorio final, a skill lancadora, `brad-reviewer`, grava.

**Entre as duas camadas**, so instanciacao, unidirecional. A Fabrica escreve a squad inicial no disco, `squad-montador`, e depois disso nunca mais toca esse repositorio, toda operacao continua e da propria squad, camada Produto, sem volta pra Fabrica exceto quando o humano decide rodar `squad-reviewer-setup` ou `squad-qa-setup` de novo pra reforcar guardrails.
