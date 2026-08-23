---
id: SPEC-045
titulo: projects/loja-virtual vira artefato gerado a partir do template, nunca mais editado a mao
severidade: alto
status: corrigido
descoberto_em: 2026-08-22
fase: 7
arquivos_afetados:
  - fixtures/loja-virtual/squad_config.source.json (novo, fonte unica versionada)
  - projects/loja-virtual/ (regenerado por completo a partir do template atual)
  - tests/test_loja_virtual_atualizada.py (novo, guarda de desvio permanente)
  - .gitignore (corrigido, pipeline_report.json passa a ser ignorado em qualquer profundidade)
---

## Objetivo

Resolver de vez a "Tarefa adicional" registrada em
[DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md)
antes desta SPEC existir. `projects/loja-virtual` era uma squad
instanciada uma vez, ha muito tempo, e mantida manualmente em sincronia
com `template/` a mao. Essa disciplina manual ja falhou de verdade,
documentado em `BUG_ANALYSIS_HANDOFF.md`, uma sessao concorrente do
Gemini apagou a pasta inteira mais quatro skills da Fabrica em silencio,
e a restauracao manual subsequente perdeu conteudo real, confirmado
nesta mesma sessao de discovery.

## Achado, verificado por mim mesmo

Grep completo do repositorio contra `*.py` e contra `tests/*.py` por
`loja-virtual` devolveu zero resultado antes desta correcao, nenhum
script de producao nem teste referenciava o caminho, ela nunca foi
fixture de teste automatizado, so exemplo estatico. `git log --oneline
--follow -- projects/loja-virtual` mostrou so dois commits tocando a
pasta desde a criacao, os dois renomes globais de produto, nunca uma
regeneracao real. `LEDGER.jsonl` tinha uma linha so, `src/` e `tests/`
so continham `.gitkeep`, confirmando que a squad nunca acumulou trabalho
real, e regenera-la por completo nao descarta historico nenhum.

`projects/loja-virtual/.squad/management/DOMINIOS.yaml`, antes desta
correcao, tinha o formato `versao: 1` / `atualizado_em` sem bloco
`metadata`, byte a byte identico ao que `TEMPLATE_DOMINIOS` de
`skills/squad-setup/scripts/scaffold-squad.py` gera, mecanismo separado
e mais antigo de instanciacao, hoje sem nenhuma referencia em codigo ou
teste do repositorio inteiro, confirmado por grep. O `template/` atual
usa `scripts/squad_instantiator.py` contra `template/`, que injeta
`metadata.tipo_projeto` e `metadata.github_repo_slug` de verdade.
`projects/loja-virtual` provavelmente nasceu de uma mistura dos dois
mecanismos, scaffold para o `.squad/` inicial, copia do template para as
personas em `.claude/skills/`. `scaffold-squad.py` fica fora do escopo
desta correcao, orfao mas nao removido aqui, candidato a discovery
proprio se algum dia for reativado.

Confirmado tambem, `projects/loja-virtual` nao tinha a persona `vic-biz`
de forma nenhuma, Fase 5, nunca propagada. `squad_validator.py` da copia
divergia do template em dezenas de linhas, sem o modulo compartilhado
`dominios_loader.py`, com `SKILLS_DE_FERRAMENTA` contendo so uma entrada
em vez de doze. Nenhum dos onze skills de guardrail existia na copia.
`vic-reviewer` e `vic-qa` da copia nao tinham a clausula "toda execucao
grava report", achado independente durante a Fase A deste mesmo
discovery, investigando `vic-reviewer/SKILL.md` e `vic-qa/SKILL.md`.

## Decisao tomada

`projects/loja-virtual` continua existindo como pasta versionada no git,
nao vira fixture descartavel de teste. Mantido porque
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md), Fase 6,
ja registra `projects/loja-virtual` como "fixture de teste do instalador
hoje" e futuro "exemplo do caso especial, repositorio unico", e
[SPEC-041](SPEC-041-fixture-simulacao-hub-e-spokes.md) cita
explicitamente o "mesmo espirito de `projects/loja-virtual`" como
modelo para o fixture novo de hub e spokes. Descontinuar a pasta
contradiria as duas SPECs da Fase 6, que este discovery nao tem
autoridade para revisar sozinho, ver `Coordenacao com Fase 6` abaixo.

O que muda e como ela e mantida. `fixtures/loja-virtual/squad_config.source.json`
passa a ser a fonte unica versionada, os mesmos valores de identidade
que ja apareciam em `evals/scenarios/feliz_defaults.yaml`, Nome Real do
Projeto "Loja Virtual", slug "acme/loja-virtual", `tipo_projeto`
"python_backend", mais `board` "none" desde a correcao de
[SPEC-046](SPEC-046-persistencia-board-em-dominios-yaml.md). Regenerar
depois de qualquer mudanca legitima em `template/` e um unico comando,

```bash
python scripts/squad_builder.py --config fixtures/loja-virtual/squad_config.source.json --target projects/loja-virtual
```

`squad_instantiator.py` copia por cima sem apagar arquivo que deixou de
existir no template, entao esse comando sozinho nao e suficiente se um
arquivo for removido do template no futuro, confirme a lista de "so no
committed, nao no build fresco" que `tests/test_loja_virtual_atualizada.py`
denuncia antes de aceitar a regeneracao como completa.

Nenhum script de producao existia para reconstruir `loja-virtual` antes
desta correcao, `squad_builder.py` ja cobria exatamente essa
necessidade sem precisar de script novo dedicado, reaproveitado como o
proprio texto da tarefa adicional sugeriu como primeira opcao.

