# Catracas de Fase da Fabrica

Fonte canonica desta doutrina, [specifications/SPEC-022-catracas-meta.md](../specifications/SPEC-022-catracas-meta.md). Nenhuma fase posterior do roadmap da Fabrica comeca antes da anterior fechar a propria catraca. Mesma doutrina de DoR/DoD que a squad ja aplica a produto, aplicada ao proprio ecossistema que a define.

Checagem automatica pra tudo que e determinavel sem julgamento humano, status de SPEC e existencia de artefato, roda por `python scripts/phase_gate_validator.py`. Os itens marcados "checagem manual" abaixo nao entram na checagem automatica, exigem rodar a suite de testes ou confirmar comportamento de verdade, o validador so avisa que existem.

## Catraca Fase 0 -> Fase 1

- Todas as SPECs 001-007 com status `corrigido` ou `risco aceito`.
- Suite de testes verde (112+ testes). Checagem manual, `pytest tests/ -q`.

## Catraca Fase 1 -> Fase 2

- SPECs 010-013, 024, 025, 026 e 027 com status `corrigido`.
- `squad_builder.py` e `squad_cards_generator.py` existem como entrypoints autonomos.
- `squad_builder.py` reusa o resolvedor de hooks de `squad_pipeline.py`, sem reimplementacao, conforme SPEC-025. Checagem manual, os dois testes de regressao em `tests/test_squad_builder.py` precisam continuar verdes.
- Nenhuma referencia viva a `squad-operador` fora de `specifications/`, conforme SPEC-026.
- Agente instalado pro cliente Claude sai com `disable-model-invocation: true` quando a fonte tem `infer: false`, conforme SPEC-027. Checagem manual, rodar `instalar.py` contra um alvo de teste e inspecionar o arquivo gerado.
- Suite de testes verde. Checagem manual.
- `docs/AGENT_BOUNDARIES.md` publicado.

## Catraca Fase 2 -> Fase 3

- SPECs 014-016 com status `corrigido`.
- `squad-reviewer-setup` instalado e funcional. Checagem manual.
- Teste de contrato do `reviewer_context.json` e `reviewer_report.json` verde. Checagem manual, `pytest tests/test_squad_reviewer_setup.py -q`.

## Catraca Fase 3 -> Fase 4

- SPECs 017-020 com status `corrigido`.
- `brad-qa` tem ao menos uma skill de guardrail real com teste de integracao.
- Suite completa verde. Checagem manual, `pytest tests/ -q`.
