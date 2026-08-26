# Mapa de Fronteiras dos Agentes da Fábrica e Personas do Produto

Fonte canônica desta doutrina, [specifications/SPEC-024-mapa-fronteiras-agentes.md](../specifications/SPEC-024-mapa-fronteiras-agentes.md). Todo `agent.md` da Fábrica e todo `SKILL.md` do Produto referencia este documento. Ver também [.agents/rules/fabrica-vs-produto.md](../.agents/rules/fabrica-vs-produto.md) pra doutrina de separação entre as duas camadas.

Nota de implementação, o texto original de SPEC-024 apontava as seções Personas do Produto e Skills Orquestradoras para um `implementation_plan.md` que não existe em lugar nenhum do repositório, confirmado por busca completa. As duas tabelas abaixo foram escritas direto contra o conteúdo real de `template/.claude/skills/` e `template/.claude/agents/`, não contra esse documento inexistente.

## Agentes da Fábrica

| Agente | Pode ler | Pode escrever | Pode executar | Proibido |
|---|---|---|---|---|
| squad-triagem | Mensagem do humano | Nada | Nada | Editar arquivo. Executar comando. Assumir persona. |
| squad-entrevistador | prompts/nova-squad.md, resposta do humano | intake_form.tmp (temporário) | scripts/intake_parser.py | Gerar squad_config.json manualmente. Rodar pipeline. |
| squad-montador | squad_run.json, pipeline_report.json | Nada (delega ao script) | scripts/squad_builder.py | Gerar cards. Fazer sync. Sugerir próximos passos. |
| squad-cards | Squad instanciada, catálogos | Nada (delega ao script) | scripts/squad_cards_generator.py | Fazer sync. Instanciar squad. |
| squad-reviewer-setup | reviewer_context.json, skills guardrails-backend-* | Nada (delega aos renderers) | Renderers de guardrail de review, via scripts/squad_reviewer_setup.py | Tocar ledger. Tocar board. Resolver conflito de advisor sozinho. |
| squad-qa-setup | qa_context.json, skills guardrails-qa-* | Nada (delega aos renderers) | Renderers de guardrail QA, via scripts/squad_qa_setup.py | Tocar ledger. Tocar board. Ler src/ do alvo. |

## Personas do Produto

| Persona | Papel | Ativação | Domínio próprio | Proibido |
|---|---|---|---|---|
| vic-biz | Analista de negócio, descoberta antes da feature existir, dono do BRD | `/vic-biz` ou menção direta | `.squad/planning/discovery/` | Decompor User Story. Tocar ROADMAP.md ou Issue. Escrever brd.json/brd.md a mão, sempre via scripts/brd_parser.py. |
| vic-pm | Staff Data Product Manager, dona do backlog, ROADMAP e Issues | `/vic-pm` ou menção direta | Planejamento e priorização | Escrever código de produção. Ativar por inferência de palavra-chave. |
| vic-solution-arch | Arquiteta de Soluções, desenho macro de sistema, arquitetura corporativa, C4 Model e integrações externas, antes do código existir | `/vic-solution-arch` ou menção direta | `.squad/planning/discovery/` (codona) | Escrever código de produção. Fiscalizar Catraca de Fase. Auditar revisão de PR. |
| vic-arch | Tech Lead e Arquiteto de Software, base de código, DoR/DoD técnico e fiscal das Catracas de Fase | `/vic-arch` ou menção direta | Decisão arquitetural de código | Implementar feature em `src/` no lugar de vic-dev. Desenhar C4 Model ou arquitetura corporativa no lugar de vic-solution-arch. |
| vic-dev | Engenheiro de software e de dados, implementa em `src/` com TDD | `/vic-dev` ou menção direta | `src/`, `tests/` | Pular TDD. Aprovar a própria revisão. |
| vic-reviewer | Lançadora, delega revisão de código ao agente isolado `agente-vic-reviewer` | `/vic-reviewer` ou menção direta | Revisão de código, grava linha proposta no ledger | Escrever código de produção. Revisar sem lançar o agente isolado. |
| vic-qa | Lançadora, delega validação black-box ao agente isolado `agente-vic-qa` | `/vic-qa` ou menção direta | QA, grava linha proposta no ledger | Ler `src/` da aplicação. |

Todas as sete personas, mesma regra em comum, nunca ativam por inferência de palavra-chave, sempre por invocação explícita do humano. `vic-solution-arch` adicionada por [SPEC-053](../specifications/SPEC-053-persona-solution-arch.md), corrigindo BUG-003, ver `docs/BUG_TRACKER.md`.

## Skills Orquestradoras

| Skill | Papel | Agente isolado que lança | Nunca |
|---|---|---|---|
| guardrails-setup | Orquestra a construção de guardrails de backend para o revisor | `agente-vic-reviewer-guardrails` | Adotar persona. Escrever guardrail de config a mão, sempre delega ao renderer da skill `guardrails-backend-*`. |
| vic-reviewer (lançadora) | Orquestra a revisão de código delegada | `agente-vic-reviewer` | Revisar código direto sem lançar o agente isolado. |
| vic-qa (lançadora) | Orquestra a validação black-box delegada | `agente-vic-qa` | Ler `src/` da aplicação, mesma proibição absoluta que `squad-qa-setup` tem na Fábrica. |

## Invariantes Transversais

1. Agente isolado nunca escreve no ledger. Ele propõe a linha no relatório final, a skill lançadora grava.
2. Nenhuma persona do produto roda na fábrica. Nenhum agente da fábrica assume persona do produto.
3. Comunicação entre agentes da fábrica é exclusivamente por arquivo JSON em disco, `squad_run.json`, `reviewer_context.json`, `qa_context.json`, `pipeline_report.json`, `cards_manifest.json`, `reviewer_report.json`, `qa_report.json`. Nunca por conversa direta entre agentes.
4. Comunicação entre personas do produto é exclusivamente por linhas no ledger, `LEDGER.jsonl`.
5. Board sync é utilitário, `board_sync.py`, nunca agente nem persona, sempre chamado à parte após aprovação humana.
6. Todo agente e toda persona declara no próprio `.md` a referência a este documento.

Justificativa do Invariante 5, registrada apos discovery completo e revisao adversarial de um desenho de automacao mais amplo terem rodado e sido descartados (ver [RADAR-IDEIAS-FUTURAS.md](../specifications/RADAR-IDEIAS-FUTURAS.md), Item 4). A regra nao existe so por garantia de humano na malha de decisao, existe tambem para evitar falhas de transicao em ecossistemas de board altamente customizados, Jira, GitHub Projects, Trello e afins variam livremente em coluna, campo obrigatorio e workflow proprio por cliente, e para garantir que apenas o humano gerencie o fluxo de valor de ponta a ponta.
