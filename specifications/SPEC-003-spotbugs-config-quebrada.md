---
id: SPEC-003
titulo: guardrail SpotBugs quebra o build por default de caminho errado e nao consegue implementar a propria regra de severidade documentada
severidade: alto
status: corrigido
descoberto_em: 2026-08-18
arquivos_afetados:
  - template/.claude/skills/guardrails-backend-spotbugs/scripts/render_spotbugs.py (default de excludeFilterFile)
  - template/.claude/skills/guardrails-backend-spotbugs/templates/spotbugs-config.xml.tmpl (bloco configuration colado no plugin)
  - template/.claude/skills/guardrails-backend-spotbugs/SKILL.md (linha 12, regra 1, e linha 22, diretorio de saida)
  - tests/test_guardrails_render_spotbugs.py (cobertura atual, so estrutural, nenhuma execucao real de mvn)
---

## Sintoma

Dois bugs confirmados rodando `mvn verify` de verdade contra um projeto
Maven Java 25 real com `spotbugs-maven-plugin:4.10.3.0` e
`findsecbugs-plugin:1.13.0`, colando o output do renderer sem alteracao
manual no `pom.xml`.

Bug 1, caminho errado do exclude filter. O default de
`excludeFilterFile` no renderer e o nome nu `spotbugs-exclude.xml`, sem
prefixo de diretorio. O SKILL.md manda gerar a saida em
`.squad/code_review/guardrails/spotbugs/`. Seguindo o contrato ao pe da
letra, `mvn verify` falha de saida, antes de rodar qualquer analise,
com `Could not find resource 'spotbugs-exclude.xml'`.

Bug 2, a regra 1 do SKILL.md promete "build falha em achado High ou
Medium, achado Low so reporta". O template so expoe `<threshold>`, sem
`<failThreshold>`. Testado nos dois extremos, `threshold=Medium`, o
default do template, descarta qualquer achado abaixo de Medium da
analise inteira, nunca aparece em lugar nenhum, nem como relatorio.
`threshold=Low` sozinho faz o build falhar em qualquer achado presente,
incluindo Low, contradizendo "Low so reporta". O goal `check` do
SpotBugs tem um parametro separado, `failThreshold`, nunca renderizado
pelo template atual, confirmado por busca vazia no diretorio inteiro da
skill. Confirmado que a combinacao `threshold=Low` mais
`failThreshold=Medium` produz exatamente o comportamento de dois
niveis prometido, mas essa combinacao nao existe hoje na config gerada.

Sem achado adicional, versao do plugin, `findsecbugs-plugin`,
`effort=Max`, `failOnError=true` e o goal `check` na fase `verify`
funcionam sem erro contra Java 25.

## Causa raiz

O guardrail SpotBugs foi construido e coberto so por teste estrutural,
que confere presenca de string no XML gerado, nunca por execucao real
do Maven contra o artefato produzido, diferente do que foi feito para
Checkstyle e PMD.

## Comportamento esperado

O output do renderer, colado sem edicao manual, deve compilar e rodar
com `mvn verify` sem erro de recurso ausente, e deve implementar a
regra 1 do SKILL.md exatamente como documentada, falha em High e
Medium, relatorio sem falha em Low.

## Plano de correcao

1. Mudar o default de `excludeFilterFile` em `render_spotbugs.py` para
   incluir o caminho completo relativo ao modulo,
   `.squad/code_review/guardrails/spotbugs/spotbugs-exclude.xml`, ou
   alternativamente documentar de forma explicita no SKILL.md que quem
   integra precisa reescrever esse valor antes de colar no pom.xml.
   Preferir a primeira opcao, o contrato atual e "trecho pronto para
   colar", reescrita manual obrigatoria quebra essa promessa.
2. Adicionar `failThreshold` como variavel de contexto no
   `spotbugs-config.xml.tmpl`, com default `Medium`, e mudar o default
   de `threshold` para `Low`, para que `<threshold>` capture todos os
   achados na analise e `<failThreshold>` decida qual severidade falha
   o build, reproduzindo o par testado nesta investigacao.
3. Atualizar a regra 1 do SKILL.md se o nome final dos parametros do
   contexto mudar.

## Criterios de aceitacao

- Novo teste de integracao real, seguindo o padrao ja usado em
  `test_guardrails_checkstyle_integration.py` e
  `test_guardrails_archunit_java_integration.py`, dois casos minimo,
  codigo com bug SpotBugs real de severidade Medium reprovando o build,
  e codigo limpo aprovando, usando a fixture `maven_runner` de
  `tests/conftest.py`.
- Terceiro teste real confirmando que um achado Low aparece no
  relatorio do SpotBugs mas nao derruba o build, exercitando a regra 1
  igual esta documentada.
- `mvn verify` limpo contra o output do renderer colado sem edicao
  manual, exclude filter resolvido sem erro de recurso ausente.
- `pytest tests/ evals/tests -q` continua totalmente verde.
