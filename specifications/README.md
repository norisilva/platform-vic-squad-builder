---
proposito: indice completo das especificacoes do ecossistema squad-consultor, cobrindo correcoes da Fase 0 (guardrails java) e planejamento das Fases 1 a 4 (decomposicao da Fabrica)
formato: cada arquivo SPEC-NNN e uma unidade de trabalho fechada, prosa compacta, campos fixos, pensada para leitura e execucao por agente, nao para consumo humano
---

# Indice de especificacoes

## Fase 0: Correcoes do Subsistema de Guardrails Backend Java

| id | titulo curto | severidade | status |
|---|---|---|---|
| [SPEC-001](SPEC-001-tokenizer-text-block.md) | tokenizer de comentarios corrompe checagem apos text block | bloqueante | corrigido |
| [SPEC-002](SPEC-002-advisors-consulta-ambigua.md) | consulta ao ADVISORS.yaml e protocolo de conflito indefinidos | bloqueante | corrigido |
| [SPEC-003](SPEC-003-spotbugs-config-quebrada.md) | guardrail SpotBugs quebra build e nao implementa regra de severidade | alto | corrigido |
| [SPEC-004](SPEC-004-hooks-inativos-fronteira-dominio.md) | documentacao afirma hook ativo que nunca existe | alto | corrigido |
| [SPEC-005](SPEC-005-catalogo-archunit-orfao.md) | catalogo promete checagem de camada que nenhuma skill cumpre | medio | corrigido |
| [SPEC-006](SPEC-006-pmd-doc-contraditoria.md) | SKILL.md do PMD contradiz a si mesmo sobre regra removida | medio | corrigido |
| [SPEC-007](SPEC-007-pmd-plugin-silencioso-java21.md) | maven-pmd-plugin obvio resolve motor PMD 6, silencio total contra Java 21+ | bloqueante | risco aceito |

## Fase 1: Decomposicao do Operador

| id | titulo curto | status |
|---|---|---|
| [SPEC-010](SPEC-010-agente-squad-montador.md) | Agente squad-montador, definicao e limites | corrigido |
| [SPEC-011](SPEC-011-agente-squad-cards.md) | Agente squad-cards, definicao e contrato de saida | corrigido |
| [SPEC-012](SPEC-012-decomposicao-pipeline.md) | Decomposicao da pipeline em scripts independentes | corrigido |
| [SPEC-013](SPEC-013-renomeacao-triagem.md) | Renomeacao squad-consultor para squad-triagem | corrigido |
| [SPEC-024](SPEC-024-mapa-fronteiras-agentes.md) | Mapa de fronteiras de todos os agentes | corrigido |
| [SPEC-025](SPEC-025-heranca-resolvedor-hooks.md) | squad_builder.py precisa herdar o resolvedor de hooks de squad_pipeline.py | corrigido |
| [SPEC-026](SPEC-026-drift-squad-operador.md) | Referencias orfas a squad-operador e nome divergente de squad-cards | corrigido |
| [SPEC-027](SPEC-027-installer-tools-infer.md) | instalar.py nao converte infer nem formata tools no padrao Claude Code | corrigido |

## Fase 2: Agente de Setup de Reviewer

| id | titulo curto | status |
|---|---|---|
| [SPEC-014](SPEC-014-contrato-reviewer-setup.md) | Contrato de interface do squad-reviewer-setup | corrigido |
| [SPEC-015](SPEC-015-extracao-logica-reviewer.md) | Extracao da logica de montagem de guardrails para a Fabrica | corrigido |
| [SPEC-016](SPEC-016-protocolo-invocacao-reviewer.md) | Protocolo de invocacao do squad-reviewer-setup | corrigido |
| [SPEC-028](SPEC-028-guardrails-orfaos-reviewer-setup.md) | Guardrails nomenclatura e comentarios fora do RENDERERS do reviewer-setup | corrigido |

## Fase 3: Agente de Setup de QA

