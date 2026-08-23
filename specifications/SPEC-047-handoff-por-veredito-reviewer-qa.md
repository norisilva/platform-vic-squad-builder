---
id: SPEC-047
titulo: Regra de handoff por veredito nunca definida para agente-vic-reviewer e agente-vic-qa
severidade: medio
status: corrigido
descoberto_em: 2026-08-22
fase: 7
arquivos_afetados:
  - template/.claude/agents/agente-vic-reviewer.md (corrigido, remove promessa de auditor proprio inexistente, ganha referencia a docs/AGENT_BOUNDARIES.md)
  - template/.claude/agents/agente-vic-reviewer-guardrails.md (corrigido, ganha referencia a docs/AGENT_BOUNDARIES.md)
  - template/.claude/agents/agente-vic-qa.md (corrigido, ganha referencia a docs/AGENT_BOUNDARIES.md)
  - template/.squad/code_review/METODO.md (corrigido, secao nova de regra de handoff)
  - template/.squad/qa/METODO.md (corrigido, secao nova de regra de handoff)
---

## Objetivo

Fechar dois achados da Fase B do discovery registrado em
[DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md),
ambos ja sinalizados durante a Fase A investigando `vic-reviewer/SKILL.md`
mas so confirmados e corrigidos agora, ao ler os tres agentes isolados
inteiros.

## Achado 1, "auditor proprio" nunca definido

`template/.claude/agents/agente-vic-reviewer.md` mandava "Siga
integralmente o metodo em `.squad/code_review/METODO.md`, incluindo a
execucao do auditor proprio." `template/.squad/code_review/METODO.md`
nunca menciona a palavra "auditor" em nenhuma linha, confirmado lendo o
arquivo inteiro, 14 linhas. Confirmado durante a Fase A, via `git show`
no commit anterior ao rename de produto, quando o agente ainda se
chamava `agente-brad-reviewer.md`, a clausula ja apontava pro mesmo
`METODO.md` que ja nascera sem essa definicao, nao e drift, e promessa
nunca cumprida desde a origem.

Correcao aplicada, removida a clausula "incluindo a execucao do auditor
proprio" do contrato do agente. Nao inventado mecanismo novo para
cumprir uma promessa cuja intencao original nao ha como recuperar sem
acesso a conversa que a escreveu, mesma disciplina de "nao presuma"
deste discovery inteiro. Se o dono do repositorio quiser um auditor
mecanico de segunda camada dentro do code review no futuro, e feature
nova, nao correcao de drift.

## Achado 2, regra de handoff por veredito nunca definida

Tanto `agente-vic-reviewer.md` quanto `agente-vic-qa.md` prometem, no
item 3 e item 4 do relatorio final respectivamente, "veredito, aprovado
ou reprovado, com o destino do handoff conforme o metodo." Nenhum dos
dois `METODO.md`, `code_review` ou `qa`, definia essa regra antes desta
correcao, confirmado lendo os dois arquivos inteiros. Contraste direto,
`agente-vic-reviewer-guardrails.md` ja enumera os proprios quatro ramos
com o tipo, de e para exatos de cada desfecho, prova de que o padrao de
deixar a regra explicita ja existe no repositorio, so nao foi aplicado
aos dois METODO.md mais antigos.

## Decisao tomada, evidenciada pelo proprio texto ja existente

Cadeia de handoff reconstruida a partir de tres pontas ja escritas no
repositorio, nenhuma inventada.

`vic-dev/SKILL.md`, passo 4, "Entrega pronta com suite verde, grave
linha tipo handoff para vic-reviewer com os caminhos tocados." Dev
entrega direto ao reviewer, revisao e o primeiro gate depois da
implementacao, nao QA.

`vic-pm/SKILL.md`, regra 2 e passo 6, "O Done definitivo e seu. So
feche apos linha de vic-qa aprovando a validacao." PM so fecha apos
aprovacao de QA especificamente, nao cita aprovacao de reviewer como
gate direto pra Done. Se review aprovado tambem virasse handoff direto
pra PM, PM teria dois gates independentes pra checar, mas o texto so
menciona um.

Juntando as duas pontas, a leitura mais consistente e sequencial, dev
entrega pro reviewer, reviewer aprovado entrega pro QA, QA aprovado
entrega pro PM fechar. Reviewer reprovado e QA reprovado voltam os dois
pro dev, mesmo padrao de "quem precisa agir recebe o handoff" que
`agente-vic-reviewer-guardrails.md` ja usa pros proprios quatro ramos.

Regra fechada, adicionada aos dois `METODO.md`,

- `agente-vic-reviewer`, aprovado, tipo `handoff`, de `vic-reviewer`,
  para `vic-qa`, detalhe resume achados e caminhos revisados.
- `agente-vic-reviewer`, reprovado, tipo `handoff`, de `vic-reviewer`,
  para `vic-dev`, detalhe cita os achados que bloqueiam.
- `agente-vic-qa`, aprovado, tipo `handoff`, de `vic-qa`, para
  `vic-pm`, mesma linha que `vic-pm/SKILL.md` ja espera ler para
  liberar o Done.
- `agente-vic-qa`, reprovado, tipo `handoff`, de `vic-qa`, para
  `vic-dev`, detalhe cita os cenarios que reprovaram.

## Achado 3, invariante 6 de AGENT_BOUNDARIES.md violado

`docs/AGENT_BOUNDARIES.md`, "Invariantes Transversais", item 6, "Todo
agente e toda persona declara no proprio `.md` a referencia a este
documento." `grep -l "AGENT_BOUNDARIES" template/.claude/agents/*.md
template/.claude/skills/*/SKILL.md` devolvia zero resultado antes desta
correcao, nenhum dos 21 arquivos do escopo deste discovery cumpria a
propria regra que `docs/AGENT_BOUNDARIES.md` declara para todos eles.

Corrigido nos tres agentes desta fase, `agente-vic-reviewer.md`,
`agente-vic-reviewer-guardrails.md` e `agente-vic-qa.md`, cada um ganha
uma linha "Fronteira canonica, `docs/AGENT_BOUNDARIES.md`". Escopo
completo do achado e maior que esta SPEC, as seis personas da Fase A ja
fechada e as doze skills de ferramenta da Fase C ainda pendente tambem
nao cumprem o invariante, registrado explicitamente no handoff para as
duas fases nao reabrir isso como achado novo quando encontrarem, e para
alguem fechar o gap nos 18 arquivos restantes quando priorizado.

## Criterio de Saida

- `agente-vic-reviewer.md` nao promete mais "auditor proprio".
- `template/.squad/code_review/METODO.md` e `template/.squad/qa/METODO.md`
  definem regra de handoff por veredito, com tipo, de e para exatos.
- Os tres agentes desta fase referenciam `docs/AGENT_BOUNDARIES.md`,
  achado do invariante 6 registrado como pendente nos 18 arquivos
  restantes, nao escondido.
- `projects/loja-virtual` regenerada apos estas mudancas de `template/`,
  `tests/test_loja_virtual_atualizada.py` continua verde.
- `pytest tests/ -q` toda verde apos a correcao completa.
