# Squad Agentic Builder

O `squad-agentic-builder` e um ecossistema de agentes de IA dividido em dois ecossistemas menores. O ecossistema Fabrica entrevista o time e monta squads agenticas especializadas, agentes deterministicos com responsabilidade unica cada. O ecossistema Produto e a squad ja montada em operacao, agentes e skills dedicados as personas de produto, arquitetura, desenvolvimento, revisao de codigo e QA, cumprindo o dia a dia de trabalho dentro do repositorio alvo. As duas camadas seguem o mesmo modelo agil com humano no loop, aprovacao de cards, decisao de board e resolucao de conflito de advisor sempre ficam com o time, nunca automatizadas. Boas praticas de engenharia entram por guardrail deterministico, nao por sugestao em prosa, TDD na persona de desenvolvimento, revisao de codigo mecanica com Checkstyle, PMD, SpotBugs e ArchUnit, teste de carga automatizado com k6. Compativel nativamente com **Claude Code** e **GitHub Copilot**.

Este repositorio e a **unica fonte de verdade** da doutrina de squads agenticas. Todo o conhecimento, regras, invariantes e desvios moram exclusivamente aqui (em `skills/`, `agent/`, `scripts/` e `template/`). Nao ha outro local de definicao. O script de instalacao adapta esses artefatos dinamicamente para o formato especifico de cada cliente suportado.

**Vai usar o squad-agentic-builder no dia a dia, sem entrar no codigo?** Comece pelo [Guia do Usuario](docs/guia-do-usuario.html), o que o ecossistema entrega, sequencia de uso por papel, cerimonias de planejamento e duvidas frequentes, Jira, ambiente corporativo restrito, time em varias maquinas. Documentacao tecnica, arquitetura, fronteiras de agente, catracas de fase, fica indexada em [docs/](docs/README.md).

## Arquitetura

O sistema segue o principio **LLM nas bordas, codigo deterministico no meio**, nas duas camadas que compoem o ecossistema. Diagrama completo da topologia e tabelas de fronteiras em [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) e [docs/AGENT_BOUNDARIES.md](docs/AGENT_BOUNDARIES.md).

### Ecossistema Fabrica

A Fabrica que constroi a squad e fatiada em agentes com responsabilidade unica, que se comunicam por artefatos em disco, nunca por conversa direta.

- **`squad-triagem`** e o dispatcher de entrada. Identifica o objetivo e roteia.
- **`squad-entrevistador`** conduz o levantamento e produz `squad_config.json` e `squad_run.json` validados. Aceita um formulario preenchido de `prompts/nova-squad.md` para acelerar.
- **`squad-montador`** roda `scripts/squad_builder.py`, valida, instancia e instala hooks. Nao escreve arquivos a mao, nao gera cards, nao fala com board.
- **`squad-cards`** roda `scripts/squad_cards_generator.py` depois que a squad ja esta montada, extrai guardrails dos catalogos e gera os cards iniciais para aprovacao humana.
- **`squad-reviewer-setup`** roda `scripts/squad_reviewer_setup.py`, orquestra a montagem dos guardrails de code review, `spotbugs`, `checkstyle`, `pmd`, `archunit-*`, numa squad ja instanciada.
- **`squad-qa-setup`** roda `scripts/squad_qa_setup.py`, orquestra a montagem do scaffolding de testes pesados de QA, `k6` hoje, numa squad ja instanciada.

O miolo e codigo, nao prompt. `scripts/squad_builder.py` encadeia validacao de schema, instanciacao do `template/`, instalacao de hook e verificacao. `scripts/squad_cards_generator.py` extrai guardrails por tipo de projeto e gera os cards. `scripts/squad_pipeline.py` continua existindo como wrapper de retrocompatibilidade, chama os dois em sequencia e ainda cobre sync de board, mas os agentes novos chamam os scripts individuais direto. Todos com exit codes estritos e `pipeline_report.json`/`cards_manifest.json`/`reviewer_report.json`/`qa_report.json` como fonte de verdade. As skills `squad-troubleshoot`, `squad-validation` e `squad-preselecao` cobrem diagnostico, auditoria e pre-selecao de advisors.

### Ecossistema Produto

A squad que a Fabrica constroi roda sob o mesmo principio, ledger para transito entre personas, catracas de fase DoR/DoD e validador deterministico no lugar de disciplina em prosa. Esse ecossistema mora em `template/.claude/skills/`, e instanciado dentro do repositorio alvo pelo `squad-montador` e cumpre o dia a dia de trabalho da squad. Toda persona ativa so por invocacao explicita do humano, nunca por inferencia de palavra chave.