## Guarda de desvio, escolhida no lugar de job periodico externo

`tests/test_loja_virtual_atualizada.py`, dois testes novos. O primeiro
builda uma squad fresca em `tmp_path` a partir da mesma
`squad_config.source.json` e compara, arquivo por arquivo, contra
`projects/loja-virtual` committada, byte a byte, ignorando so
`__pycache__`, `*.pyc`, `pipeline_report.json` e `.gitkeep`, os quatro
sao artefato de execucao ou placeholder de pasta vazia, nunca conteudo
de squad. O segundo confirma pontualmente que `metadata.tipo_projeto`,
`metadata.github_repo_slug`, `metadata.board` e a presenca de `vic-biz`
sobrevivem, reforco direto do achado de discovery.

Preferido a um job periodico externo porque este repositorio nao tem CI
nem pre-commit configurado na propria raiz hoje, confirmado, nenhum
`.github/workflows` nem `.pre-commit-config.yaml` existe fora de
`node_modules`. Um teste que roda em todo `pytest tests/ -q` normal e
gate mais forte que um job periodico que precisaria de infraestrutura
nova so para existir, e este repositorio ja roda a suite inteira a cada
correcao, disciplina que `BUG_ANALYSIS_HANDOFF.md` e o proprio metodo
deste discovery exigem.

## Efeito colateral corrigido, cache de bytecode commitavel por acidente

`projects/loja-virtual/.squad/management/tools/__pycache__/` e
`.../tools/tests/__pycache__/` existiam no disco antes desta correcao,
confirmado que nunca estavam rastreados no git, `git ls-files
projects/loja-virtual | grep pycache` vazio, mas sobreviviam como lixo
de execucao local nunca limpo. `template/.gitignore` ja existia com
`__pycache__/` e `*.pyc`, `projects/loja-virtual` nao tinha copia
propria desse arquivo. A regeneracao corrige isso, `.gitignore` proprio
agora existe em `projects/loja-virtual/`, copiado do template como
qualquer outro arquivo.

## Coordenacao com Fase 6, hub e spokes

Isto nao decide, e nao tenta decidir, a pergunta ainda aberta em
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md) sobre
`projects/loja-virtual` continuar sendo o exemplo principal ou passar a
ser o exemplo do caso especial quando a inversao de padrao do hub
fechar. Essa SPEC continua `planejado`, sessao paralela decide quando
chegar la. Esta correcao so garante que, enquanto isso nao fecha, a
pasta reflete o `template/` atual em vez de uma instanciacao congelada
de mais de um ano atras.

`metadata.topologia`, campo que
[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md) adicionou a
`squad_validator.py`, continua ausente em `metadata` de
`projects/loja-virtual/.squad/management/DOMINIOS.yaal` [sic, ver nota]
de proposito, `template/.squad/management/DOMINIOS.yaml` tambem nao tem
esse campo hoje, `squad_validator.py` ja trata ausencia como default
silencioso `"unico"`, retrocompativel, confirmado lendo
`montar_contexto()`. Quando SPEC-035 fechar a forma final do schema e o
template ganhar `metadata.topologia` de verdade, a proxima regeneracao
de `loja-virtual` a partir do comando acima ja traz o campo junto, sem
trabalho manual adicional, essa e exatamente a garantia estrutural que
esta SPEC entrega.

Nota, o path real e `DOMINIOS.yaml`, no ponto acima "DOMINIOS.yaal" e
erro de digitacao dentro deste paragrafo, mantido registrado aqui por
transparencia em vez de silenciosamente corrigido sem nota, igual a
disciplina que as SPECs de Fase 6 ja seguem para os proprios erros.

## Nota sobre SPEC-040, historica, nao editada retroativamente

[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md), status `corrigido`,
Blindagem item 6, lista
`projects/loja-virtual/.squad/management/tools/squad_validator.py` como
"segunda copia fonte, muda junto com a copia de template". Essa
premissa dependia de disciplina manual de quem editasse `template/`
lembrar de replicar a mudanca em `loja-virtual`, exatamente o tipo de
passo manual que essa SPEC-045 elimina por construcao, regenerar e um
comando, e `tests/test_loja_virtual_atualizada.py` falha alto se
alguem esquecer. Registrado aqui, na SPEC nova, porque SPEC-040 ja tem
status `corrigido` e este projeto nao edita retroativamente
specifications concluidas, mesma disciplina que SPEC-044 ja seguiu ao
corrigir um achado sobre `.gitattributes` sem reabrir a SPEC antiga que
mencionava o tema.

## Criterio de Saida

- `fixtures/loja-virtual/squad_config.source.json` criado, validado
  contra `squad_config_validator.py`, testado num alvo descartavel
  antes de tocar a pasta real.
- `projects/loja-virtual` regenerada por completo, `squad_builder.py`
  reportou `[PIPELINE OK]`, `squad_validator.py` interno aprovou 11
  verificacoes em 28 arquivos.
- `tests/test_loja_virtual_atualizada.py`, dois testes, vermelho
  confirmado contra o estado antigo antes da regeneracao, verde
  confirmado depois.
- `pytest tests/ -q`, 249 testes, toda verde, confirmado por mim mesmo
  apos a regeneracao completa.
- Nenhum arquivo real perdido na regeneracao, `LEDGER.jsonl` tinha uma
  linha so e `src/`/`tests/` so `.gitkeep` antes de comecar, confirmado
  antes de qualquer escrita.
