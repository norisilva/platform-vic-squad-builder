---
id: SPEC-015
titulo: Extracao da logica de montagem de guardrails para a Fabrica
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 2
arquivos_afetados:
  - scripts/squad_reviewer_setup.py (novo)
  - template/.claude/skills/guardrails-backend-* (sem alteracao, permanecem no template)
---

## Objetivo

Separar a logica de orquestracao da montagem de guardrails (que pertence a Camada Fabrica) da execucao dos guardrails no dia a dia (que pertence a Camada Produto). As skills `guardrails-backend-*` ficam no template. O script da Fabrica orquestra a chamada aos renderers dessas skills para montar o scaffolding inicial.

## Fronteira Clara

| O que pertence a Fabrica | O que pertence ao Produto |
|---|---|
| Decidir quais guardrails instalar com base no `reviewer_context.json` | Executar os guardrails durante a revisao de codigo |
| Chamar os renderers (`render_spotbugs.py`, `render_pmd.py`, etc.) | Interpretar os resultados dos guardrails |
| Gravar os arquivos de config gerados na squad alvo | Atualizar configuracoes de guardrail ao longo do tempo |

## Escopo do Script

`scripts/squad_reviewer_setup.py`:

1. Le `reviewer_context.json`.
2. Para cada guardrail selecionado, localiza o renderer correspondente no template instalado. O id em `guardrails_selecionados` bate 1 para 1 com o sufixo do diretorio da skill, `spotbugs` mapeia `guardrails-backend-spotbugs`, `archunit-springboot` mapeia `guardrails-backend-archunit-springboot`, conforme o mapeamento fechado por [SPEC-014](SPEC-014-contrato-reviewer-setup.md). Id sem correspondente exata em `template/.claude/skills/` vai para `guardrails_ignorados` no relatorio, nunca falha o script inteiro.
3. Invoca o renderer com o contexto da stack.
4. Grava os artefatos gerados no diretorio correto da squad alvo.
5. Escreve `reviewer_report.json`.

## Criterio de Saida

- Script `squad_reviewer_setup.py` existe, tem exit codes estritos e e testado por pytest.
- Nao ha codigo de montagem de guardrails dentro do corpo de nenhum `agent.md`.
- As skills `guardrails-backend-*` no template continuam sem alteracao.

## Resolucao

Zero linha tocada em `template/.claude/skills/guardrails-backend-*`,
confirmado, `scripts/squad_reviewer_setup.py` so chama os renderers
existentes via subprocess, `--context`/`--out`/`--out-dir`/`--module-root`
conforme cada um ja documentava no proprio `SKILL.md`. `agent/squad-reviewer-setup.agent.md`
nao tem nenhuma logica de montagem no corpo, so o protocolo de tres
passos, confirmar contexto, invocar o script, ler o relatorio, igual ao
padrao de `squad-montador`. Exit codes, 2 para contexto ou squad_root
invalido antes de comecar, 1 quando `status: falhou` no relatorio, 0 em
sucesso, mesmo com guardrails parciais em `guardrails_ignorados`.
Detalhe completo da implementacao em [SPEC-014](SPEC-014-contrato-reviewer-setup.md).
