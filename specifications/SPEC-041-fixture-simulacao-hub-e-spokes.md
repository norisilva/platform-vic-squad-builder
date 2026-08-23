---
id: SPEC-041
titulo: Fixture de simulacao, hub com spokes de mentira pra validar o desenho
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-041-fixture-simulacao-hub-e-spokes.md (este arquivo)
  - fixtures/hub-simulado/ (novo, quando fechado, mesmo espirito de fixtures/squad-saudavel/)
---

## Objetivo

Especificar um prototipo executavel, hub de mentira com dois ou tres
spokes de mentira, pra validar o modelo hub e spokes na pratica antes de
qualquer squad real usar. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md),
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md),
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md),
[SPEC-037](SPEC-037-guardrail-compartilhado-ci-spokes.md),
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md),
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) e
[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md) estarem pelo menos
com desenho fechado, mesmo que a implementacao ainda nao exista.

## Por que existe

Nenhum codigo real de microservico do usuario esta disponivel nesta
sessao, confirmado no discovery registrado em SPEC-032. Especificar e
depois simular com aplicacoes de mentira foi a alternativa que o proprio
usuario topou pra validar o desenho sem esperar um cliente real. Mesmo
espirito de `projects/loja-virtual`, que ja serve de fixture de teste do
instalador hoje, agora aplicado ao modelo novo.

## Escopo proposto do fixture

Hub minimo com `.squad/`, personas instaladas, sem codigo de producao.
Dois ou tres spokes de mentira, cada um um repositorio git real, ainda
que pequeno, com `src/` e `tests/` triviais, o suficiente pra exercitar
handoff de verdade entre eles.

## Risco que este fixture precisa validar de proposito

Registrado como risco residual em SPEC-032, comportamento do GitHub
Copilot contra `.git` aninhado de spoke dentro do hub nao tem
documentacao publica confirmando nem negando interferencia. Este fixture
e o unico jeito de fechar essa pergunta com fato em vez de suposicao,
abrindo o VS Code contra o fixture nos dois clientes, Claude Code e
Copilot, e confirmando se a configuracao do hub continua visivel com os
spokes aninhados de verdade no disco.

## Lacuna registrada durante a implementacao de SPEC-040

SPEC-040, validador de squad hub e spokes, ja foi implementada e esta
`corrigida`, `squad_validator.py` reconhece `metadata.topologia` e tem
tres checagens novas de spoke, cobertas por catorze testes unitarios em
`tests/test_squad_validator_topologia.py` e
`tests/test_squad_validator_hub_checks.py`. Essa cobertura e real, mas e
so unitaria, chama as funcoes do validador direto contra uma raiz
sintetica em `tmp_path`.

Nenhum cenario de `evals/scenarios/*.yaml` exercita esse caminho de
ponta a ponta, porque nenhum deles pode produzir hoje uma squad com
`metadata.topologia: hub`, isso depende do fluxo de entrevista e
montagem que so [SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) vai
fechar. A suite de regressao rodada durante SPEC-040 confirmou so que
`V7_validador`, que ja chama `squad_validator.py` dentro do harness de
eval, continua passando sem mudanca de comportamento pra squad de
repositorio unico, prova de ausencia de regressao, nao prova de que a
deteccao de hub funciona ponta a ponta contra um fluxo real.

Este fixture e o lugar certo pra fechar essa lacuna. Quando existir,
ganha um cenario eval proprio, hub simulado respondendo `Topologia:
hub` na entrevista, verificador novo confirmando que
`squad_validator.py --check spokes-orfaos --check spokes-gitignore
--check spokes-git` roda `[OK]` contra o hub gerado de verdade pelo
fluxo, nao contra fixture montado a mao pelo teste unitario. Registrado
aqui pra nao ficar implicito, cross referenciado em
[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md).

## Perguntas a fechar

- O fixture vive dentro deste proprio repositorio squad-consultor, como
  `projects/loja-virtual` vive hoje, ou em repositorios separados de
  verdade, mesmo que de mentira, pra testar o cenario de multiplos `.git`
  remotos de verdade, nao so locais.
- Quantos spokes o fixture minimo precisa pra provar escala, dois bastam
  pra provar o mecanismo, ou o teste de escala real, dezenas, exige
  fixture maior separado.

## Limites

- Esta SPEC nao autoriza criar nenhum arquivo de fixture ainda.
- So comeca depois que SPEC-032 a 040 tiverem desenho fechado o
  suficiente pra o fixture exercitar de verdade, nao faz sentido simular
  contra desenho ainda incompleto.

## Criterio de Saida

- As duas perguntas acima respondidas.
- Risco residual do Copilot com git aninhado validado com resultado
  registrado nesta propria SPEC, sim funciona, nao funciona, ou funciona
  com ressalva.
- Fixture roda os dois clientes de IDE, Claude Code e Copilot, e o
  resultado de cada um documentado lado a lado.
- Cenario eval novo cobrindo as tres checagens de SPEC-040 ponta a
  ponta, entrevista real gerando `metadata.topologia: hub`, nao so
  teste unitario contra fixture sintetico, ver "Lacuna registrada
  durante a implementacao de SPEC-040" acima.
