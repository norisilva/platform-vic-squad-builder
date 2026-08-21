---
id: SPEC-020
titulo: Primeira skill concreta de QA, guardrails-qa-k6
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 3
arquivos_afetados:
  - template/.claude/skills/guardrails-qa-k6/SKILL.md (novo)
  - template/.claude/skills/guardrails-qa-k6/scripts/render_k6.py (novo)
  - template/.claude/skills/guardrails-qa-k6/templates/k6-script.js.tmpl (novo)
  - tests/test_guardrails_render_k6.py (novo)
---

## Objetivo

Implementar a primeira skill de guardrail de QA concreta: `guardrails-qa-k6`. Esta skill gera um script k6 configurado para testar a performance HTTP de uma API com base no contexto da squad.

## Contrato da Skill

### Entrada (via renderer)

```json
{
  "base_url": "http://localhost:8080",
  "endpoint_principal": "/api/health",
  "vus": 10,
  "duracao": "30s",
  "threshold_p95_ms": 500
}
```

### Saida

Arquivo `k6-script.js` pronto para rodar com `k6 run k6-script.js`.

## Estrutura da Skill

- `SKILL.md`: documentacao do contrato, instrucoes de uso e limites.
- `scripts/render_k6.py`: renderer que recebe contexto JSON e renderiza o template.
- `templates/k6-script.js.tmpl`: template do script k6 com marcadores.

## Criterio de Saida

- `render_k6.py` produz `k6-script.js` valido a partir de contexto padrao.
- `test_guardrails_render_k6.py` tem ao menos 3 testes: defaults, customizacao de threshold, saida valida como JS (syntax check via node se disponivel).
- A skill e referenciada no `CATALOGO_GUARDRAILS_QA.yaml` como status ativo (nao `catalogo_apenas`).

## Resolucao

`render_k6.py` reusa `executar_cli` de `guardrail_render_common.py`,
mesmo harness que checkstyle e pmd ja usam, `--context`/`--out`, nenhum
codigo novo de parsing de CLI. `k6-script.js.tmpl` gera script k6 real,
`options.vus`, `options.duration`, `thresholds.http_req_duration` com
o `threshold_p95_ms` do contexto, e uma requisicao HTTP GET contra
`base_url` mais `endpoint_principal`.

`tests/test_guardrails_render_k6.py`, 5 testes, defaults, customizacao
de threshold e vus, customizacao de base_url e endpoint, determinismo, e
o teste de sintaxe via `node --check` de verdade, `node` esta disponivel
nesta maquina, o teste rodou contra o motor real, nao pulou.

Fechado junto com [SPEC-014](SPEC-014-contrato-reviewer-setup.md)/[SPEC-015](SPEC-015-extracao-logica-reviewer.md),
`k6` entrou no `RENDERERS` de `scripts/squad_qa_setup.py`, primeiro
guardrail de QA que de fato instala. Saida real em
`.squad/qa/guardrails/k6/k6-script.js`, dentro da squad ja instanciada,
conforme a secao Artefatos do `SKILL.md`. Achado no caminho,
`template/.squad/qa/guardrails/` nao existia, so o equivalente de review
existia, `template/.squad/code_review/guardrails/`. Criado com
`README.md` espelhando o mesmo padrao, e `squad_validator.py` ganhou
`guardrails-qa-k6` em `SKILLS_DE_FERRAMENTA`, senao toda squad nova
reprovava verify por falta de persona pra essa skill. `tests/test_squad_qa_setup.py`
atualizado, `k6` agora testa instalacao real em vez de ignorados,
`playwright` assumiu o papel de exemplo de guardrail ainda nao
implementado.
