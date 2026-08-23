---
description: Regra arquitetural fundamental sobre a separacao entre camada fabrica e camada produto no ecossistema squad-agentic-builder.
globs: ["**/*"]
---

# Separacao Fabrica vs Produto

O ecossistema squad-agentic-builder tem DUAS camadas completamente distintas. Confundir uma com a outra e erro grave.

## Camada Fabrica (agent/ na raiz)

Agentes que CONSTROEM squads. Vivem em `agent/` na raiz do repositorio `squad-agentic-builder`.
Scripts deterministicos em `scripts/`. Nunca rodam dentro de uma squad instanciada.

Agentes atuais:
- `squad-triagem` -- dispatcher de entrada (renomeado de `squad-consultor`, SPEC-013, produto renomeado depois para `squad-agentic-builder`)
- `squad-entrevistador` -- coleta de requisitos, produz squad_config.json e squad_run.json
- `squad-montador` -- constroi a squad no disco, roda `squad_builder.py`, validate/instantiate/install_hook/verify
- `squad-cards` -- extrai guardrails e gera os cards iniciais, roda `squad_cards_generator.py`
- `squad-reviewer-setup` -- orquestra a montagem de guardrails de review numa squad ja instanciada
- `squad-qa-setup` -- orquestra a montagem de scaffolding de testes pesados de QA numa squad ja instanciada

`squad-operador` nao existe mais como conceito nem como arquivo, foi decomposto em `squad-montador` e `squad-cards`, Fase 1. Referencia historica correta em SPECs anteriores a decomposicao, referencia viva fora de `specifications/` e drift, SPEC-026.

Agentes planejados:
- Nenhum no momento, Fase 1 a 3 do roadmap ja entregues. Ver `specifications/README.md` para Fase 4 em diante.

## Camada Produto (template/.claude/skills/)

Personas e skills que operam DENTRO de uma squad ja instanciada. Vivem em `template/.claude/skills/`.
Sao copiadas para a squad alvo pelo instantiator. Nunca rodam no repositorio do squad-agentic-builder.

Personas: vic-biz, vic-pm, vic-arch, vic-dev, vic-reviewer, vic-qa. Prefixo anterior era `brad`, trocado em 2026-08-19 por risco de marca registrada de "Brad", nome de uma empresa real, ao publicar o repositorio como codigo aberto. Referencia historica correta em `specifications/*.md` anteriores a troca, mesma logica ja usada pra `squad-operador` em SPEC-026, referencia viva fora de `specifications/` e drift. Detalhe completo em `../../docs/archive/TEMPLATE_REFACTOR_CONTEXT.md` e na linha `AGENTE_RENOMEADO` de `ECOSYSTEM_LEDGER.md`.
Skills orquestradoras: guardrails-setup, vic-reviewer (lancadora), vic-qa (lancadora).
Skills de guardrail de review: guardrails-backend-* (archunit, checkstyle, pmd, spotbugs, nomenclatura, comentarios, construtor).
Skills de guardrail de QA: guardrails-qa-* (k6 ativo, playwright catalogo_apenas, SPEC-018/020).

## Regra Inviolavel

NUNCA misture responsabilidades entre as duas camadas. Um agente da fabrica NUNCA assume persona do template. Uma skill do template NUNCA executa logica de instanciacao de squad. `squad-cards` pertence a fabrica, nao ao template. `squad-qa-setup` e `squad-reviewer-setup` tambem pertencem a fabrica, nao ao template, mesmo orquestrando renderers que moram dentro do template.
