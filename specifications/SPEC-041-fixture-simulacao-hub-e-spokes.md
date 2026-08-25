---
id: SPEC-041
titulo: Fixture de simulacao, hub com spokes de mentira pra validar o desenho
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-041-fixture-simulacao-hub-e-spokes.md (este arquivo, Decisao fechada 3 registrada nesta rodada, mais correcao de rumo no nome do segundo spoke)
  - fixtures/hub-simulado/squad_config.source.json (novo, config fonte pro gerador, ver Decisao fechada 3)
  - scripts/gerar_fixture_hub_simulado.py (novo, script fino orquestrador, ver Decisao fechada 3)
  - fixtures/hub-simulado/ (novo, esqueleto do hub mais tres spokes locais, gerado por scripts/gerar_fixture_hub_simulado.py, autorizado nesta rodada, ver Limites)
  - tests/test_hub_simulado_atualizado.py (novo, guarda de desvio permanente do esqueleto do hub, mesmo padrao de tests/test_loja_virtual_atualizada.py)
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
  remotos de verdade, nao so locais. Fechado, ver "Decisao fechada 1"
  abaixo.
- Quantos spokes o fixture minimo precisa pra provar escala, dois bastam
  pra provar o mecanismo, ou o teste de escala real, dezenas, exige
  fixture maior separado. Fechado, ver "Decisao fechada 2" abaixo.

## Decisao fechada 1, fixture vive dentro do proprio squad-consultor, git local, sem remoto

Fechado, mesmo espirito de `fixtures/squad-saudavel/` e
`projects/loja-virtual/`, que ja vivem dentro deste repositorio.
`fixtures/hub-simulado/` novo, hub na raiz da pasta, cada spoke uma
subpasta com `git init` real rodado de verdade, historico de commit
local de verdade, nunca `remote add` nem clone contra GitHub.

Justificativa tecnica, nao preferencia. O risco que este fixture existe
pra validar, ver "Risco que este fixture precisa validar de proposito"
acima, e sobre descoberta de configuracao pelo IDE contra `.git` aninhado
no disco, nunca sobre push, pull nem clone remoto, confirmado no proprio
texto de SPEC-032, item A, "Multiplos `.git` aninhados na mesma arvore de
pastas nao interferem na descoberta de configuracao do Claude Code" e o
comportamento do Copilot testado la tambem e so sobre raiz de workspace e
`.git` local, nunca sobre estado de remoto. `detectar_spokes()` de
`squad_validator.py`, confirmado no levantamento de SPEC-035, so testa
`(caminho / ".git").exists()`, checagem puramente local, nunca consulta
remoto. Um `.git` local basta pra exercitar os dois, IDE e validador, sem
custo nem gestao de repositorio GitHub descartavel.

Repositorio remoto real fica fora do escopo desta SPEC de proposito.
Validacao de integracao que genuinamente precisa de repositorio GitHub
real e separado, o workflow reutilizavel de SPEC-037 e o roteamento de
issue de SPEC-039, fica deferida pro momento em que essas duas SPECs
forem implementadas de verdade contra um caso real, nao bloqueia o
fechamento deste fixture agora, registrado aqui pra nao ficar implicito.

## Decisao fechada 2, tres spokes, nao dois nem escala real

Fechado, tres spokes de mentira, um a mais que o minimo que a propria
SPEC ja cogitava, `dois bastam pra provar o mecanismo`, mas o terceiro
tem motivo tecnico real, nao e numero redondo escolhido a esmo.

- `servico-pagamento`, spoke simples, prova o caso comum.
- `servico-pagamento-novo`, escolhido de proposito porque e superstring
  de `servico-pagamento`, exercitando de ponta a ponta, contra fixture
  real, o bug de substring que a Oitava rodada desta fase ja achou e
  corrigiu em `checar_spokes_gitignore`, `spoke in linha` comparando
  substring solta, `pagamento` dentro de `novo-pagamento`, ver
  `specifications/historico/fase-6-microservicos.md`. A correcao ja tem
  cobertura unitaria, mas nenhuma cobertura ponta a ponta contra fixture
  real gerado pelo fluxo verdadeiro ainda, este fixture fecha essa
  lacuna tambem.
