# Vic Squad Builder

[Read in English](README.en.md)

**Uma fábrica que constrói squads agênticas, não um chat que dá conselho.**

> Mil anos atrás, sem satélite, sem mapa fixo, o navegador nórdico cruzava o Atlântico Norte guiado por estrela, corrente e instinto calibrado por travessia real. Hoje o oceano mudou de forma, dado distribuído no lugar de água aberta, arquitetura que muda sob os pés, prazo que não espera bonança. O Vic Squad Builder não promete piloto automático nem sorte. Promete instrumento de precisão, rota clara antes da partida, e uma tripulação especializada pronta antes da tempestade chegar.

- **Zero ativação por palavra chave.** Toda persona só age por invocação explícita do humano.
- **Handoff só pelo ledger.** Nunca conversa solta, nunca arquivo de fila improvisado.
- **Catraca de fase com DoR/DoD.** Nada avança sem critério de saída batido de verdade.
- **Guardrail determinístico.** Checkstyle, PMD, SpotBugs, ArchUnit e k6, não sugestão em prosa.

Compatível nativamente com **Claude Code** e **GitHub Copilot**.

[Comece Aqui](https://norisilva.github.io/squad-consultor/comece-aqui.html) ·
[Guia do Usuário](https://norisilva.github.io/squad-consultor/guia-do-usuario.html) ·
[Arquitetura](https://norisilva.github.io/squad-consultor/arquitetura.html) ·
[Fronteiras](https://norisilva.github.io/squad-consultor/fronteiras.html) ·
[Catracas de Fase](https://norisilva.github.io/squad-consultor/catracas.html) ·
[Instalação](https://norisilva.github.io/squad-consultor/instalacao.html)

## O que é

O `Vic Squad Builder` é um ecossistema de agentes de IA dividido em duas camadas. A **Fábrica** entrevista o time e monta squads agênticas especializadas, agentes determinísticos com responsabilidade única cada. O **Produto** é a squad já montada em operação, personas dedicadas a negócio, produto, arquitetura, desenvolvimento, revisão de código e QA, cumprindo o dia a dia de trabalho dentro do repositório alvo.

As duas camadas seguem o mesmo modelo ágil com humano no loop. Aprovação de card, decisão de board e resolução de conflito de advisor sempre ficam com o time, nunca automatizadas.

Este repositório é a **única fonte de verdade** da doutrina, `skills/`, `agent/`, `scripts/` e `template/`. O script de instalação adapta esses artefatos dinamicamente para o formato de cada cliente suportado. Documentação técnica completa, com diagrama de topologia e tabela de fronteira por agente, está indexada em [docs/](docs/README.md).

```mermaid
flowchart TD
    subgraph Fabrica["A Fabrica monta a squad"]
        direction LR
        TRI["squad-triagem"] --> ENT["squad-entrevistador"] --> MON["squad-montador"]
        MON --> CAR["squad-cards"]
        MON -.-> REVS["squad-reviewer-setup"]
        MON -.-> QAS["squad-qa-setup"]
    end

    subgraph Produto["Squad instanciada, dia a dia"]
        direction LR
        BIZ["vic-biz"] --> PM["vic-pm"] --> SOL["vic-solution-arch"] --> ARC["vic-arch"] --> DEV["vic-dev"]
        DEV --> REV["vic-reviewer"]
        DEV --> QA["vic-qa"]
    end

    MON ==instancia==> BIZ
```

### Ecossistema Fábrica

A Fábrica que constrói a squad é fatiada em agentes com responsabilidade única, que se comunicam por artefatos em disco, nunca por conversa direta.

- **`squad-triagem`** é o dispatcher de entrada. Identifica o objetivo e roteia.
- **`squad-entrevistador`** conduz o levantamento e produz `squad_config.json` e `squad_run.json` validados. Aceita um formulário preenchido de `prompts/nova-squad.md` para acelerar.
- **`squad-montador`** roda `scripts/squad_builder.py`, valida, instância e instala hooks. Não escreve arquivos à mão, não gera cards, não fala com board.
- **`squad-cards`** roda `scripts/squad_cards_generator.py` depois que a squad já está montada, extrai guardrails dos catálogos e gera os cards iniciais para aprovação humana.
- **`squad-reviewer-setup`** roda `scripts/squad_reviewer_setup.py`, orquestra a montagem dos guardrails de code review, `spotbugs`, `checkstyle`, `pmd`, `archunit-*`, numa squad já instanciada.
- **`squad-qa-setup`** roda `scripts/squad_qa_setup.py`, orquestra a montagem do scaffolding de testes pesados de QA, `k6` hoje, numa squad já instanciada.

O miolo é código, não prompt, exit code estrito e `pipeline_report.json`/`cards_manifest.json`/`reviewer_report.json`/`qa_report.json` como fonte de verdade em cada etapa. As skills `squad-troubleshoot`, `squad-validation` e `squad-preselecao` cobrem diagnóstico, auditoria e pré-seleção de advisors. Detalhe de script por agente em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Ecossistema Produto

A squad que a Fábrica constrói roda sob o mesmo princípio, ledger para trânsito entre personas, catracas de fase DoR/DoD e validador determinístico no lugar de disciplina em prosa. Esse ecossistema mora em `template/.claude/skills/`, é instanciado dentro do repositório alvo pelo `squad-montador` e cumpre o dia a dia de trabalho da squad. Toda persona ativa só por invocação explícita do humano, nunca por inferência de palavra chave.

- **`vic-biz`** é a analista de negócio, conduz a descoberta de negócio antes da feature existir e produz o BRD.
- **`vic-pm`** é a Product Manager, dona do backlog, do ROADMAP e das Issues.
- **`vic-solution-arch`** é a Arquiteta de Soluções, dona do desenho macro de sistemas, C4 Model e integrações externas.
- **`vic-arch`** é a Tech Lead, fiscal das catracas de fase e das decisões arquiteturais.
- **`vic-dev`** implementa em `src/` e `tests/` sob TDD.
- **`vic-reviewer`** lança o agente isolado `agente-vic-reviewer` para revisão de código e propõe a linha do ledger.
- **`vic-qa`** lança o agente isolado `agente-vic-qa` para QA black box e propõe a linha do ledger.

Skills orquestradoras como `guardrails-setup` delegam a esses agentes isolados. Um agente isolado nunca escreve no ledger, só propõe a linha final no relatório, quem grava é a skill lançadora que o lançou. Tabela completa de pode ler, pode escrever, pode executar e proibido por persona em [docs/AGENT_BOUNDARIES.md](docs/AGENT_BOUNDARIES.md).

## Metodologia

Handoff exclusivo pelo ledger, isolamento de ferramenta por persona, catraca de fase com critério de saída explícito, zero ativação por palavra chave. Seis invariantes, dez desvios catalogados, validação determinística de schema antes de qualquer instanciação em disco. Critério completo, com o gabarito de auditoria manual, em [docs/PHASE_GATES.md](docs/PHASE_GATES.md) e na skill `squad-validation`.

## Como começar

Dois modos de instalação, a diferença importa.

- **Modo projeto**, `--destino <repo>`, instala agentes, skills e o motor da pipeline dentro do repositório alvo. Necessário pra **montar uma squad nova**.
- **Modo global**, `--global-install`, instala agentes e skills no perfil da máquina, pras skills de auditoria e diagnóstico, auto-contidas.

```bash
python instalar.py --destino .
```

Windows sem terminal, duplo clique em `iniciar_gui.bat` abre o painel visual no navegador. Passo a passo completo, atualização e desinstalação, em [Instalação](https://norisilva.github.io/squad-consultor/instalacao.html) ou [docs/INSTALACAO.md](docs/INSTALACAO.md).

O diretório `fixtures/` contém repositórios sintéticos pra exercitar as capacidades do Vic Squad Builder, desvio plantado e squad saudável lado a lado, documentado no README de cada fixture.

## Testes e avaliações

```bash
python -m pytest tests/ -q
```

Harness de avaliação E2E por modelo, duas fases, entrevista e pipeline, em `evals/`. Consome API real, então valide a camada determinística primeiro. Detalhe completo em [evals/README.md](evals/README.md).

## Licença

Apache License 2.0. Ver [LICENSE](LICENSE) e [NOTICE](NOTICE) pra detalhe.
