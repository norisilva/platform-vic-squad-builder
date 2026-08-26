# Vic Squad Builder

O `Vic Squad Builder` é um ecossistema de agentes de IA dividido em dois ecossistemas menores. O ecossistema Fábrica entrevista o time e monta squads agênticas especializadas, agentes determinísticos com responsabilidade única cada. O ecossistema Produto é a squad já montada em operação, agentes e skills dedicados às personas de produto, arquitetura, desenvolvimento, revisão de código e QA, cumprindo o dia a dia de trabalho dentro do repositório alvo. As duas camadas seguem o mesmo modelo ágil com humano no loop, aprovação de cards, decisão de board e resolução de conflito de advisor sempre ficam com o time, nunca automatizadas. Boas práticas de engenharia entram por guardrail determinístico, não por sugestão em prosa, TDD na persona de desenvolvimento, revisão de código mecânica com Checkstyle, PMD, SpotBugs e ArchUnit, teste de carga automatizado com k6. Compatível nativamente com **Claude Code** e **GitHub Copilot**.

Este repositório é a **única fonte de verdade** da doutrina de squads agênticas. Todo o conhecimento, regras, invariantes e desvios moram exclusivamente aqui (em `skills/`, `agent/`, `scripts/` e `template/`). Não há outro local de definição. O script de instalação adapta esses artefatos dinamicamente para o formato específico de cada cliente suportado.

**Vai usar o Vic Squad Builder no dia a dia, sem entrar no código?** Comece pelo [Guia do Usuário](docs/guia-do-usuario.html), o que o ecossistema entrega, sequência de uso por papel, cerimônias de planejamento e dúvidas frequentes, Jira, ambiente corporativo restrito, time em várias máquinas. Documentação técnica, arquitetura, fronteiras de agente, catracas de fase, fica indexada em [docs/](docs/README.md).

## Arquitetura

O sistema segue o princípio **LLM nas bordas, código determinístico no meio**, nas duas camadas que compõem o ecossistema. Diagrama completo da topologia e tabelas de fronteiras em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) e [docs/AGENT_BOUNDARIES.md](docs/AGENT_BOUNDARIES.md).

### Ecossistema Fábrica

A Fábrica que constrói a squad é fatiada em agentes com responsabilidade única, que se comunicam por artefatos em disco, nunca por conversa direta.

- **`squad-triagem`** é o dispatcher de entrada. Identifica o objetivo e roteia.
- **`squad-entrevistador`** conduz o levantamento e produz `squad_config.json` e `squad_run.json` validados. Aceita um formulário preenchido de `prompts/nova-squad.md` para acelerar.
- **`squad-montador`** roda `scripts/squad_builder.py`, valida, instância e instala hooks. Não escreve arquivos à mão, não gera cards, não fala com board.
- **`squad-cards`** roda `scripts/squad_cards_generator.py` depois que a squad já está montada, extrai guardrails dos catálogos e gera os cards iniciais para aprovação humana.
- **`squad-reviewer-setup`** roda `scripts/squad_reviewer_setup.py`, orquestra a montagem dos guardrails de code review, `spotbugs`, `checkstyle`, `pmd`, `archunit-*`, numa squad já instanciada.
- **`squad-qa-setup`** roda `scripts/squad_qa_setup.py`, orquestra a montagem do scaffolding de testes pesados de QA, `k6` hoje, numa squad já instanciada.

O miolo é código, não prompt. `scripts/squad_builder.py` encadeia validação de schema, instanciação do `template/`, instalação de hook e verificação. `scripts/squad_cards_generator.py` extrai guardrails por tipo de projeto e gera os cards. `scripts/squad_pipeline.py` continua existindo como wrapper de retrocompatibilidade, chama os dois em sequência e ainda cobre sync de board, mas os agentes novos chamam os scripts individuais direto. Todos com exit codes estritos e `pipeline_report.json`/`cards_manifest.json`/`reviewer_report.json`/`qa_report.json` como fonte de verdade. As skills `squad-troubleshoot`, `squad-validation` e `squad-preselecao` cobrem diagnóstico, auditoria e pré-seleção de advisors.

### Ecossistema Produto

A squad que a Fábrica constrói roda sob o mesmo princípio, ledger para trânsito entre personas, catracas de fase DoR/DoD e validador determinístico no lugar de disciplina em prosa. Esse ecossistema mora em `template/.claude/skills/`, é instanciado dentro do repositório alvo pelo `squad-montador` e cumpre o dia a dia de trabalho da squad. Toda persona ativa só por invocação explícita do humano, nunca por inferência de palavra chave.

- **`vic-pm`** é a Product Manager, dona do backlog, do ROADMAP e das Issues.
- **`vic-arch`** é a Tech Lead, fiscal das catracas de fase e das decisões arquiteturais.
- **`vic-dev`** implementa em `src/` e `tests/` sob TDD.
- **`vic-reviewer`** lança o agente isolado `agente-vic-reviewer` para revisão de código e propõe a linha do ledger.
- **`vic-qa`** lança o agente isolado `agente-vic-qa` para QA black box e propõe a linha do ledger.