| id | titulo curto | status |
|---|---|---|
| [SPEC-017](SPEC-017-agente-qa-setup.md) | Definicao do agente squad-qa-setup | corrigido |
| [SPEC-018](SPEC-018-catalogo-skills-qa.md) | Catalogo de skills guardrails-qa-* para o template | corrigido |
| [SPEC-019](SPEC-019-contrato-interface-qa.md) | Contrato de interface qa_context.json e qa_report.json | corrigido |
| [SPEC-020](SPEC-020-skill-guardrails-qa-k6.md) | Primeira skill concreta de QA, guardrails-qa-k6 | corrigido |

## Fase 4: Governanca Meta

| id | titulo curto | status |
|---|---|---|
| [SPEC-021](SPEC-021-ledger-ecossistema.md) | Ledger simplificado do ecossistema da Fabrica | corrigido |
| [SPEC-022](SPEC-022-catracas-meta.md) | Catracas de fase do projeto | corrigido |
| [SPEC-023](SPEC-023-documentacao-consolidada.md) | Documentacao arquitetural consolidada | corrigido |

## Fase 5: Descoberta de Negocio

| id | titulo curto | status |
|---|---|---|
| [SPEC-029](SPEC-029-agente-vic-biz-brd.md) | Persona vic-biz e formulario BRD deterministico | corrigido |
| [SPEC-030](SPEC-030-bre-bpmn-vic-biz.md) | Estagio 2, modelagem de processo BRE/BPMN, vic-biz | corrigido |
| [SPEC-031](SPEC-031-arquitetura-solucao-enxuta.md) | Estagio 3, arquitetura de solucao enxuta, 12-factor mais C4 Context, vic-arch | planejado |

Tres estagios encadeados, BRD primeiro, ja implementado, BRE/BPMN
dependente do BRD existir, so plano por enquanto, arquitetura de
solucao enxuta por ultimo, dependente dos dois primeiros, tambem so
plano. TOGAF ADM completo descartado do escopo inteiro por nao passar
no criterio de reprodutibilidade, a maior parte das suas fases produz
prosa de julgamento, nao artefato deterministico, ficou so 12-factor
mais diagrama C4 Context, os dois genuinamente checaveis de forma
mecanica. SPEC-030 e SPEC-031 escritas com contrato de entrada e saida
ja fechado, formato de formulario, schema, script e teste planejado,
prontas pra execucao direta quando autorizadas, nenhuma decisao de
design pendente. As duas ja carregam secao "Fase de Revisao e
Hardening planejada" informada pelos tres achados reais que a auditoria
de hardening contra o `brd_parser.py` do Estagio 1 encontrou, injecao
de caractere especial em artefato de texto gerado, colisao silenciosa
de identificador, e excecao crua em vez de erro tratado, mesma classe
de risco que qualquer novo parser desta familia precisa verificar de
proposito antes de fechar como corrigido.

Ordem de execucao seguida, SPEC-001 primeiro, era o unico achado capaz
de mascarar violacao real em producao sem aviso algum, corrigido.
SPEC-002 em seguida, bloqueava qualquer execucao real da skill
guardrails-setup nova, corrigido. SPEC-004 adiantado na fila, decisao
de produto tomada, rota A, criar o hook de verdade, corrigido.
SPEC-003, SPEC-005 e SPEC-006 corrigidos, os dois ultimos diretamente
pelo usuario, so verificados por mim depois do fato. SPEC-007 surgiu ao
revisar o proprio teste de integracao real do PMD que o usuario
adicionou por conta propria, mesmo bloqueante quanto os outros, mas
fica como risco aceito por decisao explicita, nao corrigido.

Achado de severidade baixa original, contagem de teste real contra
Maven no resumo da sessao anterior estava errada, dez testes e nao
oito, ja nao se aplica mais, o guardrail PMD ganhou teste de integracao
real, `tests/test_guardrails_pmd_integration.py`, adicionado pelo
usuario. Foi exatamente revisando esse teste que o SPEC-007 apareceu.

