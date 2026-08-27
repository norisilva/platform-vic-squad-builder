# Vic Squad Builder

[Leia em Português](README.md)

**A factory that builds agentic squads, not a chat that gives advice.**

> A thousand years ago, with no satellite, no fixed map, the Norse navigator crossed the North Atlantic guided by star, current, and instinct calibrated by real crossing. Today the ocean changed shape, distributed data in place of open water, architecture shifting underfoot, deadlines that never wait for calm weather. Vic Squad Builder promises no autopilot and no luck. It promises a precision instrument, a clear route before departure, and a specialized crew ready before the storm hits.

- **Zero keyword activation.** Every persona only acts on explicit human invocation.
- **Handoff only through the ledger.** Never loose chat, never an improvised queue file.
- **Phase gate with DoR and DoD.** Nothing moves forward without a real, checked exit criterion.
- **Deterministic guardrail.** Checkstyle, PMD, SpotBugs, ArchUnit, and k6, not prose suggestion.

Natively compatible with **Claude Code** and **GitHub Copilot**.

[Comece Aqui](https://norisilva.github.io/squad-consultor/comece-aqui.html) ·
[Guia do Usuário](https://norisilva.github.io/squad-consultor/guia-do-usuario.html) ·
[Arquitetura](https://norisilva.github.io/squad-consultor/arquitetura.html) ·
[Fronteiras](https://norisilva.github.io/squad-consultor/fronteiras.html) ·
[Catracas de Fase](https://norisilva.github.io/squad-consultor/catracas.html) ·
[Instalação](https://norisilva.github.io/squad-consultor/instalacao.html)

The deep documentation linked above is still Portuguese only. This README is the first page translated, more to follow.

## What it is

`Vic Squad Builder` is an AI agent ecosystem split into two layers. The **Factory** interviews the team and assembles specialized agentic squads, deterministic agents with a single responsibility each. The **Product** is the squad already assembled and running, personas dedicated to business, product, architecture, development, code review, and QA, handling the day to day work inside the target repository.

Both layers follow the same agile model with a human in the loop. Card approval, board decisions, and advisor conflict resolution always stay with the team, never automated.

This repository is the **single source of truth** for the doctrine, `skills/`, `agent/`, `scripts/`, and `template/`. The install script adapts these artifacts dynamically to the format of each supported client. Full technical documentation, with a topology diagram and a per agent boundary table, is indexed at [docs/](docs/README.md), Portuguese only for now.

```mermaid
flowchart TD
    subgraph Fabrica["The Factory assembles the squad"]
        direction LR
        TRI["squad-triagem"] --> ENT["squad-entrevistador"] --> MON["squad-montador"]
        MON --> CAR["squad-cards"]
        MON -.-> REVS["squad-reviewer-setup"]
        MON -.-> QAS["squad-qa-setup"]
    end

    subgraph Produto["Instantiated squad, day to day"]
        direction LR
        BIZ["vic-biz"] --> PM["vic-pm"] --> SOL["vic-solution-arch"] --> ARC["vic-arch"] --> DEV["vic-dev"]
        DEV --> REV["vic-reviewer"]
        DEV --> QA["vic-qa"]
    end

    MON ==instantiates==> BIZ
```

### Factory Ecosystem

The Factory that builds the squad is sliced into single responsibility agents that communicate through artifacts on disk, never through direct conversation.

- **`squad-triagem`** is the entry dispatcher. Identifies the goal and routes it.
- **`squad-entrevistador`** conducts the discovery interview and produces validated `squad_config.json` and `squad_run.json`. Accepts a filled out form from `prompts/nova-squad.md` to speed things up.
- **`squad-montador`** runs `scripts/squad_builder.py`, validates, instantiates, and installs hooks. Never writes files by hand, never generates cards, never talks to the board.
- **`squad-cards`** runs `scripts/squad_cards_generator.py` after the squad is already assembled, extracts guardrails from the catalogs and generates the initial cards for human approval.
- **`squad-reviewer-setup`** runs `scripts/squad_reviewer_setup.py`, orchestrates assembling the code review guardrails, `spotbugs`, `checkstyle`, `pmd`, `archunit-*`, on an already instantiated squad.
- **`squad-qa-setup`** runs `scripts/squad_qa_setup.py`, orchestrates assembling the heavy QA test scaffolding, `k6` today, on an already instantiated squad.

The core is code, not prompt, strict exit codes and `pipeline_report.json`, `cards_manifest.json`, `reviewer_report.json`, and `qa_report.json` as the source of truth at every step. The `squad-troubleshoot`, `squad-validation`, and `squad-preselecao` skills cover diagnosis, audit, and advisor pre selection. Per agent script detail in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), Portuguese only for now.

### Product Ecosystem

The squad that the Factory builds runs on the same principle, ledger for transit between personas, DoR and DoD phase gates, and a deterministic validator instead of prose discipline. This ecosystem lives in `template/.claude/skills/`, gets instantiated inside the target repository by `squad-montador`, and handles the squad's day to day work. Every persona activates only on explicit human invocation, never on keyword inference.

- **`vic-biz`** is the business analyst, runs discovery before the feature exists and produces the BRD.
- **`vic-pm`** is the Product Manager, owner of the backlog, the ROADMAP, and the Issues.
- **`vic-solution-arch`** is the Solutions Architect, owner of macro system design, C4 Model, and external integrations.
- **`vic-arch`** is the Tech Lead, enforcer of the phase gates and the architectural decisions.
- **`vic-dev`** implements in `src/` and `tests/` under TDD.
- **`vic-reviewer`** launches the isolated agent `agente-vic-reviewer` for code review and proposes the ledger line.
- **`vic-qa`** launches the isolated agent `agente-vic-qa` for black box QA and proposes the ledger line.

Orchestrating skills like `guardrails-setup` delegate to these isolated agents. An isolated agent never writes to the ledger, it only proposes the final line in its report, the skill that launched it is the one that records it. Full table of can read, can write, can execute, and forbidden, per persona, in [docs/AGENT_BOUNDARIES.md](docs/AGENT_BOUNDARIES.md), Portuguese only for now.

## Methodology

Exclusive handoff through the ledger, tool isolation per persona, phase gate with an explicit exit criterion, zero keyword activation. Six invariants, ten cataloged anti patterns, deterministic schema validation before any instantiation on disk. Full criteria, with the manual audit checklist, in [docs/PHASE_GATES.md](docs/PHASE_GATES.md), Portuguese only for now, and in the `squad-validation` skill.

## Getting started

Two install modes, the difference matters.

- **Project mode**, `--destino <repo>`, installs agents, skills, and the pipeline engine inside the target repository. Required to **assemble a new squad**.
- **Global mode**, `--global-install`, installs agents and skills in the machine profile, for the self contained audit and diagnosis skills.

```bash
python instalar.py --destino .
```

Windows without a terminal, double click `iniciar_gui.bat` to open the visual panel in the browser. Full step by step, update, and uninstall, in [Instalação](https://norisilva.github.io/squad-consultor/instalacao.html) or [docs/INSTALACAO.md](docs/INSTALACAO.md), Portuguese only for now.

The `fixtures/` directory holds synthetic repositories to exercise Vic Squad Builder's capabilities, planted anti pattern and healthy squad side by side, documented in each fixture's own README.

## Tests and evaluations

```bash
python -m pytest tests/ -q
```

Per model E2E evaluation harness, two phases, interview and pipeline, in `evals/`. It consumes real API calls, so validate the deterministic layer first. Full detail in [evals/README.md](evals/README.md), Portuguese only for now.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE) for detail.
