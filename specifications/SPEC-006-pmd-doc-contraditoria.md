---
id: SPEC-006
titulo: SKILL.md do guardrail PMD descreve regras removidas do PMD 7 como se estivessem ativas, contradizendo o proprio arquivo seis linhas abaixo
severidade: medio
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-18
arquivos_afetados:
  - template/.claude/skills/guardrails-backend-pmd/SKILL.md (linhas 13 e 15, secao Regras construidas, contra a linha 27, secao Artefatos)
  - template/.claude/skills/guardrails-backend-pmd/templates/pmd-ruleset.xml.tmpl (linha 37, artefato real, ja correto)
---

## Sintoma

A secao "Regras construidas" do SKILL.md, item 2, linha 13, lista
`ExcessiveMethodLength` maximo 60 linhas como regra ativa, e o item 4,
linha 15, lista `ExcessiveClassLength` tambem como regra ativa. A
secao "Artefatos", linha 27, do mesmo arquivo, diz corretamente que
"`NcssCount` substitui `ExcessiveMethodLength` e `ExcessiveClassLength`,
ambas removidas do PMD 7, achado real verificado contra o plugin Maven
durante o desenvolvimento deste guardrail". O artefato de fato gerado,
`pmd-ruleset.xml.tmpl` linha 37, esta correto, usa
`category/java/design.xml/NcssCount` com `methodReportLevel` e
`classReportLevel`. O bug e so na narrativa da secao "Regras
construidas", que nunca foi atualizada depois do achado real
documentado na secao "Artefatos".

## Causa raiz

O achado sobre `ExcessiveMethodLength` e `ExcessiveClassLength` terem
sido removidas no PMD 7 foi corrigido no template real e anotado na
secao "Artefatos", mas a secao "Regras construidas", escrita antes
desse achado, nunca foi revisada para casar com a correcao.

## Comportamento esperado

A secao "Regras construidas" deve nomear a regra que de fato roda,
`NcssCount`, com os mesmos limites numericos ja documentados, sem
mencionar `ExcessiveMethodLength` nem `ExcessiveClassLength` como se
fossem ativas.

## Plano de correcao

1. Reescrever os itens 2 e 4 da secao "Regras construidas" para citar
   `NcssCount` com `methodReportLevel` e `classReportLevel`, mantendo os
   valores numericos 60 e 1500 ja documentados na secao "Artefatos" e
   nos defaults de `render_pmd.py`.
2. Manter a nota da linha 27 como historico do achado real, apenas
   confirmar que ela nao contradiz mais o restante do arquivo apos a
   correcao do item 1.

## Criterios de aceitacao

- Grep por `ExcessiveMethodLength` e `ExcessiveClassLength` dentro de
  `guardrails-backend-pmd/SKILL.md` so retorna a linha historica que
  explica a remocao, nenhuma linha que descreva essas regras como
  ativas.
- `pytest tests/test_guardrails_render_pmd.py -q` continua verde, o
  teste ja cobre que essas duas regras nao aparecem no XML gerado.

## Resolucao

Corrigido diretamente pelo usuario, fora do fluxo de trabalho deste
agente. Itens 2 e 4 da secao "Regras construidas" agora citam
`NcssCount` com `methodReportLevel` e `classReportLevel`, mesmos
limites numericos, 60 e 1500, ja documentados. A nota historica da
secao "Artefatos" permanece intacta e agora nao contradiz mais o
restante do arquivo.

Criterios de aceitacao verificados por mim depois do fato. Grep por
`ExcessiveMethodLength` e `ExcessiveClassLength` no SKILL.md so retorna
a linha historica que explica a remocao no PMD 7, nenhuma linha
descrevendo essas regras como ativas. `pytest tests/test_guardrails_render_pmd.py -q`
verde, quatro testes.
