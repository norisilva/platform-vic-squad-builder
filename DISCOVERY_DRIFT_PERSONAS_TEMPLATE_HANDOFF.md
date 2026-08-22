# Handoff, discovery faseado de drift entre skills/agentes do template e o codigo real

Terceira versao, 2026-08-22, sobrescrita apos fechar a Fase B. Historico
completo das duas versoes anteriores, e o que cada uma encontrou, mora
no git log deste arquivo, nunca apagado, so substituido como o metodo
pede. Esta sessao roda em paralelo a outra sessao que continua o
trabalho da Fase 6, hub e spokes, em `specifications/`. As duas mexem no
mesmo repositorio ao mesmo tempo, ver "Coordenacao com sessao paralela"
no fim deste arquivo antes de commitar qualquer coisa.

## Fases fechadas ate aqui

**Tarefa adicional**, `projects/loja-virtual`, resolvida em
[SPEC-045](specifications/SPEC-045-loja-virtual-artefato-regenerado.md).
Deixou de ser editada a mao, `fixtures/loja-virtual/squad_config.source.json`
e a fonte unica versionada, regenerar e um comando so,
`python scripts/squad_builder.py --config fixtures/loja-virtual/squad_config.source.json --target projects/loja-virtual`,
seguido de limpar `__pycache__`/`pipeline_report.json` gerados como
efeito colateral da propria montagem. **Qualquer mudanca em `template/`
daqui pra frente precisa regenerar `loja-virtual` antes de rodar a
suite**, `tests/test_loja_virtual_atualizada.py` falha alto se alguem
esquecer, ja aconteceu duas vezes nesta sessao, apos SPEC-046 e depois
de novo apos SPEC-047, os dois ciclos regeneraram e confirmaram verde.

**Fase A**, as seis personas nucleo, fechada.
[SPEC-046](specifications/SPEC-046-persistencia-board-em-dominios-yaml.md)
fechou o bug de referencia, campo `board` agora persiste em
`metadata.board` de `DOMINIOS.yaml`, com a assimetria de confianca real
entre GitHub e Jira corrigida em `vic-pm/SKILL.md` e `ROADMAP.md`
depois de correcao apontada pelo dono do repositorio durante a propria
implementacao. Achados menores corrigidos direto em `vic-dev`,
`vic-reviewer`, `guardrails-qa-k6`, handoff `vic-biz` -> `vic-pm`
implementado dos dois lados, limpeza de `.tmp` do `vic-biz` corrigida
com TDD real.

**Fase B**, os tres agentes isolados, fechada.
[SPEC-047](specifications/SPEC-047-handoff-por-veredito-reviewer-qa.md).
`agente-vic-reviewer.md` prometia "execucao do auditor proprio" que
`.squad/code_review/METODO.md` nunca definiu desde a criacao do
arquivo, promessa removida do contrato em vez de mecanismo inventado
sem base real. Regra de handoff por veredito, "destino do handoff
conforme o metodo", nunca escrita em `code_review/METODO.md` nem
`qa/METODO.md`, fechada evidenciando a partir do texto ja existente em
`vic-dev/SKILL.md` (dev entrega ao reviewer) e `vic-pm/SKILL.md` (PM so
fecha apos aprovacao de QA), cadeia reconstruida sem inventar do zero,
dev -> reviewer -> QA -> PM, reprovacao em qualquer ponto volta ao dev.
`agente-vic-reviewer-guardrails.md`, investigado inteiro, sem achado
proprio, ja e o unico dos tres que documenta os proprios ramos de
handoff com precisao, virou o padrao usado pra fechar os outros dois.

