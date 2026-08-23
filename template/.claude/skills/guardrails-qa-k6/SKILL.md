---
name: guardrails-qa-k6
description: Construtor de teste de carga k6 para a esteira de QA pesado da squad, black-box via HTTP. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente squad-qa-setup ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails QA K6

Gera um script k6 pronto para rodar contra a API real da squad, {{#if_hub}}sem ler o codigo da aplicacao, que no modelo hub vive fora deste repositorio,{{else}}sem ler `src/` da aplicacao,{{/if_hub}} contexto vem inteiramente de fatos declarados, nunca inferidos do codigo. Escopo `http_performance`, catalogado em `.squad/qa/CATALOGO_GUARDRAILS_QA.yaml` sob o id `k6_load_test`, SPEC-018.

## Contrato de Entrada

Contexto aceita, todos com default sensato se omitidos, nenhuma chave e obrigatoria.

- `base_url`, raiz da API alvo, default `http://localhost:8080`.
- `endpoint_principal`, rota exercitada pelo teste, default `/api/health`.
- `vus`, usuarios virtuais concorrentes, default `10`.
- `duracao`, duracao do teste, formato k6, default `30s`.
- `threshold_p95_ms`, limite de latencia no percentil 95 em milissegundos, o teste falha se ultrapassar, default `500`.

## Artefatos

- Template em `templates/k6-script.js.tmpl`, renderer em `scripts/render_k6.py`. O agente nunca escreve o script k6 a mao, sempre roda o renderer.
- Uso, `python render_k6.py --context contexto.json --out destino/k6-script.js`.
- Saida em `.squad/qa/guardrails/`, na subpasta `k6`, arquivo `k6-script.js`, pronto para rodar com `k6 run k6-script.js` contra `base_url`. `contexto_infra.ambiente_alvo`, quando declarado, nao e lido pelo renderer, `base_url` e o unico dado que de fato determina o alvo.
- Entrada no catalogo sob os tres tipos de projeto backend, `java_backend`, `python_backend`, `node_backend`, persona `vic-qa`, severidade de falha `bloqueante`.

## Limites

Caixa preta por design. Este renderer nunca le codigo fonte da aplicacao para inferir rota, contrato ou schema de resposta. `endpoint_principal` e os demais fatos vem do humano ou do `qa_context.json` que o agente `squad-qa-setup` recebeu, nunca adivinhados a partir do codigo.
