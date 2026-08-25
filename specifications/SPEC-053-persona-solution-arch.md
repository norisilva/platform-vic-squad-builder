---
id: SPEC-053
titulo: Persona vic-solution-arch e deck fundacional de cards, correcao de BUG-003
severidade: alto
status: corrigido
descoberto_em: 2026-08-25
corrigido_em: 2026-08-25
fase: 10
arquivos_afetados:
  - docs/BUG_TRACKER.md (BUG-003)
  - specifications/SPEC-031-arquitetura-solucao-enxuta.md (secao Correcao de Rumo)
  - template/.claude/skills/vic-solution-arch/SKILL.md (novo)
  - template/.claude/skills/vic-arch/SKILL.md (escopo clarificado)
  - template/.squad/management/DOMINIOS.yaml (persona nova, codono)
  - docs/AGENT_BOUNDARIES.md (setima persona)
  - scripts/squad_cards_generator.py (deck fundacional)
  - tests/test_squad_cards_generator.py (contrato de dominio expandido, teste novo)
  - fixtures/hub-simulado/, projects/loja-virtual/, fixtures/unico-migrado/ (regenerados)
---

## Objetivo

Corrigir BUG-003, achado durante o Dia 2 do plano de hardening
(`docs/MVP-HARDENING-PLAN.md`), roteiro 1, geracao de cards. O deck
fundacional que `squad-cards` entrega a uma squad recem-instanciada sai
enviesado inteiramente para qualidade de codigo, so cards de
`code_review` e `qa`, sem card nenhum de descoberta de negocio, desenho
de solucao ou governanca agile. Ao mesmo tempo, `vic-arch` acumula dois
papeis de natureza diferente, Tech Lead que fiscaliza a base de codigo e
Arquiteto de Solucoes que desenha o sistema em nivel macro antes do
codigo existir, sem persona propria pro segundo papel.

## Justificativa

`scripts/squad_cards_generator.py` so conhece dois dominios porque so
tem dois extratores, `extract_reviewer` e `extract_qa`, cada um lendo um
catalogo de guardrail materializado pelo `squad-montador`. Nenhum dos
dois catalogos cobre descoberta de negocio, desenho de solucao ou
planejamento agile, entao o manifesto nunca poderia conter esses cards
sem uma fonte nova. Ao mesmo tempo, `template/.claude/skills/vic-arch/SKILL.md`
descrevia arquitetura em sentido amplo, "voce e guardiao da arquitetura",
sem fronteira clara entre decisao macro de sistema e padrao de
implementacao dentro do codigo. As duas causas se combinam no mesmo
sintoma, deck fundacional que so fala de qualidade tecnica, nunca de
produto ou de solucao.

## Correcao de Rumo sobre SPEC-031