- **`brad-pm`** e a Product Manager, dona do backlog, do ROADMAP e das Issues.
- **`brad-arch`** e a Tech Lead, fiscal das catracas de fase e das decisoes arquiteturais.
- **`brad-dev`** implementa em `src/` e `tests/` sob TDD.
- **`brad-reviewer`** lanca o agente isolado `agente-brad-reviewer` para revisao de codigo e propoe a linha do ledger.
- **`brad-qa`** lanca o agente isolado `agente-brad-qa` para QA black box e propoe a linha do ledger.

Skills orquestradoras como `guardrails-setup` delegam a esses agentes isolados. Um agente isolado nunca escreve no ledger, so propoe a linha final no relatorio, quem grava e a skill lancadora que o lancou.

## Invariantes e Desvios

A metodologia defendida pelo squad-agentic-builder baseia-se em:
- **6 Invariantes:** Regras de ouro que nunca devem ser quebradas (como handoffs exclusivos pelo ledger, isolamento de ferramentas por persona, etc).
- **10 Desvios (Anti-patterns):** Mas praticas catalogadas e reconhecidas pelo squad-agentic-builder durante auditorias (como ativacao por palavra-chave, regras em prosa sem validadores, nomes externos fixados no codigo, etc).
- **Validacao Deterministica:** O agente opera debaixo de um guarda-corpo estrito de schema. Antes de qualquer instanciacao de arquivos na maquina, ele obrigatoriamente roda o validador do `squad_config.json` para auto-corrigir eventuais alucinacoes de formato ou chaves ausentes.

O squad-agentic-builder e capaz de ler repositorios, avaliar o nivel de aderencia a metodologia e propor ajustes.


## Como Testar, Usar, Atualizar e Desinstalar

O squad-agentic-builder opera em dois modos, e a diferenca importa.

- **Modo projeto** (`--destino <repo>`): instala os agentes, as skills e o motor da pipeline (`.squad-consultor/`) dentro do repositorio alvo. E o modo necessario para **montar uma squad nova**, porque a pipeline depende do motor no proprio repo.
- **Modo global** (`--global-install`): instala os agentes e as skills no perfil da maquina, disponiveis em qualquer projeto. Serve para as skills de **auditoria e diagnostico**, que sao auto-contidas. Para montar squad nova a partir do modo global, instale antes por projeto no repo alvo, o proprio agente avisa isso.

### Interface Grafica Automatica (Usuarios Windows)
Se voce deseja uma experiencia visual e de facil utilizacao (recomendado para PMs e Executivos), simplesmente de um **duplo clique** no arquivo `iniciar_gui.bat`. Ele vai instalar o Python automaticamente (se voce ainda nao tiver) e abrira o painel da aplicacao web no seu navegador, permitindo fazer todas as operacoes com um clique.

### Instalar
Consulte `docs/INSTALACAO.md` para instalar o squad-agentic-builder no seu projeto local rodando o script:
```bash
python instalar.py --destino .
```

### Desinstalar
Para remover os arquivos do agente do seu repositorio alvo, execute:
```bash
python instalar.py --uninstall --destino .
```

### Atualizar
Para atualizar as fontes do squad-agentic-builder a partir do repositorio remoto do GitHub (usando o controle de versao `.version`), basta rodar:
```bash
python instalar.py --update
```
Voce tambem pode customizar o repositorio de onde a atualizacao e puxada, muito util se voce possuir um fork:
```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

O diretorio `fixtures/` contem repositorios sinteticos configurados para exercitar as capacidades do squad-agentic-builder.
Para testar:
1. Navegue ate um dos repositorios em `fixtures/` (ex: `squad-com-desvios` ou `squad-copilot`).
2. Execute sua IA no terminal e invoque a skill apropriada (ex: `squad-validation`).
3. O squad-agentic-builder devera identificar os desvios plantados conforme documentado no README da respectiva fixture.

## Avaliacoes E2E (Harness Automatizado)

O harness em `evals/` esta alinhado a topologia V5 e roda em duas fases. A fase de entrevista carrega o `squad-entrevistador`, um simulador responde por cenario, e o entrevistador gera os artefatos. A fase de pipeline instancia a squad num sandbox e os verificadores auditam config, run_file e estrutura. Detalhes em `evals/README.md`.

Apos grandes entregas ou mudancas nos prompts core, rode a bateria E2E para medir a assertividade por modelo. A fase de entrevista consome a API real, entao valide primeiro sem cota a camada deterministica:
```bash
python -m pytest tests/ evals/tests -q
```
Depois, o smoke com API de um cenario:
```bash
python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios feliz_defaults --runs 1
```