Skills orquestradoras como `guardrails-setup` delegam a esses agentes isolados. Um agente isolado nunca escreve no ledger, só propõe a linha final no relatório, quem grava é a skill lançadora que o lançou.

## Invariantes e Desvios

A metodologia defendida pelo Vic Squad Builder baseia-se em:
- **6 Invariantes:** Regras de ouro que nunca devem ser quebradas (como handoffs exclusivos pelo ledger, isolamento de ferramentas por persona, etc).
- **10 Desvios (Anti-patterns):** Más práticas catalogadas e reconhecidas pelo Vic Squad Builder durante auditorias (como ativação por palavra-chave, regras em prosa sem validadores, nomes externos fixados no código, etc).
- **Validação Determinística:** O agente opera debaixo de um guarda-corpo estrito de schema. Antes de qualquer instanciação de arquivos na máquina, ele obrigatoriamente roda o validador do `squad_config.json` para auto-corrigir eventuais alucinações de formato ou chaves ausentes.

O Vic Squad Builder é capaz de ler repositórios, avaliar o nível de aderência à metodologia e propor ajustes.


## Como Testar, Usar, Atualizar e Desinstalar

O Vic Squad Builder opera em dois modos, e a diferença importa.

- **Modo projeto** (`--destino <repo>`): instala os agentes, as skills e o motor da pipeline (`.squad-consultor/`) dentro do repositório alvo. É o modo necessário para **montar uma squad nova**, porque a pipeline depende do motor no próprio repo.
- **Modo global** (`--global-install`): instala os agentes e as skills no perfil da máquina, disponíveis em qualquer projeto. Serve para as skills de **auditoria e diagnóstico**, que são auto-contidas. Para montar squad nova a partir do modo global, instale antes por projeto no repo alvo, o próprio agente avisa isso.

### Interface Gráfica Automática (Usuários Windows)
Se você deseja uma experiência visual e de fácil utilização (recomendado para PMs e Executivos), simplesmente dê um **duplo clique** no arquivo `iniciar_gui.bat`. Ele vai instalar o Python automaticamente (se você ainda não tiver) e abrirá o painel da aplicação web no seu navegador, permitindo fazer todas as operações com um clique.

### Instalar
Consulte `docs/INSTALACAO.md` para instalar o Vic Squad Builder no seu projeto local rodando o script:
```bash
python instalar.py --destino .
```

### Desinstalar
Para remover os arquivos do agente do seu repositório alvo, execute:
```bash
python instalar.py --uninstall --destino .
```

### Atualizar
Para atualizar as fontes do Vic Squad Builder a partir do repositório remoto do GitHub (usando o controle de versão `.version`), basta rodar:
```bash
python instalar.py --update
```
Você também pode customizar o repositório de onde a atualização é puxada, muito útil se você possuir um fork:
```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

O diretório `fixtures/` contém repositórios sintéticos configurados para exercitar as capacidades do Vic Squad Builder.
Para testar:
1. Navegue até um dos repositórios em `fixtures/` (ex: `squad-com-desvios` ou `squad-copilot`).
2. Execute sua IA no terminal e invoque a skill apropriada (ex: `squad-validation`).
3. O Vic Squad Builder deverá identificar os desvios plantados conforme documentado no README da respectiva fixture.

## Avaliações E2E (Harness Automatizado)

O harness em `evals/` está alinhado à topologia V5 e roda em duas fases. A fase de entrevista carrega o `squad-entrevistador`, um simulador responde por cenário, e o entrevistador gera os artefatos. A fase de pipeline instância a squad num sandbox e os verificadores auditam config, run_file e estrutura. Detalhes em `evals/README.md`.

Após grandes entregas ou mudanças nos prompts core, rode a bateria E2E para medir a assertividade por modelo. A fase de entrevista consome a API real, então valide primeiro sem cota a camada determinística:
```bash
python -m pytest tests/ evals/tests -q
```
Depois, o smoke com API de um cenário:
```bash
python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios feliz_defaults --runs 1
```

## License

Apache License 2.0 with a mandatory ethical and architectural rider. The complete licensing is composed of three documents at the root of this repository:

| Document | Purpose |
|---|---|
| [LICENSE](LICENSE) | Base Apache 2.0 license |
| [NOTICE](NOTICE) | Mandatory authorship and attribution notice |
| [ETHICAL_RIDER.txt](ETHICAL_RIDER.txt) | Social, ethical and architectural impact rider |

Artifacts generated inside the client's target repository are the property of the client. The generator engine VicEngine, the extension VicPilot and the base templates VicFramework remain the property of the author. Use of the system requires effective human oversight as described in the Rider.