- `servico-catalogo`, terceiro spoke com `metadata.spokes.servico-catalogo.github_repo_slug`
  usando dono diferente do hub, exercitando o caso de donos diferentes
  que [SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) ja
  precisa e ja documentou com exemplo proprio.

Correcao de rumo, achada nesta rodada de execucao, antes de qualquer
arquivo ser gerado. O nome originalmente registrado pro segundo spoke
era `servico-novo-pagamento`, `novo` como infixo entre o prefixo
`servico-` e o sufixo `pagamento`. Conferido contra o proprio interpretador
de string, `servico-pagamento` nao e substring de `servico-novo-pagamento`,
o infixo quebra a contiguidade, entao esse par nunca exerceria o bug de
substring solta que a Oitava rodada corrigiu, mesmo revertendo a correcao
de proposito. O teste unitario real que prova o bug,
`test_gitignore_nao_aceita_substring_de_outro_spoke_como_entrada` em
`tests/test_squad_validator_hub_checks.py`, usa os nomes curtos
`pagamento` e `novo-pagamento`, sem prefixo, onde a contiguidade existe
de verdade. Com `servico-` aplicado igualmente aos dois spokes, a unica
forma de preservar a relacao de superstring e colocar `novo` como sufixo
em vez de infixo, `servico-pagamento-novo`, onde `servico-pagamento` volta
a ser substring literal contigua. Nome corrigido acima, decisao continua
fechada com a mesma motivacao tecnica, agora matematicamente valida.

Teste de escala real, dezenas de spokes, fica fora do escopo deste
fixture, sem motivo tecnico pra simular agora algo que ninguem vai testar
manualmente, dezenas de janelas de VS Code nao e o teste que "abrir contra
os dois clientes de IDE" precisa. Se um teste de escala real vier a ser
necessario, fixture separado e maior, gerado por script em vez de
registrado manualmente aqui, decisao pra quando essa necessidade for
real, nao especulada agora.

## Decisao fechada 3, geracao reproduzivel via script fino, padrao SPEC-045

Fechado nesta rodada de execucao, aprovado pelo usuario. Mesmo padrao que
[SPEC-045](SPEC-045-loja-virtual-artefato-regenerado.md) ja fechou pra
`projects/loja-virtual`, fixture nunca editada a mao, sempre regenerada a
partir de config fonte versionado contra o `template/` atual. Motivo do
precedente pesar aqui, o incidente real que motivou SPEC-045, fixture
apagada sem regeneracao automatica, e o mesmo risco estrutural que uma
fixture `hub-simulado` construida a mao correria desde o primeiro dia.

Tres pecas novas, nenhuma reescreve mecanismo ja existente, so orquestra o
que `scripts/squad_builder.py` e
`template/.squad/management/tools/spoke_registrador.py` ja fazem de
verdade.

- `fixtures/hub-simulado/squad_config.source.json`, config fonte,
  `{{TOPOLOGIA_REPOSITORIO}}: "hub"`, mesmo espirito de
  `fixtures/loja-virtual/squad_config.source.json`.
- `scripts/gerar_fixture_hub_simulado.py`, script fino, chama
  `squad_builder.py --config fixtures/hub-simulado/squad_config.source.json
  --target fixtures/hub-simulado` pra montar o esqueleto do hub, depois
  cria cada uma das tres subpastas de spoke com `src/`/`tests/` triviais,
  roda `git init` real e um commit inicial em cada, chama
  `spoke_registrador.py --caminho <nome> [--github-repo-slug <dono>/<nome>]`
  pra registrar os tres, grava as linhas de exemplo de `LEDGER.jsonl`, e
  fecha rodando `squad_validator.py --check spokes-orfaos --check
  spokes-gitignore --check spokes-git` exigindo `[OK]`.
