---
id: SPEC-022
titulo: Catracas de fase do projeto
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 4
arquivos_afetados:
  - docs/PHASE_GATES.md (novo)
  - scripts/phase_gate_validator.py (novo)
  - tests/test_phase_gate_validator.py (novo)
---

## Objetivo

Definir as catracas (phase gates) de cada fase do roadmap da Fabrica, garantindo que nenhuma fase posterior seja iniciada sem que a anterior tenha atingido seus criterios de saida. Aplica a propria doutrina de DoR/DoD ao projeto.

## Catracas Definidas

### Catraca Fase 0 -> Fase 1

- Todas as SPECs 001-007 com status `corrigido` ou `risco aceito`.
- Suite de testes verde (112+ testes).

### Catraca Fase 1 -> Fase 2

- SPECs 010-013, 024, 025, 026 e 027 com status `corrigido`.
- `squad_builder.py` e `squad_cards_generator.py` existem como entrypoints autonomos.
- `squad_builder.py` reusa o resolvedor de hooks de `squad_pipeline.py`, sem reimplementacao, conforme SPEC-025.
- Nenhuma referencia viva a `squad-operador` fora de `specifications/`, conforme SPEC-026.
- Agente instalado pro cliente Claude sai com `disable-model-invocation: true` quando a fonte tem `infer: false`, conforme SPEC-027.
- Suite de testes verde.
- `docs/AGENT_BOUNDARIES.md` publicado.

### Catraca Fase 2 -> Fase 3

- SPECs 014-016 com status `corrigido`.
- `squad-reviewer-setup` instalado e funcional.
- Teste de contrato do `reviewer_context.json` e `reviewer_report.json` verde.

### Catraca Fase 3 -> Fase 4

- SPECs 017-020 com status `corrigido`.
- `brad-qa` tem ao menos uma skill de guardrail real com teste de integracao.
- Suite completa verde.

## Validador

`scripts/phase_gate_validator.py`:
- Le o status de cada SPEC nos arquivos de especificacao.
- Verifica a existencia dos artefatos esperados.
- Reporta quais catracas estao abertas e quais bloqueadas.

## Criterio de Saida

- `docs/PHASE_GATES.md` publicado com as catracas.
- `phase_gate_validator.py` com testes.

## Resolucao

`docs/PHASE_GATES.md` publicado, copia fiel das catracas desta SPEC,
cada criterio que exige rodar suite de teste ou confirmar comportamento
de verdade marcado explicitamente "checagem manual", nunca fingido como
automatico.

`scripts/phase_gate_validator.py` verifica dois tipos de criterio de
verdade, status de SPEC, prefixo, nao igualdade exata, porque SPEC-007
carrega texto extra depois de "risco aceito", e existencia de artefato
em disco. Um terceiro tipo, checagem extra plugavel por gate, usado hoje
so na Fase 1 pra Fase 2, `sem_referencia_viva_a_squad_operador`, grep
real no repositorio inteiro, com lista de arquivos que tem permissao de
mencionar o termo em sentido historico ou de meta-checagem.

Rodado de verdade contra o repositorio depois de todas as outras SPECs
desta sessao fecharem, resultado real, as quatro catracas abrem pelos
criterios automaticos, `[OK]` completo. Achado no caminho, meu proprio
validador se autodenunciava na primeira versao, a string `squad-operador`
aparece no nome da propria funcao de checagem e no docstring, corrigido
com lista de arquivos permitidos a mencionar o termo.

`tests/test_phase_gate_validator.py`, 10 testes, cobrem leitura de
status real e de SPEC inexistente, gate com SPEC corrigida e pendente,
prefixo de status com texto extra, artefato ausente e existente, o
proprio check de squad-operador nao se autodenunciando, e o CLI rodando
de ponta a ponta.