SPEC-025, SPEC-026 e SPEC-027 nao vieram de planejamento previo, vieram
de revisao ceptica da propria entrega de SPEC-010, feita numa sessao sem
acesso ao historico da sessao que implementou aquela SPEC, so aos
arquivos em disco. Tres dos seis pontos levantados na leitura inicial se
provaram infundados depois de investigar a fundo, formato de frontmatter
diferente entre `agent/` e `template/.claude/agents/` e por design, dois
camadas com ciclos de vida distintos, referencia a
`docs/AGENT_BOUNDARIES.md` ja tem SPEC-024 cobrindo, e o formato de
`prompts/montar-squad.md` bate com a convencao. Os outros tres
sobreviveram a verificacao, rodei o comando real de instalacao contra
`instalar.py` e confirmei o bug de SPEC-027 no arquivo gerado, rodei
`python scripts/squad_builder.py --run-file` e confirmei que o arquivo
nao existe, o que motivou revisitar o criterio de saida de SPEC-012 e
abrir SPEC-025 para o risco especifico de regressao no resolvedor de
hooks, e grep no repositorio inteiro confirmou os quatro arquivos vivos
de SPEC-026 sem cobertura em spec nenhuma ate este ponto.

SPEC-011 a SPEC-017 implementadas em sessao unica seguinte a de
refinamento, todas com TDD real contra squad construida por
`squad_builder.py`, nunca mock. `scripts/pipeline_common.py` extraido
como nucleo compartilhado, `squad_builder.py` e `squad_cards_generator.py`
reusam o resolvedor de hooks, cumprindo SPEC-025 por construcao.
`squad_reviewer_setup.py` e `squad_qa_setup.py` seguem o mesmo formato,
mapa fechado de id de guardrail para renderer real, ignorados/erros
graciosos em vez de abortar o lote inteiro. Suite subiu de 127 para 149
testes, toda verde. SPEC-018 a SPEC-024, Fase 3 em diante mais o mapa de
fronteiras, continuam pendentes, fora do escopo pedido nesta rodada.

Achado critico durante SPEC-013, documentado em detalhe na propria SPEC,
o agente `squad-consultor` de fato instalado hoje em
`C:\Users\Windows 11\.claude\agents\squad-consultor.agent.md`, o que
qualquer sessao de Claude Code nesta maquina realmente invoca, e uma
versao de 200 linhas de um sistema de seis invariantes de convivencia
com camada global, completamente diferente do dispatcher simples que
este repositorio declara hoje em `agent/`. Nenhuma SPEC de 010 a 027
menciona esse vocabulario. Os fixtures em `fixtures/squad-saudavel/`
parecem ser snapshot da mesma versao antiga. A instalacao global esta
obsoleta em relacao ao working tree, so sera substituida quando alguem
rodar `python instalar.py --global-install` de novo. Reconciliar os dois
sistemas, ou confirmar que sao produtos paralelos legitimos, e decisao
do dono do repositorio, registrada e nao decidida nesta sessao.

Decisao tomada e executada na sessao de auditoria ceptica de SPEC-011 a
SPEC-027, Opcao A, aposentar o sistema de seis invariantes. Arquivo
global arquivado em
[docs/archive/squad-consultor-seis-invariantes-legado.agent.md](../docs/archive/squad-consultor-seis-invariantes-legado.agent.md)
antes da sobregravacao, `python instalar.py --global-install` rodado de
verdade, instalacao global conferida em disco batendo com o `agent/`
atual, seis arquivos, nenhum `squad-consultor.agent.md` sobrando.
Detalhe completo na secao "Correcao Posterior, Decisao Tomada e
Instalacao Global Reconciliada" de
[SPEC-013](SPEC-013-renomeacao-triagem.md).