- `tests/test_hub_simulado_atualizado.py`, guarda de desvio permanente,
  mesmo padrao de `tests/test_loja_virtual_atualizada.py`, regenera fresco
  em `tmp_path` e compara contra o que esta commitado em
  `fixtures/hub-simulado/`, falha se alguem editar o esqueleto do hub a
  mao ou esquecer de regenerar apos mudar `template/`.

Diferenca de escopo em relacao ao guarda de `loja-virtual`, este teste so
cobre o esqueleto do hub, `DOMINIOS.yaml`, `LEDGER.jsonl`,
`.claude/skills/`, `.github/`, `.gitignore` na raiz. As tres pastas de
spoke com `.git` proprio ficam fora da comparacao byte a byte, elas nunca
sao commitadas no squad-consultor, ver "Decisao fechada 1" acima e a
entrada de `.gitignore` que `spoke_registrador.py` ja garante pra cada
uma.

## Escopo detalhado do fixture

```
fixtures/hub-simulado/          raiz, aberta como workspace pelos dois IDE
  .squad/
    management/
      DOMINIOS.yaml              metadata.topologia: hub, metadata.spokes
                                  com os tres spokes, formato de SPEC-035
      LEDGER.jsonl                handoff de exemplo tocando cada spoke
  .claude/skills/                 seis personas completas
  .github/                        equivalente Copilot
  .gitignore                      ignora as tres pastas de spoke
  servico-pagamento/              git init real, src/ e tests/ triviais
  servico-pagamento-novo/         git init real, src/ e tests/ triviais
  servico-catalogo/                git init real, src/ e tests/ triviais
```

## Procedimento de validacao do risco residual do Copilot, especificado, nao executado

Esta SPEC especifica o procedimento, nao autoriza rodar, ver Limites.
Quando implementado, dois passos determinam o resultado. Primeiro, abrir
`fixtures/hub-simulado/` como raiz de workspace no VS Code com Claude
Code ativo, confirmar que `.claude/skills/vic-arch` e as demais cinco
personas carregam, mesmo comportamento ja confirmado em SPEC-032 pra
`.git` aninhado nao interferir. Segundo, mesma pasta, mesma raiz, com a
extensao GitHub Copilot ativa, confirmar se `.github/copilot-instructions.md`
fica visivel pro Copilot Chat, ou se os tres `.git` aninhados dos spokes
interferem, risco que SPEC-032 registrou como sem documentacao publica
confirmando nem negando. Resultado de cada cliente registrado nesta
propria SPEC quando a execucao acontecer, "sim funciona", "nao funciona",
ou "funciona com ressalva", nunca inferido, sempre observado.

## Cenario eval novo, cobertura ponta a ponta das checagens de SPEC-040

Especificado contra o harness real, ja implementado, confirmado lendo
`evals/runner/driver.py` inteiro, nunca contra suposicao. `montar_system_prompt(nome_agente)`,
linha 24, ja e parametrizada por nome de agente, carrega qualquer
`agent/{nome}.agent.md`, nao hardcoded pro entrevistador, ponto de
extensao real que este cenario novo reusa. `rodar_sessao`, assinatura na
linha 46, comentario "FASE 1, estocastica" logo na linha 47, hoje fixa
`cwd=str(REPO_ROOT)` dentro do `ClaudeAgentOptions`, linha 52, sugerindo
que uma fase seguinte ja era esperada pelo proprio desenho do harness.

