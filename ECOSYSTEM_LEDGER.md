# Ecosystem Ledger

Formato: [data] | [tipo] | [entidade] | [spec_ref] | [descricao]

Tipos usados hoje, `SPEC_CORRIGIDA`, `RISCO_ACEITO`, `AGENTE_CRIADO`,
`AGENTE_RENOMEADO`, `PRODUTO_RENOMEADO`, `SCRIPT_CRIADO`, `SKILL_CRIADA`. Uma SPEC que entrega
um agente, script ou skill nomeado ganha o tipo mais especifico em vez
de um `SPEC_CORRIGIDA` generico, mesmo padrao do exemplo original desta
SPEC, `AGENTE_CRIADO | squad-montador | SPEC-010`, nao duas linhas
redundantes pra mesma entrega. SPEC que so refina uma entrega ja
registrada por outra SPEC do mesmo agente, sem criar entidade nova, usa
`SPEC_CORRIGIDA`.

2026-08-18 | SPEC_CORRIGIDA | SPEC-001 | - | Tokenizer de comentarios corrompendo checagem apos text block, corrigido
2026-08-18 | SPEC_CORRIGIDA | SPEC-002 | - | Protocolo de consulta ao ADVISORS.yaml e resolucao de conflito definidos
2026-08-18 | SPEC_CORRIGIDA | SPEC-003 | - | Guardrail SpotBugs, caminho de config e regra de severidade corrigidos
2026-08-18 | SPEC_CORRIGIDA | SPEC-004 | - | Hook de git nativo passou a existir de verdade, estagio install_hook criado em squad_pipeline.py
2026-08-18 | SPEC_CORRIGIDA | SPEC-005 | - | Catalogo ArchUnit orfao, referencia corrigida pra skill que de fato existe
2026-08-18 | SPEC_CORRIGIDA | SPEC-006 | - | SKILL.md do PMD, contradicao sobre regra removida do PMD 7 corrigida
2026-08-18 | RISCO_ACEITO | SPEC-007 | - | maven-pmd-plugin resolvendo motor PMD 6 contra Java 21+, fix real documentado, versao anterior mantida por decisao explicita do usuario
2026-08-18 | AGENTE_CRIADO | squad-montador | SPEC-010 | Primeiro agente da decomposicao do squad-operador, Fase 1
2026-08-19 | AGENTE_CRIADO | squad-cards | SPEC-011 | Extracao de guardrails e geracao de cards, segundo agente da decomposicao
2026-08-19 | SCRIPT_CRIADO | squad_builder.py e squad_cards_generator.py | SPEC-012 | squad_pipeline.py decomposto, squad_pipeline.py vira wrapper de retrocompatibilidade
2026-08-19 | AGENTE_RENOMEADO | squad-triagem | SPEC-013 | squad-consultor renomeado para squad-triagem, dispatcher de entrada da Fabrica
2026-08-19 | AGENTE_CRIADO | squad-reviewer-setup | SPEC-014 | Orquestrador deterministico de guardrails de review, contrato reviewer_context.json/reviewer_report.json
2026-08-19 | SPEC_CORRIGIDA | SPEC-015 | - | Logica de montagem de guardrails de review extraida para a Fabrica, skills guardrails-backend-* inalteradas
2026-08-19 | SPEC_CORRIGIDA | SPEC-016 | - | Protocolo de invocacao do squad-reviewer-setup e prompts/setup-reviewer.md publicados
2026-08-19 | AGENTE_CRIADO | squad-qa-setup | SPEC-017 | Orquestrador deterministico de guardrails de QA, contrato qa_context.json/qa_report.json
2026-08-19 | SPEC_CORRIGIDA | SPEC-018 | - | CATALOGO_GUARDRAILS_QA.yaml publicado, parser dedicado scripts/qa_guardrails_catalog.py criado
2026-08-19 | SCRIPT_CRIADO | qa_context_validator.py | SPEC-019 | Schemas qa_context.json e qa_report.json publicados e validados
2026-08-19 | SKILL_CRIADA | guardrails-qa-k6 | SPEC-020 | Primeira skill de QA concreta, teste de carga k6, wireada em squad_qa_setup.py
2026-08-19 | SPEC_CORRIGIDA | SPEC-025 | - | squad_builder.py herdando o resolvedor de hooks de squad_pipeline.py, dois testes de regressao dedicados
2026-08-19 | SCRIPT_CRIADO | ecosystem_ledger_validator.py | SPEC-021 | Este arquivo, ECOSYSTEM_LEDGER.md, criado com historico retroativo
2026-08-19 | SCRIPT_CRIADO | phase_gate_validator.py | SPEC-022 | Catracas de fase publicadas em docs/PHASE_GATES.md, quatro catracas abertas pelos criterios automaticos
2026-08-19 | SPEC_CORRIGIDA | SPEC-023 | - | docs/ARCHITECTURE.md publicado, README.md secao de arquitetura atualizada pros seis agentes
2026-08-19 | SPEC_CORRIGIDA | SPEC-024 | - | docs/AGENT_BOUNDARIES.md publicado, os seis agentes da Fabrica citam o documento
2026-08-19 | SPEC_CORRIGIDA | SPEC-026 | - | Referencias orfas a squad-operador eliminadas em cinco arquivos vivos, .agents/rules/fabrica-vs-produto.md reescrito
2026-08-19 | SPEC_CORRIGIDA | SPEC-027 | - | instalar.py converte infer para disable-model-invocation e formata tools sem colchetes pro cliente Claude
2026-08-19 | SPEC_CORRIGIDA | SPEC-028 | - | nomenclatura e comentarios adicionados ao RENDERERS de squad_reviewer_setup.py, achado de auditoria ceptica pos SPEC-027
2026-08-19 | PRODUTO_RENOMEADO | squad-agentic-builder | - | squad-consultor renomeado para squad-agentic-builder, nome do produto e do repositorio, decisao explicita do usuario, README.md, guia-do-usuario.html e demais docs vivas atualizados, especificacoes em specifications/ e fixtures em fixtures/ ficam intocadas por serem registro historico, ENGINE_DIR e o remote do GitHub tambem ficam intocados por decisao explicita de escopo
2026-08-19 | SKILL_CRIADA | vic-biz | SPEC-029 | Primeira persona de descoberta de negocio, formulario BRD deterministico, parser proprio, schema publicado, dominio .squad/planning/discovery/
2026-08-19 | AGENTE_RENOMEADO | vic-pm, vic-arch, vic-dev, vic-reviewer, vic-qa, vic-biz | - | As seis personas de produto trocaram o prefixo brad para vic em toda instancia, pasta de skill, arquivo de agente isolado, prosa de documentacao e constante em codigo PERSONAS_DELEGADAS de squad_validator.py, decisao explicita do usuario por risco de marca registrada de "Brad" ao publicar o repositorio como codigo aberto. Vic deriva de Vika, turno e esforco cooperativo em equipe. specifications/ fica intocada por ser registro historico, mesma logica ja usada pra squad-operador em SPEC-026. fixtures/ conferida e nao tinha nenhum Brad plantado, os hits eram falso positivo da palavra quebrada. Detalhe completo em TEMPLATE_REFACTOR_CONTEXT.md.
2026-08-19 | SCRIPT_CRIADO | processo_parser.py e render_bpmn_mermaid.py | SPEC-030 | Estagio 2 de vic-biz, modelagem de processo BRE/BPMN, dependencia dura do brd.json do Estagio 1, integridade de grafo, passo orfao, raia inexistente e id duplicado viram PENDENTE, ciclo aceito por decisao explicita, renderer nunca recursivo. Os cinco itens do checklist de hardening da propria SPEC tratados de proposito desde a primeira versao, nenhum deferido. Suite subiu de 205 para 223 testes.