[SPEC-031](SPEC-031-arquitetura-solucao-enxuta.md) planejou os artefatos
de 12-factor e C4 Context nivel 1 dentro do escopo de `vic-arch`,
decisao explicita registrada na secao "Persona e dominio" daquele
arquivo, "sem persona nova". Esta SPEC reverte essa decisao depois do
achado de BUG-003, o vacuo real de descoberta de solucao no deck
fundacional so ficou visivel durante o hardening, exercitando o
manifesto contra squad de verdade, no planejamento original. Nenhum
arquivo dos listados em `arquivos_afetados` de SPEC-031 chegou a ser
implementado, entao a reversao nao desfaz codigo nenhum, so realoca
propriedade de escopo ainda no papel antes da implementacao comecar.
SPEC-031 nao foi apagada nem reescrita, ganhou secao "Correcao de Rumo"
propria apontando pra cá, mesmo padrao ja usado em
[SPEC-024](SPEC-024-mapa-fronteiras-agentes.md#depreciacao-2026-08-24)
pra registrar mudanca de doutrina sem perder o historico da decisao
original.

## Persona e dominio

`vic-solution-arch`, persona nova, Arquiteta de Solucoes. Escopo,
desenho de sistemas, arquitetura corporativa, C4 Model em qualquer nivel
que o desenho exigir, Contexto, Container ou Component, e integracoes
externas, contrato e protocolo entre servicos. Codona de
`.squad/planning/discovery/` junto com `vic-pm`, mesma pasta onde
`vic-biz` ja grava `brd.json` e `processo.json`, decisao herdada
diretamente do desenho original de SPEC-031, so troca `vic-arch` por
`vic-solution-arch` na lista de `codonos`.

`vic-arch` continua Tech Lead e Arquiteto de Software, sem mudanca de
caminho em `DOMINIOS.yaml`, ela ja possuia `.squad/management/`,
`{{DIR_SKILLS}}`, `{{DIR_DOCS_ARCH}}` e o `.squad/management/general-rules/`
onde mora `QUALITY_GATES.md`, fonte do DoR/DoD tecnico. A mudanca real e
de fronteira de responsabilidade, nao de caminho, `SKILL.md` dela ganhou
paragrafo explicito remetendo desenho macro pra `vic-solution-arch` e
mantendo pra si fiscalizacao das Catracas de Fase, auditoria de review e
padrao de implementacao.

`docs/AGENT_BOUNDARIES.md` ganha a setima linha na tabela "Personas do
Produto", mesmas colunas das outras seis, papel, ativacao, dominio
proprio, proibido.

## Deck fundacional de cards

`scripts/squad_cards_generator.py` ganha uma lista fixa de quatro cards
fundacionais, sempre presentes no `cards_manifest.json` de qualquer
squad instanciada, independente do conteudo dos catalogos de guardrail,
alem, nunca no lugar, dos cards de `code_review` e `qa` que os dois
extratores ja produziam.

| titulo | persona | dominio |
|---|---|---|
| Discovery & BPMN | vic-biz | business/discovery |
| Desenho de Solucao & Integracoes | vic-solution-arch | architecture/solution |
| Workflow, Roadmap & DoD/DoR de Produto | vic-pm | agile/governance |
| DoR/DoD Tecnico & Padroes base | vic-arch | architecture/code |

Os quatro dominios novos sao literais, sem correspondencia direta com
uma pasta unica de `DOMINIOS.yaml`, o card e ponto de partida de
trabalho, nao substituto da fronteira de escrita que so `DOMINIOS.yaml`
define. Cards de `code_review` e `qa` continuam saindo exatamente como
antes, extraidos do catalogo do tipo de projeto, este deck fundacional e
estritamente aditivo.

## Limites

- O deck fundacional nunca substitui nem remove card de `code_review` ou
  `qa`, so soma.
- `vic-solution-arch` nunca escreve codigo de producao, nunca fiscaliza
  Catraca de Fase, nunca audita revisao de PR.
- `vic-arch` continua proibida de tocar `ROADMAP.md` e Issue, mesma
  fronteira que ja tinha.
- Nenhum script novo de parser ou renderer C4 nasce aqui, isso continua
  trabalho futuro de SPEC-031 atualizada, esta SPEC so fecha a
  atribuicao de persona e o deck de cards.

## Criterio de Saida

- `cards_manifest.json` de qualquer squad instanciada contem os quatro
  cards fundacionais alem dos cards de guardrail extraidos.
- `tests/test_squad_cards_generator.py` cobre os quatro cards
  fundacionais por titulo, persona e dominio, teste escrito e confirmado
  vermelho contra o gerador antigo antes da correcao, disciplina de
  "Reproducao Isolada" do `docs/MVP-HARDENING-PLAN.md`.
- `template/.squad/management/DOMINIOS.yaml` do template com
  `vic-solution-arch` na lista de `personas` e como codono de
  `.squad/planning/discovery/`.
- `docs/AGENT_BOUNDARIES.md` com sete personas do produto.
- `fixtures/hub-simulado/`, `projects/loja-virtual/` e
  `fixtures/unico-migrado/` regenerados e batendo com as respectivas
  guardas de desvio.
- Suite completa `pytest tests/ -q` verde.

## Resolucao

`template/.claude/skills/vic-solution-arch/SKILL.md` criado espelhando a
estrutura real de `vic-pm/SKILL.md` e `vic-biz/SKILL.md`, frontmatter
`name`/`description`/`author`/`version`, secoes Dominio e guardrails,
Regras da persona, Fluxo de trabalho via ledger, Checkpoint de sessao,
Encerramento. `vic-arch/SKILL.md` ganhou paragrafo explicito remetendo
desenho macro pra `vic-solution-arch`, sem mudanca de dominio em
`DOMINIOS.yaml`, so de fronteira de responsabilidade em texto.
`DOMINIOS.yaml` do template ganhou a persona nova na lista e trocou
`vic-arch` por `vic-solution-arch` nos `codonos` de
`.squad/planning/discovery/`, exatamente a realocacao que
[SPEC-031](SPEC-031-arquitetura-solucao-enxuta.md) ja tinha desenhado, so
com o dono trocado. `docs/AGENT_BOUNDARIES.md` ganhou a setima linha na
tabela de Personas do Produto.

`scripts/squad_cards_generator.py` ganhou `get_foundational_cards()`, os
quatro cards fixos somados ao final de `all_cards`, depois dos cards de
`code_review` e `qa` que os dois extractors ja produziam, nunca no
lugar. `tests/test_squad_cards_generator.py` ganhou
`test_cards_generator_inclui_deck_fundacional`, confirmado vermelho
contra o gerador antigo antes da correcao, disciplina de "Reproducao
Isolada" do `docs/MVP-HARDENING-PLAN.md`, verde depois. A asserção de
dominio fechado do teste golden existente, antes so `("code_review",
"qa")`, virou `DOMINIOS_VALIDOS`, unindo os dois dominios de guardrail
aos quatro dominios fundacionais novos.

Achado real durante a implementacao, fora do desenho original desta
SPEC. O primeiro texto de `vic-solution-arch/SKILL.md` citava `` `src/` ``
como caminho literal numa frase solta e dentro de um bloco
`{{#if_hub}}`, o que `squad_validator.py` rejeita quando o diretorio nao
existe na raiz, caso do topo de um hub, e o que `squad_migrator.py`
tambem rejeita depois de migrar unico para hub, porque o dicionario de
patches pos-migracao dele so conhece as seis personas nucleo antigas,
nunca `vic-solution-arch`. Corrigido reescrevendo as duas mencoes sem
caminho literal entre crases, nunca estendendo o dicionario de patches
do migrador, correcao cirurgica de texto em vez de ensinar mais um
arquivo novo pro migrador. `squad_cards_generator.py` deixa
`cards_reviewer.json`/`cards_qa.json` gravados dentro do alvo quando
rodado direto contra um squad real, comportamento documentado desde
SPEC-011, por isso a demonstracao final deste BUG-003 rodou contra um
squad descartavel construido em pasta temporaria, nunca contra
`projects/loja-virtual` commitado.

`fixtures/hub-simulado/`, `projects/loja-virtual/` e
`fixtures/unico-migrado/` regenerados pelos tres comandos documentados
nas proprias guardas de desvio. A regeneracao tambem consertou de
carona tres falhas pre-existentes nao relacionadas a este BUG,
`test_hub_simulado_bate_com_pipeline_fresco`,
`test_loja_virtual_bate_com_build_fresco_do_template` e
`test_unico_migrado_bate_com_pipeline_fresco` vinham vermelhas desde o
commit anterior de BUG-002, que adicionou
`template/.squad/management/tools/tests/test_board_sync.py` sem
regenerar as fixtures. `pytest tests/ -q`, 382 testes, toda verde,
baseline desta sessao era 378 passando mais essas 3 falhas de drift
preexistente, suite ganhou o teste novo do deck fundacional.