Cenario novo, dois estagios, gap de implementacao registrado explicito
onde existe. Estagio 1, reusa o harness exatamente como esta, roda
`agent/squad-entrevistador` contra o simulador respondendo `Topologia:
hub` na setima pergunta que SPEC-038 especifica, produz hub real via
Fluxo 1. Estagio 2, gap real de implementacao, harness hoje nao tem
suporte pronto pra rodar sessao contra `cwd` diferente de `REPO_ROOT` nem
contra skill fora de `agent/`. `template/.claude/skills/registrar-spoke/SKILL.md`
ja existe hoje, SPEC-038 fechou o Fluxo 2 numa rodada posterior a esta,
mas mora sob `template/`, nao sob `agent/`, caminho diferente do que
`montar_system_prompt` resolve hoje, o gap de harness continua real.
Implementacao futura precisa
estender `rodar_sessao` ou funcao irma pra aceitar `cwd` parametrizado
igual ao hub recem gerado pelo Estagio 1 e agente carregado a partir de
`template/.claude/skills/`, nao so `agent/`, rodando a skill
`registrar-spoke` tres vezes, uma por spoke deste fixture. Verificador
novo, `V8_spokes`, roda `python .squad/management/tools/squad_validator.py
--check spokes-orfaos --check spokes-gitignore --check spokes-git` com
`cwd` no hub gerado, exige `[OK]`, fecha a lacuna que a "Lacuna
registrada durante a implementacao de SPEC-040" acima descreve, cobertura
ponta a ponta contra squad real gerada pelo fluxo, nao so teste unitario
sintetico.

## Limites

- Autorizada nesta rodada a criar o fixture no disco, ver "Decisao
  fechada 3" acima. Autorizacao cobre so o esqueleto do hub e os tres
  spokes locais, mais o script gerador e o teste de guarda que os
  produzem, nunca os dois itens abaixo, que continuam de pe sem mudanca.
- So comeca depois que SPEC-032 a 040 tiverem desenho fechado o
  suficiente pra o fixture exercitar de verdade, condicao satisfeita
  nesta sessao, SPEC-035 a SPEC-038 e SPEC-043 fecharam, SPEC-040 ja
  `corrigido`.
- Nao autoriza executar o procedimento de validacao do Copilot nem rodar
  o cenario eval novo, so especifica os dois em detalhe suficiente pra
  implementacao futura seguir sem inventar escopo.
- Nao autoriza estender `evals/runner/driver.py`, gap de Estagio 2
  registrado, nao implementado.

## Criterio de Saida

- As duas perguntas acima respondidas, feito.
- Esqueleto do hub, os tres spokes locais, o script gerador e o teste de
  guarda, autorizados e produzidos nesta rodada, feito, ver
  `fixtures/hub-simulado/` e `tests/test_hub_simulado_atualizado.py`.
- Risco residual do Copilot com git aninhado validado com resultado
  registrado nesta propria SPEC. Nao feito, procedimento especificado em
  detalhe suficiente, execucao real depende de implementacao autorizada,
  ver "Procedimento de validacao" acima, registrado como escopo residual
  abaixo.
- Fixture roda os dois clientes de IDE, Claude Code e Copilot, e o
  resultado de cada um documentado lado a lado. Nao feito pelo mesmo
  motivo acima, procedimento pronto, execucao pendente.
- Cenario eval novo cobrindo as tres checagens de SPEC-040 ponta a
  ponta, entrevista real gerando `metadata.topologia: hub`, nao so
  teste unitario contra fixture sintetico. Desenho fechado, ver secao
  propria acima, gap real de harness registrado explicitamente,
  implementacao ainda nao autorizada.

## Escopo residual, follow-up

Revisao de housekeeping em 2026-08-24 fechou este arquivo como
`corrigido`, o esqueleto do fixture, o gerador reproduzivel e o guarda de
desvio estao implementados, testados e verdes. Dois itens que esta SPEC
so especificou continuam de fora, registrados aqui de forma transparente
como follow-up, nao bloqueiam o fechamento, a validacao do risco residual
do Copilot com git aninhado, e o cenario eval `V8_spokes`, que depende de
estender `evals/runner/driver.py` pra aceitar `cwd` parametrizado e
carregar skill fora de `agent/`, gap de harness ainda real, ver
"Cenario eval novo" acima. Ultima SPEC de desenho do nucleo da Fase 6 a
fechar, exatamente como a propria SPEC ja se declarava, dependia de
todas as anteriores com desenho fechado, condicao satisfeita nesta
sessao.
