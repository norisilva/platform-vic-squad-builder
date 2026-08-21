---
id: SPEC-017
titulo: Definicao do agente squad-qa-setup
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 3
arquivos_afetados:
  - agent/squad-qa-setup.agent.md (novo)
  - prompts/setup-qa.md (novo)
  - scripts/squad_qa_setup.py (novo)
  - tests/test_squad_qa_setup.py (novo)
---

## Objetivo

Definir o agente `squad-qa-setup`, equivalente do `squad-reviewer-setup` para a camada de QA. Este agente injeta o scaffolding de testes pesados (performance, caos, black-box) na squad instanciada.

## Contexto

O QA de uma squad agentica requer uma esteira de testes de natureza distinta dos guardrails de review: testes de carga (k6), testes end-to-end (playwright, cypress), injecao de falhas (chaos). Essa esteira nao pode ser montada pelo mesmo agente de guardrails de revisao porque os artefatos produzidos, os contextos necessarios e os renderers usados sao completamente diferentes.

## Contrato de Interface

### Entrada: qa_context.json

```json
{
  "squad_root": "/caminho/para/a/squad",
  "tipo_projeto": "java_backend",
  "guardrails_qa_selecionados": ["k6", "playwright"],
  "contexto_infra": {
    "base_url": "http://localhost:8080",
    "ambiente_alvo": "staging"
  }
}
```

`contexto_infra` aceita tambem chaves especificas de cada renderer selecionado, por exemplo `endpoint_principal`, `vus`, `duracao` e `threshold_p95_ms` para `k6`, ver o schema completo em [SPEC-019](SPEC-019-contrato-interface-qa.md).

### Saida: qa_report.json

```json
{
  "status": "ok | falhou",
  "guardrails_instalados": ["k6"],
  "guardrails_ignorados": ["playwright"],
  "erros": [],
  "proximos_passos": "string"
}
```

## Limites

- Identico aos limites do `squad-reviewer-setup`: nao toca ledger, nao toca board, nao le codigo fonte da aplicacao.
- A proibicao de ler `src/` e absoluta, diferente do reviewer que pode ler para contexto. O QA e caixa preta por design.

## Protocolo de Invocacao

Diferente do reviewer, que substitui uma skill manual ja existente,
`guardrails-setup`, o QA nao tem equivalente manual anterior, entao o
protocolo inteiro nasce aqui em vez de numa SPEC de protocolo separada.
Mesma forma de SPEC-016.

1. O humano, ou o `squad-triagem`, prepara o `qa_context.json` e o
   coloca na raiz da Fabrica.
2. O `squad-qa-setup` e invocado via frase em `prompts/setup-qa.md`.
3. O agente delega para `scripts/squad_qa_setup.py`.
4. O script grava `qa_report.json`.
5. O agente apresenta o resumo do relatorio ao humano.

Modo degradado identico ao do `squad-reviewer-setup`, se o motor da
Fabrica nao estiver instalado no repo, modo global, o agente comunica
que nao pode rodar e orienta a instalacao por projeto, sem improvisar.

Frase de invocacao, arquivo `prompts/setup-qa.md`:
```
Configure os guardrails de QA. Use o qa_context.json da raiz do squad-consultor para iniciar a montagem. Apos finalizar, me apresente o resumo do relatorio.
```

## Criterio de Saida da SPEC

- `qa_context.json` schema publicado.
- `agent/squad-qa-setup.agent.md` criado, com protocolo normal e modo degradado documentados.
- `prompts/setup-qa.md` criado com a frase de invocacao acima.
- `scripts/squad_qa_setup.py` existe com ao menos a estrutura de entrada/saida.
- `docs/AGENT_BOUNDARIES.md` ganha a linha `squad-qa-setup`, conforme a extensao obrigatoria descrita em [SPEC-024](SPEC-024-mapa-fronteiras-agentes.md). Ainda pendente, mesma ressalva de [SPEC-014](SPEC-014-contrato-reviewer-setup.md), nao bloqueia o fechamento desta SPEC.

## Resolucao

`scripts/squad_qa_setup.py` criado espelhando a forma exata de
`scripts/squad_reviewer_setup.py`, mesmo padrao de RENDERERS, mesma
logica de ignorados/erros/status. A diferenca deliberada, `RENDERERS`
comeca vazio, comentado com o exemplo de `k6` pronto pra descomentar
quando SPEC-018 e SPEC-020 entregarem a skill `guardrails-qa-k6` de
verdade, entao qualquer guardrail de QA pedido hoje cai em
`guardrails_ignorados` com a mensagem "ainda nao implementado", nunca
finge sucesso. Selecao vazia continua `status: ok` sem instalar nada,
selecao nao vazia sem nenhum guardrail instalado vira `status: falhou`,
mesma regra do reviewer.

A proibicao absoluta de ler `src/` do alvo, unico Limite que diverge do
`squad-reviewer-setup`, esta documentada em
`agent/squad-qa-setup.agent.md` item 3 das Fronteiras, e e verdade por
construcao, o script nunca abre nada dentro de `src/`, so grava via
renderer.

`agent/squad-qa-setup.agent.md` e `prompts/setup-qa.md` criados com o
texto exato ja definido na secao Protocolo de Invocacao desta SPEC.
`tests/test_squad_qa_setup.py`, 5 testes, cobrem selecao vazia, `k6`
pedido mas ainda nao implementado retornando `guardrails_ignorados` e
exit code 1, contexto sem campo obrigatorio e `squad_root` inexistente
retornando exit code 2. Suite total, 149 testes verdes.

## Correcao Posterior, k6 Deixou de Estar Vazio

SPEC-018 e SPEC-020, implementadas na sessao seguinte, entregaram
`guardrails-qa-k6` de verdade. `RENDERERS` em `squad_qa_setup.py` deixou
de estar vazio, `k6` agora instala de verdade, `playwright` assumiu o
papel de exemplo de "ainda nao implementado" nos testes, ver detalhe
completo em [SPEC-020](SPEC-020-skill-guardrails-qa-k6.md).
