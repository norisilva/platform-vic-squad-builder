---
id: SPEC-019
titulo: Contrato de interface qa_context.json e qa_report.json
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 3
arquivos_afetados:
  - scripts/qa_context_validator.py (novo)
  - scripts/schemas/qa_context.schema.json (novo)
  - scripts/schemas/qa_report.schema.json (novo)
---

## Objetivo

Publicar e validar formalmente os schemas dos artefatos de comunicacao do `squad-qa-setup`, da mesma forma que os schemas de `squad_config.json` e `squad_run.json` sao validados pelo `squad_config_validator.py`.

## Schemas

### qa_context.json

Campos obrigatorios:
- `squad_root` (string): caminho absoluto para a raiz da squad instanciada.
- `tipo_projeto` (enum): tipo do projeto, para filtrar guardrails aplicaveis.
- `guardrails_qa_selecionados` (array of string): lista de ids de guardrails a instalar.

Campos opcionais:
- `contexto_infra` (object): contexto de infraestrutura especifico da stack. Carrega chaves proprias de cada renderer de guardrail QA como sub-campos opcionais, nunca um schema fixo unico, porque cada skill `guardrails-qa-*` tem entrada diferente. Para `k6`, as chaves aceitas sao exatamente as de `render_k6.py`, [SPEC-020](SPEC-020-skill-guardrails-qa-k6.md), `endpoint_principal`, `vus`, `duracao`, `threshold_p95_ms`, todas opcionais, renderer usa default quando ausente. `base_url` e `ambiente_alvo` sao as duas unicas chaves comuns a qualquer renderer QA, presentes sempre que `contexto_infra` existir.

### qa_report.json

Campos obrigatorios:
- `status` (enum: ok | falhou).
- `guardrails_instalados` (array).
- `guardrails_ignorados` (array).
- `erros` (array).

Campos opcionais:
- `proximos_passos` (string).

## Criterio de Saida

- Schemas JSON publicados em `scripts/schemas/`.
- `qa_context_validator.py` valida contra o schema com exit code 0 para valido, 1 para invalido.
- Testes de unidade para o validador: cenario valido passa, campos obrigatorios ausentes reprovam.

## Resolucao

`scripts/schemas/qa_context.schema.json` e `scripts/schemas/qa_report.schema.json`
publicados como documento de referencia, JSON Schema real, draft 2020-12.
`scripts/qa_context_validator.py` implementa as mesmas regras em codigo
Python puro, hand-rolled, sem importar a biblioteca `jsonschema`, mesmo
principio de `scripts/squad_config_validator.py`. Confirmado que
`jsonschema` esta instalado nesta maquina mas nao e dependencia
declarada do projeto, `evals/requirements.txt` nao a lista, entao
depender dela quebraria em outro ambiente.

`tests/test_qa_context_validator.py`, 11 testes, contexto valido com e
sem `contexto_infra`, campo obrigatorio ausente, `tipo_projeto`
invalido, `guardrails_qa_selecionados` com tipo errado, `contexto_infra`
com tipo errado, campo desconhecido, raiz nao objeto, e os tres testes
de contrato via CLI, exit code 0 para valido, exit code 1 para invalido
e para arquivo ausente.
