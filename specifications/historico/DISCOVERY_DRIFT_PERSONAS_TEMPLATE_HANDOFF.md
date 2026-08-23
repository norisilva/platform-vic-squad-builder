# Handoff, discovery faseado de drift entre skills/agentes do template e o codigo real

Quarta e ultima versao deste ciclo, 2026-08-22. Discovery completo, as
tres fases mais a Tarefa Adicional fechadas. Historico das tres versoes
anteriores mora no git log deste arquivo, nunca apagado, so substituido.
Esta sessao rodou em paralelo a outra sessao fechando SPECs da Fase 6,
hub e spokes, ver "Coordenacao com sessao paralela" no fim.

## Resumo executivo

21 arquivos investigados, seis personas nucleo, tres agentes isolados,
doze skills de ferramenta e guardrail, mais a resolucao completa de
`projects/loja-virtual`. Tres SPECs novas,
[SPEC-045](specifications/SPEC-045-loja-virtual-artefato-regenerado.md),
[SPEC-046](specifications/SPEC-046-persistencia-board-em-dominios-yaml.md),
[SPEC-047](specifications/SPEC-047-handoff-por-veredito-reviewer-qa.md),
todas `corrigido`. Dezenas de correcoes de rumo isoladas, a maioria
texto de doutrina desalinhado do codigo real, um punhado de fixes reais
de comportamento onde o guardrail prometia mais do que o template
gerava. `pytest tests/ -q`, 252 testes, toda verde. Uma rodada de
revisao ceptica independente ja rodou sobre o trabalho de Fase A/B/Tarefa
Adicional e nao achou defeito real, ver
[REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md).
A Fase C ainda nao passou por essa revisao independente.

## Tarefa Adicional, `projects/loja-virtual`, SPEC-045

Deixou de ser editada a mao. `fixtures/loja-virtual/squad_config.source.json`
e a fonte unica versionada, regenerar e um comando so,

```bash
python scripts/squad_builder.py --config fixtures/loja-virtual/squad_config.source.json --target projects/loja-virtual
```

seguido de limpar `__pycache__`/`pipeline_report.json` que a propria
montagem gera como efeito colateral. `tests/test_loja_virtual_atualizada.py`
e a guarda de desvio permanente, roda em todo `pytest tests/ -q`.
**Qualquer mudanca em `template/` precisa regenerar `loja-virtual` antes
de rodar a suite**, aconteceu quatro vezes nesta sessao inteira, apos
SPEC-046, apos SPEC-047, e apos os fixes de Fase C, sempre confirmado
verde depois.

## Fase A, seis personas nucleo, SPEC-046

Bug de referencia fechado, campo `board` da entrevista agora persiste
em `metadata.board` de `DOMINIOS.yaml`. Assimetria de confianca real
entre GitHub e Jira corrigida em `vic-pm/SKILL.md` e `ROADMAP.md` apos
correcao apontada pelo dono do repositorio durante a implementacao,
github chama `gh` CLI direto com autenticacao da maquina, jira nunca
consulta nem grava sozinho, sempre delega ao humano com credencial
exportada no ambiente dele. Achados menores corrigidos em `vic-dev`,
`vic-reviewer`, `guardrails-qa-k6`, handoff `vic-biz` -> `vic-pm`
implementado dos dois lados, limpeza de `.tmp` do `vic-biz` corrigida
com TDD real.

## Fase B, tres agentes isolados, SPEC-047

`agente-vic-reviewer.md` parou de prometer "auditor proprio" que
`METODO.md` nunca definiu desde a criacao do arquivo. Regra de handoff
por veredito, nunca escrita em `code_review/METODO.md` nem
`qa/METODO.md`, fechada evidenciando a partir do texto ja existente em
`vic-dev/SKILL.md` e `vic-pm/SKILL.md`, cadeia dev -> reviewer -> qa ->
pm. Achado transversal, invariante 6 de `docs/AGENT_BOUNDARIES.md`,
"todo agente e persona declara a referencia a este documento", violado
nos 21 arquivos do escopo inteiro antes desta fase, corrigido nos tres
agentes de Fase B, **ainda pendente nos seis arquivos de Fase A e nos
doze de Fase C**, nunca foi fechado retroativamente, registrado aqui
pra quem priorizar isso no futuro nao precisar redescobrir.

## Fase C, doze skills de ferramenta e guardrail, sem SPEC nova

Todos os achados desta fase couberam em correcao de rumo isolada,
nenhum exigiu decidir onde persistir dado novo. `github-issue-sync` e
`guardrails-backend-construtor` sem achado proprio (construtor com uma
observacao de coordenacao com hub-e-spokes, ver secao seguinte).
`guardrails-qa-k6` ja tinha sido fechado antecipadamente durante a Fase
A, achado de `contexto_infra.ambiente_alvo` corrigido la, nao reaberto
aqui.

