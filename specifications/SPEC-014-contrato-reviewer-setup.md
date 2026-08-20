---
id: SPEC-014
titulo: Contrato de interface do agente squad-reviewer-setup
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 2
arquivos_afetados:
  - agent/squad-reviewer-setup.agent.md (novo)
  - prompts/setup-reviewer.md (novo)
  - scripts/squad_reviewer_setup.py (novo)
  - tests/test_squad_reviewer_setup.py (novo)
---

## Objetivo

Definir o contrato formal de interface do agente `squad-reviewer-setup`: o que ele recebe, o que ele produz, o que ele pode e o que lhe e proibido. Este agente promove a montagem de guardrails de review a um agente de primeira classe da Fabrica.

## Contexto

Hoje a instalacao de guardrails de review e feita pela skill `guardrails-setup` ativada manualmente pelo usuario apos a montagem da squad. Com a expansao da Fabrica, faz sentido que a Fabrica em si possa orquestrar esse passo de forma deterministica, recebendo contexto via JSON e devolvendo um relatorio estruturado.

## Contrato de Interface

### Entrada: reviewer_context.json

```json
{
  "squad_root": "/caminho/para/a/squad",
  "tipo_projeto": "java_backend",
  "guardrails_selecionados": ["spotbugs", "checkstyle", "pmd", "archunit-springboot"],
  "contexto_stack": {
    "java_version": "21",
    "spring_boot": true,
    "multimodulo": false
  }
}
```

`archunit` sozinho e ambiguo e nao e um id valido. O template hoje tem
tres skills distintas, `guardrails-backend-archunit-geral`,
`guardrails-backend-archunit-java` e `guardrails-backend-archunit-springboot`,
cada uma com renderer proprio,
`template/.claude/skills/guardrails-backend-archunit-geral/scripts/render_archunit_geral.py`
e os dois equivalentes. `guardrails_selecionados` usa sempre o id
completo da skill, `archunit-geral`, `archunit-java` ou
`archunit-springboot`, nunca o prefixo curto. `scripts/squad_reviewer_setup.py`,
SPEC-015, nao infere a variante sozinho a partir de `contexto_stack`,
quem decide qual variante entra na lista e o humano ou o
`squad-triagem`, antes de escrever `reviewer_context.json`.

### Saida: reviewer_report.json

```json
{
  "status": "ok | falhou",
  "guardrails_instalados": ["spotbugs", "checkstyle"],
  "guardrails_ignorados": [],
  "erros": [],
  "proximos_passos": "string com orientacao para o humano"
}
```

## Limites

- Recebe contexto via arquivo JSON, nunca via conversa.
- Produz relatorio via arquivo JSON, nunca via conversa extensa.
- Nao toca ledger da squad.
- Nao toca board.
- Nao resolve conflitos de advisor, quem decide e o orquestrador humano.

## Criterio de Saida da SPEC

- `reviewer_context.json` schema publicado e validado por script.
- `reviewer_report.json` schema publicado.
- `agent/squad-reviewer-setup.agent.md` criado com protocolo completo.
- `docs/AGENT_BOUNDARIES.md` ganha a linha `squad-reviewer-setup`, conforme a extensao obrigatoria descrita em [SPEC-024](SPEC-024-mapa-fronteiras-agentes.md). Ainda pendente, SPEC-024 continua sem implementar, o proprio arquivo `docs/AGENT_BOUNDARIES.md` nao existe hoje. Nao bloqueia o fechamento desta SPEC, mesma ressalva "quando disponivel" que `squad-montador` ja usa.

## Resolucao

`scripts/squad_reviewer_setup.py` criado, mapa fechado `RENDERERS` com os
seis ids validos, `spotbugs`, `checkstyle`, `pmd`, `archunit-geral`,
`archunit-java`, `archunit-springboot`, cada um apontando pro script real
dentro de `.claude/skills/guardrails-backend-<id>/scripts/` na squad ja
instanciada, e pro modo de CLI que cada renderer realmente aceita,
`--out-dir` para spotbugs, `--out` para checkstyle e pmd, `--module-root`
para os tres archunit, contrato conferido lendo
`guardrail_render_common.py` e cada `render_*.py`, nao adivinhado.

Id sem mapeamento, ou squad instanciada sem a skill correspondente, ou
renderer que falha, vai para `guardrails_ignorados` com o motivo em
`erros`, nunca aborta o lote inteiro, mesmo principio de SPEC-020.
`status` so vira `falhou` quando havia pedido de verdade e nenhum
guardrail saiu instalado.

Limitacao registrada no proprio topo do script, squad multi-modulo,
`--module-root` sempre usa `squad_root` direto, cobre so o caso de
modulo unico, mesma classe de escopo deliberadamente deferido que
SPEC-004 documentou para outros casos.

`agent/squad-reviewer-setup.agent.md` e `prompts/setup-reviewer.md`
criados espelhando o formato de `squad-montador`. Testado contra squad
real construida por `squad_builder.py`, `tests/test_squad_reviewer_setup.py`,
6 testes, checkstyle, pmd e spotbugs instalados de verdade com arquivo
gravado e conferido, archunit-springboot escrevendo a classe Java no
caminho convencional Maven, id desconhecido caindo em ignorados sem
derrubar o lote, todos ignorados retornando `status: falhou` e exit code
1, `reviewer_context.json` ausente ou `squad_root` inexistente retornando
exit code 2. Suite total, 144 testes verdes.

## Correcao Posterior, Caminho de Saida Errado

Achado na sessao seguinte, implementando SPEC-018, ao ler
`guardrails-backend-checkstyle/SKILL.md` linha 24 por outro motivo. A
primeira versao de `squad_reviewer_setup.py` escrevia `checkstyle.xml`,
`pmd-ruleset.xml` e os dois arquivos do spotbugs direto na raiz da
squad, `squad_root/checkstyle.xml`. Errado, os tres SKILL.md, checkstyle
linha 24, pmd linha 24, spotbugs linha 22, sempre documentaram o caminho
real, `.squad/code_review/guardrails/<ferramenta>/`. Corrigido no mesmo
dia, `RENDERERS` ganhou `out_rel` com o caminho exato de cada SKILL.md,
`tests/test_squad_reviewer_setup.py` atualizado para verificar o caminho
certo. Arquunit-* nao tinha esse bug, seu "Saida DENTRO do modulo",
`--module-root squad_root`, sempre esteve correto.