Achado transversal novo, invariante 6 de `docs/AGENT_BOUNDARIES.md`,
"todo agente e toda persona declara no proprio `.md` a referencia a
este documento", violado pelos 21 arquivos do escopo inteiro deste
discovery, confirmado por `grep -l "AGENT_BOUNDARIES"` vazio contra
`template/.claude/agents/*.md` e `template/.claude/skills/*/SKILL.md`
antes desta fase. Corrigido nos tres agentes de Fase B. **Pendente nos
seis arquivos de Fase A, ja fechada, e nos doze de Fase C**, registrado
aqui pra quem continuar nao redescobrir do zero, so aplicar a mesma
linha "Fronteira canonica, `docs/AGENT_BOUNDARIES.md`" nos arquivos que
ainda faltam.

`pytest tests/ -q`, 249 testes, toda verde apos cada correcao desta
fase, confirmado por mim mesmo.

## Proxima fase, Fase C

Comeca a Fase C, as doze skills de ferramenta, guardrail e integracao,
ainda nao investigadas nesta sessao, exceto um item ja resolvido
antecipadamente.

- `template/.claude/skills/github-issue-sync/SKILL.md`
- `template/.claude/skills/guardrails-setup/SKILL.md`, ja lido por
  completo durante a Fase B enquanto investigava
  `agente-vic-reviewer-guardrails.md`, sem achado proprio confirmado
  ainda, mas nao tratado como fechado, aplicar as quatro perguntas de
  drift formalmente quando a Fase C comecar.
- `template/.claude/skills/guardrails-backend-construtor/SKILL.md`
- `template/.claude/skills/guardrails-backend-archunit-java/SKILL.md`
- `template/.claude/skills/guardrails-backend-archunit-springboot/SKILL.md`
- `template/.claude/skills/guardrails-backend-archunit-geral/SKILL.md`
- `template/.claude/skills/guardrails-backend-checkstyle/SKILL.md`
- `template/.claude/skills/guardrails-backend-pmd/SKILL.md`
- `template/.claude/skills/guardrails-backend-spotbugs/SKILL.md`
- `template/.claude/skills/guardrails-backend-nomenclatura/SKILL.md`
- `template/.claude/skills/guardrails-backend-comentarios/SKILL.md`
- `template/.claude/skills/guardrails-qa-k6/SKILL.md`, ja fechado na
  Fase A, achado de `contexto_infra.ambiente_alvo` corrigido, nao
  precisa reabrir, so as outras onze skills desta lista precisam da
  investigacao formal.

Pendencia adicional achada durante a Fase B, fora do escopo dos 21
arquivos mas vale registrar, `guardrails-qa-k6/SKILL.md` cita
`node_backend` como um dos tres `tipo_projeto_aplicavel` no catalogo,
`.squad/qa/CATALOGO_GUARDRAILS_QA.yaml` confirma o mesmo valor, mas
`node_backend` nunca aparece em `TIPOS_PROJETO_VALIDOS` de
`scripts/squad_config_constants.py`. Nao investigado a fundo, candidato
a achado real da Fase C quando chegar em `guardrails-qa-k6` de novo ou
em qualquer skill que cite `tipo_projeto_aplicavel`.

Mesmo metodo das duas fases anteriores, ler o arquivo inteiro, aplicar
as quatro perguntas de drift, corrigir na hora se for achado pequeno e
localizado, abrir SPEC nova se for estrutural, regenerar
`projects/loja-virtual` e rodar a suite inteira depois de qualquer
mudanca em `template/`, registrar achado por achado.

## Coordenacao com sessao paralela

`specifications/README.md` continua sendo editado pelas duas sessoes,
releitura do arquivo antes de cada escrita confirmou, nas duas vezes
desta fase, que a versao no disco batia com a ultima leitura, sem
conflito. Nenhuma SPEC de Fase 6 foi editada por esta sessao.
`metadata.board`, campo de SPEC-046, continua aditivo em relacao a
`metadata.github_project_number` que SPEC-039 da Fase 6 reserva no
mesmo bloco `metadata` de `DOMINIOS.yaml`, nenhuma colisao nova
apareceu nesta fase.
