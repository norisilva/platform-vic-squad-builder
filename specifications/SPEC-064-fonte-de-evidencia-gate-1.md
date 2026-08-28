---
id: SPEC-064
titulo: Gate 1 do QUALITY_GATES.md ganha fonte de evidencia e teto de prova por fase, vic-arch para de cobrar prova medida de vic-solution-arch
severidade: medio
status: corrigido
descoberto_em: 2026-08-28
corrigido_em: 2026-08-28
fase: 10
arquivos_afetados:
  - template/.squad/management/general-rules/QUALITY_GATES.md (Gate 1 vira tabela numerada com fonte da evidencia, itens dos demais Gates numerados, regra nova de teto de prova)
  - template/.claude/skills/vic-arch/SKILL.md (passo de checagem antes de barrar Gate 1, exigencia de citar item numerado)
  - template/.claude/skills/vic-solution-arch/SKILL.md (regra de rotular estimativa, decisao fechada ou pendente)
  - fixtures/hub-simulado/, projects/loja-virtual/, fixtures/unico-migrado/ (regenerados)
---

## Objetivo

Corrigir uma barragem real de Gate 1 observada em sessao com o usuario, onde
`vic-arch` (via bloqueio a `vic-solution-arch`) recusou o desenho de solucao
exigindo contratos versionados, aprovacao formal de topologia, benchmark de
autoscaling e RPO comprovado por teste de failover. Nenhum desses itens
existe no checklist de Gate 1 de `QUALITY_GATES.md`, que so pede uma
estimativa de custo compativel com orcamento, nunca prova medida. A barragem
tambem nao citou nenhum item numerado do checklist, violando o proprio
"Protocolo de Reprovacao" da secao 6, que exige apontar Gate, Item, Evidencia
e Caminho.

## Justificativa

`QUALITY_GATES.md` junta, sob o mesmo dono `vic-arch`, itens que so o
artefato de `vic-solution-arch` pode responder (arquitetura alvo, topologia,
estimativa de custo) com itens que sao fato direto de repositorio que
`vic-arch` confere sozinha (contorno de proxy, artefato ja existente). Sem
marcacao explicita de qual e qual, `vic-arch` nao tem como distinguir "isso e
decisao de desenho, aceito estimativa" de "isso e fato que eu confiro
direto", e acaba cobrando de `vic-solution-arch` prova que so existe depois
que o codigo roda, benchmark medido, teste de carga, simulacro de failover,
coisas que pertencem ao Gate 3, nunca ao Gate 1.

## Mecanismo

Duas camadas, ambas dentro do que ja existia, nenhuma persona nova e nenhuma
mudanca de dono de Gate.

**Camada 1, estrutural.** Gate 1 de `QUALITY_GATES.md` vira tabela com quatro
colunas, Item numerado (1.1 a 1.5), Descricao, Fonte da evidencia (artefato
de `vic-solution-arch` ou repositorio conferido por `vic-arch`) e Prova
minima aceita. Os demais Gates ganham numeracao de item (2.1..2.5, 3.1..3.6,
4.1..4.6) so pra permitir citacao exata na barragem, sem mudar dono nem
criterio. Secao 1 ganha a regra nova "Teto de prova por fase", Gate 1 aceita
decisao de desenho e estimativa documentada, prova medida so cabe a partir do
Gate 3. Secao 6 (Protocolo de Reprovacao) passa a exigir que o Item citado
seja o numero, nao descricao solta.

**Camada 2, procedural.** `vic-arch/SKILL.md`, regra 4 (Catracas de fase)
ganha o passo, antes de barrar item de Gate 1, checar a coluna "Fonte da
evidencia", se aponta artefato de `vic-solution-arch` a prova e decisao e
estimativa, nunca pedir medicao, se aponta repositorio conferir direto.
`vic-solution-arch/SKILL.md` ganha regra 5, todo item do desenho que
alimenta o Gate 1 se rotula como estimativa, decisao fechada ou pendente de
confirmacao humana, pra `vic-arch` nao precisar adivinhar o peso da prova.

## Limites

- Gates 2, 3 e 4 continuam com o mesmo criterio e o mesmo dono, so ganharam
  numero de item pra citacao, nenhuma tabela de fonte de evidencia neles, a
  ambiguidade de fonte so existe na fronteira `vic-solution-arch` / `vic-arch`
  do Gate 1.
- Nenhuma persona nova, nenhuma mudanca em `DOMINIOS.yaml` nem em
  `AGENT_BOUNDARIES.md`, isso e ajuste de texto normativo e de prompt, nao de
  fronteira de escrita.
- Nao cobre o caso em que a propria `vic-solution-arch` declara o Gate
  bloqueado ou desbloqueado como conclusao formal, isso e desvio de dono ja
  coberto pelo fluxo existente dela, "grave linha tipo handoff pra vic-arch",
  fora do escopo desta SPEC.

## Criterio de Saida

- `QUALITY_GATES.md` versao 2.2, Gate 1 em tabela numerada 1.1 a 1.5 com
  coluna de fonte da evidencia, regra de teto de prova na secao 1, protocolo
  de reprovacao exigindo numero do item.
- `vic-arch/SKILL.md` versao 1.0.2 com o passo de checagem de fonte antes de
  barrar Gate 1.
- `vic-solution-arch/SKILL.md` versao 1.0.1 com a regra de rotulo de decisao.
- `fixtures/hub-simulado/`, `projects/loja-virtual/` e
  `fixtures/unico-migrado/` regenerados pelos tres comandos documentados nas
  guardas de desvio e batendo byte a byte.
- Suite completa `pytest tests/ -q` verde.

## Resolucao

`template/.squad/management/general-rules/QUALITY_GATES.md` teve a tabela do
Gate 1 reescrita com as quatro colunas, os demais tres Gates ganharam so
numero de item mantendo formato de checklist, secao 1 ganhou a regra "Teto de
prova por fase", secao 6 ganhou a exigencia de citar o item pelo numero.
`template/.claude/skills/vic-arch/SKILL.md`, regra 4, ganhou o paragrafo de
checagem de fonte antes de barrar. `template/.claude/skills/vic-solution-arch/SKILL.md`,
regra 5 nova, rotulo de decisao. `fixtures/hub-simulado/`,
`projects/loja-virtual/` e `fixtures/unico-migrado/` regenerados pelos tres
comandos ja documentados nos proprios guardas de desvio,
`gerar_fixture_hub_simulado.py`, `squad_builder.py --config
fixtures/loja-virtual/squad_config.source.json --target projects/loja-virtual`
e `gerar_fixture_unico_migrado.py`.