Correcoes de texto isoladas, `guardrails-setup` e
`guardrails-backend-construtor` paravam de oferecer `squad_config` como
fonte valida de `tipo_projeto`, esse arquivo ja foi apagado pelo
cleanup da pipeline no momento em que essas skills rodam, so
`metadata.tipo_projeto` de `DOMINIOS.yaml` sobrevive. `archunit-java`
tratava exclusao de regra de camada como pendencia futura quando as
quatro skills irmas ja tratam como decisao permanente, alinhado.
`archunit-springboot` instruia o agente a perguntar ao usuario sobre
incompatibilidade de versao, mecanismo que o proprio contrato do agente
isolado proibe, trocado por encerrar sem construir, mesmo padrao que
`archunit-java` ja usava. `checkstyle` afirmava derivar de
`google_checks.xml`, o template real e um Checker minimo proprio,
corrigido, e a promessa de quatro grupos de import corrigida pra
descrever os tres reais. `spotbugs` listava so tres das seis chaves de
contexto que o renderer aceita, `failThreshold`, a variavel central da
correcao historica de SPEC-003, estava faltando na lista. `comentarios`
listava quatro frases de preenchimento proibidas, o template bane
cinco, `apenas` estava faltando na doc. `BUG_ANALYSIS_HANDOFF.md`
tinha entrada stale, `render_spotbugs.py` ja nao reimplementa o bug de
merge de defaults nem grava saida parcial, corrigido com nota explicita
sem apagar o achado original.

Correcao de rumo, revisao ceptica independente de Fase C, 2026-08-22. O
fix de `spotbugs` acima consertou a lista de seis chaves de contexto em
`SKILL.md`, mas nao tocou o docstring do proprio `render_spotbugs.py`,
que continuava listando so cinco, sem `failThreshold`, a mesma variavel
central que motivou a correcao inteira. Duas fontes descrevendo o
mesmo contrato dentro do mesmo commit que se propos a fechar justamente
esse tipo de drift. Achado durante a revisao independente registrada em
`REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md`, corrigido na hora
a pedido do dono do repositorio, docstring agora lista as seis chaves
reais. `projects/loja-virtual` regenerada de novo, `pytest tests/ -q`
confirmado verde apos o fix.

Correcoes de comportamento real, com TDD, teste vermelho confirmado
antes de cada fix. `pmd-ruleset.xml.tmpl` prometia tres regras de
excecao no `SKILL.md`, `EmptyCatchBlock` (ja incluida via categoria
inteira), `AvoidCatchingGenericException` e
`AvoidThrowingRawExceptionTypes` (ausentes), as duas ultimas
adicionadas. `checkstyle-naming.xml.tmpl` prometia casing de "variavel"
de forma generica mas so fiscalizava variavel local, `MemberName` e
`ParameterName` adicionados, `SKILL.md` atualizado pra citar campo e
parametro explicitamente. `checar_comentarios.py.tmpl` prometia
reprovar bloco "vazio ou so com pontuacao", o regex so removia espaco e
asterisco, blocos tipo `...` ou `!!!` passavam, regex estendido.

## Achados registrados, nao resolvidos de proposito

- `docs/AGENT_BOUNDARIES.md`, invariante 6, pendente em 18 dos 21
  arquivos, ver Fase B acima.
- Persistencia do resultado de `squad_qa_setup.py` dentro da squad
  instanciada, mesmo padrao estrutural do bug de `board`, registrada
  como decisao nao tomada em SPEC-046.
- `node_backend` citado em `guardrails-qa-k6/SKILL.md` e no catalogo de
  QA como `tipo_projeto_aplicavel` valido, mas ausente de
  `TIPOS_PROJETO_VALIDOS`, achado durante Fase A, nunca investigado a
  fundo.
- `render_nomenclatura.py` continua na lista de pendencias de
  `BUG_ANALYSIS_HANDOFF.md`, mesmo padrao de merge de defaults e
  escrita nao atomica que `render_spotbugs.py` ja teve mas nunca foi
  reverificado nesta rodada.
- `guardrails-backend-construtor/SKILL.md` assume modelo monorepo
  multi-modulo, um `.squad/code_review/` compartilhado entre varios
  `pom.xml`. Quando hub-e-spokes existir de fato, cada spoke tem o
  proprio `.squad/code_review/` e o proprio agente isolado, esta skill
  provavelmente precisa revisao nesse desenho. Nao decidido aqui,
  trabalho da Fase 6, so registrado pra sessao paralela cruzar quando
  chegar la.

## Coordenacao com sessao paralela

`specifications/README.md` editado por esta sessao quatro vezes ao
longo do ciclo inteiro, releitura do arquivo antes de cada escrita
confirmou consistencia com o disco em todas as quatro. Nenhuma SPEC de
Fase 6 foi editada por esta sessao. `metadata.board`
(SPEC-046) continua aditivo em relacao a `metadata.github_project_number`
que SPEC-039 reserva no mesmo bloco `metadata`. Observacao nova desta
rodada sobre `guardrails-backend-construtor` e modelo monorepo versus
hub-e-spokes, registrada na secao anterior, nao decidida.

## Se alguem retomar este discovery no futuro

Nao ha proxima fase agendada, as 21 arquivos originais mais a Tarefa
Adicional estao cobertos. Trabalho pendente conhecido, na ordem que
faz mais sentido priorizar,

1. Fechar invariante 6 de `AGENT_BOUNDARIES.md` nos 18 arquivos
   restantes, mecanico, uma linha por arquivo.
2. Decidir e implementar persistencia do resultado de
   `squad_qa_setup.py`, mesmo padrao ja resolvido pra `board`.
3. Rodar revisao ceptica independente sobre a Fase C, mesmo padrao que
   ja validou Fase A/B/Tarefa Adicional.
4. Investigar `node_backend` e reverificar `render_nomenclatura.py`.