SPEC-018 a SPEC-027 implementadas na sessao seguinte, "18 em diante".
`guardrails-qa-k6` saiu completo, catalogo, parser dedicado
`scripts/qa_guardrails_catalog.py`, SKILL.md, renderer e template,
testado inclusive com `node --check` real contra o JS gerado. Achado no
caminho, dois criterios "o parser existente ja da conta" e "o
scaffolding de pasta ja existe" eram falsos, corrigidos com
`scripts/qa_guardrails_catalog.py` novo e `template/.squad/qa/guardrails/`
criado, `squad_validator.py` ganhou `guardrails-qa-k6` em
`SKILLS_DE_FERRAMENTA`. Achado tambem, e mais serio, um bug real que a
propria sessao anterior introduziu, `squad_reviewer_setup.py` escrevia
`checkstyle.xml`/`pmd-ruleset.xml`/`spotbugs-config.xml` na raiz da
squad em vez de `.squad/code_review/guardrails/<ferramenta>/`, caminho
que os proprios SKILL.md sempre documentaram, corrigido no mesmo dia,
detalhe completo na secao "Correcao Posterior" de
[SPEC-014](SPEC-014-contrato-reviewer-setup.md).

`docs/AGENT_BOUNDARIES.md` e `docs/ARCHITECTURE.md` publicados,
`ECOSYSTEM_LEDGER.md` criado com historico retroativo de 25 entregas,
`docs/PHASE_GATES.md` e `scripts/phase_gate_validator.py` publicados e
rodados de verdade contra o repositorio, as quatro catracas de fase
abrem pelos criterios automaticos. SPEC-026 e SPEC-027, os dois achados
que sobraram sem cobertura na revisao anterior, corrigidos, incluindo
dois arquivos a mais que a leitura manual original nao tinha achado,
`template/.claude/skills/guardrails-setup/SKILL.md` e um comentario em
`evals/runner/driver.py`, ambos descobertos porque o proprio
`phase_gate_validator.py` novo rodou um grep real no repositorio
inteiro em vez de confiar na lista fixa da spec original.

Suite subiu de 149 para 197 testes, toda verde, `pytest tests/ -q`.
Nenhuma SPEC de 010 a 027 ficou pendente, so SPEC-007 permanece risco
aceito por decisao explicita do usuario, nunca corrigido de verdade.

Auditoria ceptica posterior, rodada contra o estado corrigido de 010 a
027 sem acesso ao historico das sessoes anteriores, so aos arquivos em
disco, confirmou as Resolucoes das dezessete SPECs revisadas e achou um
gap real, [SPEC-028](SPEC-028-guardrails-orfaos-reviewer-setup.md),
`nomenclatura` e `comentarios` prontas no template desde antes mas
nunca mapeadas no `RENDERERS` do reviewer-setup, corrigido no mesmo
dia. Suite subiu de 197 para 200 testes, toda verde.

Mesma sessao de auditoria, decisao tomada e executada sobre a
instalacao global desatualizada que SPEC-013 tinha registrado sem
decidir, Opcao A, aposentar o sistema de seis invariantes. Arquivo
global de 200 linhas arquivado em
[docs/archive/squad-consultor-seis-invariantes-legado.agent.md](../docs/archive/squad-consultor-seis-invariantes-legado.agent.md)
antes da sobregravacao, `python instalar.py --global-install` rodado de
verdade, instalacao global conferida em disco batendo com o `agent/`
atual. Detalhe completo na secao "Correcao Posterior, Decisao Tomada e
Instalacao Global Reconciliada" de
[SPEC-013](SPEC-013-renomeacao-triagem.md).

