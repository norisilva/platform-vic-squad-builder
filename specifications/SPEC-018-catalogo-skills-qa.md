---
id: SPEC-018
titulo: Catalogo de skills guardrails-qa-* para o template
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 3
arquivos_afetados:
  - template/.claude/skills/guardrails-qa-k6/ (novo)
  - template/.claude/skills/guardrails-qa-playwright/ (estrutura futura)
  - template/.squad/qa/CATALOGO_GUARDRAILS_QA.yaml (novo)
---

## Objetivo

Criar o catalogo de skills de guardrail de QA no template, equivalente ao `CATALOGO_GUARDRAILS.yaml` de review, mas para a esteira de testes pesados.

## Skills Planejadas

| Skill | Ferramenta | Escopo |
|---|---|---|
| `guardrails-qa-k6` | k6 | Testes de carga/performance HTTP |
| `guardrails-qa-playwright` | Playwright | Testes E2E de UI (futura) |
| `guardrails-qa-chaos` | Chaos Engineering | Injecao de falhas (futura) |

A primeira entrega concreta e `guardrails-qa-k6` (ver SPEC-020). As demais sao estrutura de catalogo para expansao futura.

## Estrutura de Catalogo

`template/.squad/qa/CATALOGO_GUARDRAILS_QA.yaml`:
```yaml
guardrails:
  - id: k6_load_test
    nome: Teste de Carga K6
    skill: guardrails-qa-k6
    escopo: http_performance
    severidade_falha: bloqueante
    tipo_projeto_aplicavel: [java_backend, python_backend, node_backend]
  - id: playwright_e2e
    nome: Testes E2E Playwright
    skill: guardrails-qa-playwright
    escopo: ui_e2e
    severidade_falha: alto
    tipo_projeto_aplicavel: [frontend, fullstack]
    status: catalogo_apenas
```

## Criterio de Saida

- `CATALOGO_GUARDRAILS_QA.yaml` criado no template.
- `guardrails-qa-k6/SKILL.md` criado (conteudo minimo com contrato de entrada/saida).
- Teste de catalogo: o parser de catalogos existente consegue ler e validar o novo catalogo.

## Resolucao

`template/.squad/qa/CATALOGO_GUARDRAILS_QA.yaml` criado com os dois
guardrails exatos desta SPEC, `k6_load_test` ativo, `playwright_e2e`
`catalogo_apenas`.

Achado durante a implementacao, o criterio "o parser de catalogos
existente consegue ler e validar" era falso, busquei
`severidade_falha`/`tipo_projeto_aplicavel` no repositorio inteiro antes
de escrever qualquer coisa, zero resultado. `parse_yaml_catalog` em
`guardrails_extractor.py` le uma estrutura totalmente diferente, cards
agrupados por `tipo_projeto`, nao serve pra esta lista plana de
guardrails. Criado `scripts/qa_guardrails_catalog.py`, parser novo
dedicado a este formato, mesmo principio de parser burro sem
dependencia de biblioteca YAML externa que `guardrails_extractor.py` ja
usa. `tests/test_qa_guardrails_catalog.py`, 5 testes, cobrem o catalogo
real do template, nao um fixture inventado, mais deteccao de campo
obrigatorio ausente e id duplicado.

`template/.claude/skills/guardrails-qa-k6/SKILL.md` criado, e
`scripts/qa_guardrails_catalog.py validar_catalogo` roda contra o
catalogo real do template e confirma zero erro.

Nota, esta SPEC foi implementada junto com SPEC-020 na mesma sessao,
`guardrails-qa-k6` saiu completo, script renderer e template inclusos,
nao so o `SKILL.md` minimo que o criterio original pedia, ver detalhe em
[SPEC-020](SPEC-020-skill-guardrails-qa-k6.md).