[SPEC-029](SPEC-029-agente-vic-biz-brd.md), primeiro passo de uma
camada nova, descoberta de negocio antes da squad rodar, gap real
identificado por comparacao direta contra `vic-pm` e `vic-arch`,
nenhuma persona ate entao cobria o trabalho de antes da feature
existir. Persona `vic-biz` publicada com formulario BRD deterministico,
parser proprio sem LLM na camada de validacao, testado contra squad
real construida por `squad_builder.py`. Suite subiu de 200 para 205
testes, toda verde. Rodada uma fase de revisao e hardening contra o
`brd_parser.py` recem publicado, tres achados reais confirmados por
reproducao direta, injecao de `|` corrompendo tabela markdown, colisao
silenciosa de slug apagando iniciativa diferente sem aviso, excecao
`UnicodeDecodeError` crua em vez de erro tratado, registrados na secao
"Fase de Revisao e Hardening" da propria SPEC, nao corrigidos nesta
rodada por pedido explicito de manter o escopo em plano e spec.
[SPEC-030](SPEC-030-bre-bpmn-vic-biz.md), Estagio 2, modelagem de
processo BRE/BPMN, publicada, `processo_parser.py` e
`render_bpmn_mermaid.py` reusam a separacao de `brd_parser.py`, mais
checagem de integridade de grafo, passo orfao, raia inexistente e id
duplicado viram `PENDENTE`. Os cinco itens que a propria SPEC listava
como checklist de hardening foram tratados de proposito desde a
primeira versao, nenhum deferido, diferenca deliberada em relacao ao
Estagio 1. Suite subiu de 205 para 223 testes, toda verde.
[SPEC-031](SPEC-031-arquitetura-solucao-enxuta.md), Estagio 3,
arquitetura de solucao enxuta, continua so plano completo, status
`planejado`, dependente deste Estagio 2, nao implementada ainda.

## Backlog rastreado, fora do escopo das especificacoes acima

**Invocacao ativa de advisor externo, `binding_kind: agent`.** Decisao
tomada durante a correcao de SPEC-002, deliberada e explicita, nao
esquecimento. O lado de consumo, como o agente isolado le o resultado
de uma consulta, ja fica resolvido por SPEC-002, sempre `Read` de
artefato ja materializado. O lado de producao, quem dispara a
invocacao real de um advisor externo quando a camada corporativa
preencher um binding do tipo `agent`, e onde grava o resultado, fica
deliberadamente indefinido por falta de um binding real pra desenhar
contra, especular sem esse dado concreto e desperdicio. Isso e um
requisito real do produto final, a squad agentica precisa poder
interagir com agente externo, nao uma feature descartada. Revisitar
assim que existir o primeiro binding real preenchido pela camada
corporativa, ou quando o produto precisar demonstrar essa integracao
antes disso. Detalhe completo na secao "Decisao de escopo" de
[SPEC-002](SPEC-002-advisors-consulta-ambigua.md).

**Deteccao de cruzamento de dominio quando os commits vem separados por
dominio.** Decisao tomada durante a correcao de SPEC-004. O hook
`commit-msg` instalado hoje so pega o cruzamento quando os dois
dominios sao staged juntos no mesmo commit, e a disciplina recomendada
desta squad e exatamente o oposto, commit por dominio, um commit por
vez. Redesenhar `staging_guard.py` pra comparar um commit novo contra o
campo `caminhos` de linhas de ledger antigas e decisao de design real,
como evitar bloquear pra sempre qualquer edicao futura legitima num
arquivo que um dia cruzou dominio uma vez, entao merece um caso real de
squad usando a excecao do ArchUnit em producao pra desenhar contra, nao
especulacao. Revisitar quando existir esse caso real. Detalhe completo
na secao "Escopo deliberadamente deferido" de
[SPEC-004](SPEC-004-hooks-inativos-fronteira-dominio.md).

**Guardrail PMD real contra Java 21+.** Decisao tomada durante a
revisao de SPEC-007, explicita, perguntada diretamente ao usuario, nao
esquecimento. `maven-pmd-plugin:3.21.2`, versao obvia de se pegar,
resolve motor PMD 6.55.0 por padrao, que nao le bytecode Java 21+ e
falha em silencio total, build passa sem nunca ter analisado nada.
Fixture de teste hoje roda contra `maven.compiler.release=17` pra
evitar o bug em vez de prova-lo corrigido, entao qualquer squad real
que integrar este guardrail contra o alvo que toda a documentacao
promete, Java 21 ou 25, ainda cai na mesma armadilha, sem aviso nenhum.
Fix real confirmado e documentado, subir o plugin pra 3.26.0 ou mais
recente. Revisitar quando o risco deixar de ser aceitavel. Detalhe
completo em [SPEC-007](SPEC-007-pmd-plugin-silencioso-java21.md).
