---
proposito: indice completo das especificacoes do ecossistema squad-consultor, cobrindo correcoes da Fase 0 (guardrails java) e planejamento das Fases 1 a 6 (decomposicao da Fabrica e squad para microservicos)
formato: cada arquivo SPEC-NNN e uma unidade de trabalho fechada, prosa compacta, campos fixos, pensada para leitura e execucao por agente, nao para consumo humano
historico: a narrativa completa de correcoes de rumo, revisoes cepticas e decisoes de cada fase mora em specifications/historico/, este arquivo mantem so tabela de status e resumo curto por fase. Reorganizado assim por pedido explicito do usuario, pra nao gastar contexto lendo historico velho toda vez que o indice for consultado ou atualizado.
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

Resumo das Fases 0 a 5, suite de testes subiu de 127 pra 223 ao longo
dessas fases, `pytest tests/ -q`, toda verde. So SPEC-007 (risco aceito
por decisao explicita) e SPEC-031 (plano completo, implementacao nao
autorizada ainda) continuam sem status `corrigido`. Narrativa completa de
cada fechamento, revisao ceptica e correcao de rumo em
[historico/fase-0-a-5.md](historico/fase-0-a-5.md).

## Fase 6: Squad para Sistema em Microservicos

| id | titulo curto | status |
|---|---|---|
| [SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) | Fundamentos do discovery, causa raiz e descoberta de configuracao pelo IDE | corrigido |
| [SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md) | Vocabulario e taxonomia, hub, spoke, servico, malha | corrigido |
| [SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md) | Convivencia entre modelo hub e spokes e modelo de repositorio unico | corrigido |
| [SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) | Extensao de schema, DOMINIOS.yaml e LEDGER.jsonl ganham dimensao de servico | corrigido |
| [SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) | Mecanismo do hook de guarda, ledger do hub alcancado a partir de um spoke | corrigido |
| [SPEC-037](SPEC-037-guardrail-compartilhado-ci-spokes.md) | Distribuicao de guardrail compartilhado pra CI de cada spoke | corrigido |
| [SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) | Fluxo de montagem, montar hub e registrar spoke | corrigido |
| [SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) | Board multi repositorio, GitHub Projects e extensao do gerador Jira | corrigido |
| [SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md) | Validador de squad hub e spokes | corrigido |
| [SPEC-041](SPEC-041-fixture-simulacao-hub-e-spokes.md) | Fixture de simulacao, hub com spokes de mentira pra validar o desenho | corrigido |
| [SPEC-042](SPEC-042-extensao-vscode-companheira.md) | Extensao de VS Code companheira, camada deterministica pro modelo hub e spokes | em discovery |
| [SPEC-043](SPEC-043-migracao-repositorio-unico-para-hub.md) | Migracao, squad existente de repositorio unico virando hub e spokes | corrigido |
| [SPEC-044](SPEC-044-politica-merge-ledger-jsonl.md) | Documentacao afirma politica de merge union do ledger que nao existe no codigo | corrigido |

Discovery da Fase 6 fechou desenho completo pra squad cobrir sistema em
microservicos, hub sem codigo de producao mais N repositorios spoke
aninhados, cada um com git e CI proprios. Nucleo inteiro tem
implementacao real dentro deste repositorio, vocabulario da SPEC-033,
convivencia com o modelo de repositorio unico da SPEC-034, schema de
DOMINIOS.yaml e LEDGER.jsonl com dimensao de servico da SPEC-035, hook de
guarda entre spoke e hub da SPEC-036, guardrail compartilhado de CI da
SPEC-037, os tres fluxos de montagem da SPEC-038, board multi
repositorio da SPEC-039, validador de squad hub e spokes da SPEC-040 e
migracao de repositorio unico pra hub da SPEC-043, todos cobertos por
suite de teste propria e verde, `pytest tests/ -q`, 357 testes nesta
sessao.

SPEC-038 fecha os tres fluxos, montar hub, registrar spoke e montar
squad de repositorio unico. Fluxo 2, registrar spoke, foi a ultima peca
a fechar, `spoke_registrador.py` implementa o fluxo inteiro, confirmacao
de hub, escrita cirurgica em DOMINIOS.yaml, instalacao do hook de guarda
e adicao ao gitignore do hub, coberto por
`tests/test_spoke_registrador.py` e
`tests/test_squad_instantiator_if_hub.py`. SPEC-041 gerou
`fixtures/hub-simulado/` de verdade no disco, esqueleto do hub mais tres
spokes locais com git real cada um, atraves de
`scripts/gerar_fixture_hub_simulado.py`, guarda de desvio permanente em
`tests/test_hub_simulado_atualizado.py`. Duas pecas que essa mesma SPEC
especificou continuam pendentes de execucao, nao de desenho, o
procedimento de validacao do risco residual do Copilot contra git
aninhado abrindo o fixture nos dois clientes de IDE, e o cenario eval
V8_spokes cobrindo as checagens da SPEC-040 ponta a ponta contra squad
real gerada pelo fluxo, nunca so teste unitario sintetico.

SPEC-043 e o item de implementacao mais avancado da fase,
`squad_migrator.py` construido e testado ponta a ponta contra
`fixtures/unico-migrado/`, mas migracao real contra squad em producao
segue fora de escopo e nao autorizada por essa SPEC. Extensao de VS Code
companheira da SPEC-042 continua `em discovery`, desenho ainda nao
fechado. Board multi repositorio entre GitHub e Jira da SPEC-039 tem
implementacao real e testada contra fixture, `board_sync.py` roteando
card pro repositorio certo, servico opcional em `cards_manifest.json`, e
aplicando `gh project item-add`, status `corrigido`.

SPEC-040, validador de squad hub e spokes, e SPEC-044 tem
implementacao real ja feita e verde, status `corrigido`,
`squad_validator.py` ganhou deteccao de topologia e tres checagens
novas de spoke, `pytest tests/test_squad_validator_topologia.py
tests/test_squad_validator_hub_checks.py -q` com 16 testes, toda verde.
Numero da suite completa nao citado aqui de proposito, pertence ao
saneamento geral do repositorio, nao a esta SPEC especificamente, ver
paragrafo de saneamento no fim deste arquivo.

Esta fase ja passou por multiplas rodadas de revisao ceptica, interna e
por sessoes de IA sem acesso a conversa nenhuma, so aos arquivos em
disco, achando e corrigindo doutrina violada, atribuicao tecnica errada,
contradicao interna, erro de tempo verbal descrevendo codigo nao
implementado como se existisse, e uma formula matematica que duplicava
prefixo. Cada achado esta documentado como nota de "correcao de rumo"
dentro do proprio arquivo afetado, nunca apagado. Narrativa completa de
cada rodada em
[historico/fase-6-microservicos.md](historico/fase-6-microservicos.md).
Prompt de revisao pronto pra proxima rodada em
[REVISAO_SESSAO_HUB_SPOKES_HANDOFF.md](../REVISAO_SESSAO_HUB_SPOKES_HANDOFF.md),
na raiz do repositorio.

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

## Fase 7: Drift entre Doutrina do Template e Codigo Real

| id | titulo curto | status |
|---|---|---|
| [SPEC-045](SPEC-045-loja-virtual-artefato-regenerado.md) | projects/loja-virtual vira artefato gerado a partir do template, nunca mais editado a mao | corrigido |
| [SPEC-046](SPEC-046-persistencia-board-em-dominios-yaml.md) | campo board escolhido na entrevista nunca persistia dentro da squad instanciada | corrigido |
| [SPEC-047](SPEC-047-handoff-por-veredito-reviewer-qa.md) | regra de handoff por veredito nunca definida para agente-vic-reviewer e agente-vic-qa | corrigido |

Discovery faseado das seis personas nucleo, tres agentes isolados e doze
skills de ferramenta do template, comparando o que cada `SKILL.md`
afirma contra o que o codigo por tras de fato faz, ponto de partida um
bug de referencia ja confirmado em `vic-pm`, comando de board hardcoded
e campo de configuracao de Fabrica que nunca sobrevivia a instanciacao.
Fase A, as seis personas nucleo, fechada. Fase B, os tres agentes
isolados que as personas delegadas acionam, tambem fechada, dois
achados de doutrina incompleta corrigidos, "auditor proprio" prometido
por `agente-vic-reviewer.md` que `METODO.md` nunca definiu removido do
contrato, e regra de handoff por veredito nunca escrita nos `METODO.md`
de code review e QA, fechada em SPEC-047 evidenciada pelo texto ja
existente em `vic-dev/SKILL.md` e `vic-pm/SKILL.md`, nunca inventada do
zero. Achado adicional, invariante 6 de `docs/AGENT_BOUNDARIES.md`,
"todo agente e toda persona declara a referencia a este documento",
violado pelos 21 arquivos do escopo inteiro deste discovery antes desta
fase, corrigido nos tres agentes de Fase B, pendente nos 18 arquivos
restantes de Fase A e Fase C, registrado para nao virar achado
duplicado quando alguem chegar la. `projects/loja-virtual`, squad
instanciada uma vez ha muito tempo e mantida manualmente em sincronia
com o template desde entao, causa raiz de boa parte do drift achado,
resolvida por completo em SPEC-045 antes de fechar a Fase A, agora
artefato gerado sob demanda com guarda de desvio propria em
`tests/test_loja_virtual_atualizada.py`, regenerada de novo apos as
mudancas de Fase B. Fase C, as doze skills de ferramenta e guardrail,
tambem fechada, nenhum achado exigiu SPEC nova, todos correcao de rumo
isolada, doze arquivos corrigidos, tres deles com fix real de
comportamento alem de texto, `pmd-ruleset.xml.tmpl` ganhou duas regras
de excecao que o proprio `SKILL.md` ja prometia e o template nunca
tinha, `checkstyle-naming.xml.tmpl` ganhou checagem de casing de campo e
parametro alem de variavel local, `checar_comentarios.py.tmpl` passou a
detectar bloco de comentario so com pontuacao, nao so vazio, os tres com
teste novo provando vermelho antes da correcao. Discovery de drift entre
template e codigo real das 21 skills e agentes originalmente listadas
esta completo com o fechamento desta fase, as tres fases mais a Tarefa
Adicional de `projects/loja-virtual`. `pytest tests/ -q`, 252 testes,
toda verde. Narrativa completa em
[DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md),
na raiz do repositorio, revisao ceptica independente em
[REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md).

## Fase 8: Identidade de Marca e Documentacao Bilingue Vic

| id | titulo curto | status |
|---|---|---|
| [SPEC-048](SPEC-048-identidade-marca-vic-triade.md) | Identidade de marca Vic, VicFramework, VicEngine, VicPilot | corrigido |
| [SPEC-049](SPEC-049-excecao-acentuacao-doc-usuario-vic.md) | Excecao de acentuacao para documentacao de usuario final do produto Vic | corrigido |
| [SPEC-050](SPEC-050-localizacao-en-glossario-manutencao.md) | Localizacao em ingles da documentacao, glossario bilingue e framework de manutencao | corrigido |
| [SPEC-051](SPEC-051-redesenho-visual-docs-instalador-vic.md) | Redesenho visual da documentacao e do instalador, tema nautico nordico Vic | em discovery |

Segmentacao comercial decidida pelo usuario, squad-agentic-builder vira
marca Vic dividida em tres partes, VicFramework o template estrutural,
VicEngine o ecossistema de agentes e scripts que monta a squad,
VicPilot a extensao de VS Code companheira ja registrada em SPEC-042.
Mudanca so de comunicacao e marca, nenhuma funcionalidade, logica de
codigo ou arquitetura tecnica interna alterada. SPEC-048 fechou o
mapeamento da triade e executou o refino de nomenclatura no escopo
final autorizado, `README.md` na raiz, `docs/` inteiro, `installer-ui/`,
`instalar.py` e `instalar_gui.py`, `grep` recursivo confirma zero
ocorrencia residual do termo antigo nesses alvos. Escopo mais largo da
primeira versao, `ROADMAP.md`, `CHANGELOG.md`, `ECOSYSTEM_LEDGER.md`,
`.agents/rules/`, `copilot-instructions.md` na raiz, fica de fora por
decisao explicita do usuario, nao pendencia da SPEC, pode virar SPEC ou
item de execucao futuro. Fixtures e projects/loja-virtual continuam
fora por serem saida regenerada. SPEC-049 fechou excecao pontual a
regra global do usuario de nunca usar acento, valida so para
documentacao de usuario final do produto, execucao real de auditoria e
correcao PT-BR ja rodou sobre esse escopo. SPEC-050 fechou o cronograma
de quatro etapas para auditoria de acentuacao, glossario tecnico versus
marca e o plano de traducao para ingles, com a etapa 1 ja executada via
SPEC-049 e a regra de decisao do glossario tecnico fechada. Etapas 2
(materializar glossario como arquivo), 3 (traducao) e 4 (manutencao
continua) seguem sem execucao autorizada, ficam para SPEC ou item de
execucao futuro, isso nao bloqueia o fechamento do plano em si. SPEC-051
registra escopo e tres direcoes propostas para redesenhar a aparencia de
`docs/` e da interface grafica do instalador, `instalar_gui.py` mais o
projeto Angular em `installer-ui/`, no tema nautico nordico da marca,
com recomendacao registrada de combinar visual sobrio na documentacao
estatica e linguagem de jogo mais forte no instalador interativo,
decisao final de direcao de design ainda pendente do usuario, unica das
quatro que continua em discovery.

## Fase 9: Implementacao do VicPilot v1

| id | titulo curto | status |
|---|---|---|
| [SPEC-052](SPEC-052-implementacao-vicpilot-v1.md) | Scaffolding da extensao de VS Code VicPilot v1 | planejado |

Scaffolding do projeto TypeScript da extensao VicPilot, decisao de nome
e escopo v1 ja fechados em SPEC-042 e SPEC-048. Pasta vic-pilot/ nova na
raiz do repositorio, projeto independente de installer-ui/, cinco
modulos em src/, extension.ts, rootGuard.ts, dominiosTreeProvider.ts,
ledgerTreeProvider.ts e types.ts, todos com corpo vazio nesta rodada,
mais package.json, tsconfig.json, eslint.config.mjs em flat config,
.vscodeignore e .gitignore. npm install e npm run compile rodados e
limpos, npx eslint src achou e corrigiu um erro real de parametro nao
usado na mesma rodada. Escopo desta SPEC e estritamente o scaffolding
compilando, nenhuma logica real de leitura de DOMINIOS.yaml ou
LEDGER.jsonl ainda, isso fica para SPEC de implementacao subsequente.
Status planejado mantido por decisao do usuario, scaffolding criado e
compilando nesta rodada, mas a funcionalidade completa de v1 descrita
em SPEC-042 ainda nao esta implementada.

## Fase 10: Hardening do MVP

| id | titulo curto | status |
|---|---|---|
| [SPEC-053](SPEC-053-persona-solution-arch.md) | Persona vic-solution-arch e deck fundacional de cards, correcao de BUG-003 | corrigido |
| [SPEC-055](SPEC-055-board-sync-labels-tipo-status.md) | board_sync.py descarta labels de tipo e status na criacao de issue no GitHub | planejado |
| [SPEC-056](SPEC-056-perfis-dinamicos-copilot-instructions.md) | Selecao dinamica de perfil de instrucoes do Copilot conforme tipo de projeto | corrigido |
| [SPEC-057](SPEC-057-instalador-copilot-subagente-real.md) | instalar.py nunca habilitou o mecanismo real de subagente do Copilot nem migrou infer no ramo Copilot | corrigido |
| [SPEC-058](SPEC-058-handoff-sem-drama-squad-triagem.md) | squad-triagem generaliza o padrao Handoff sem Drama, elimina fallback condicional de delegacao | corrigido |
| [SPEC-059](SPEC-059-validacao-ao-vivo-subagente-copilot.md) | Validacao empirica ao vivo do subagente real no Copilot apos SPEC-057 e SPEC-058 | planejado |
| [SPEC-060](SPEC-060-instalador-golden-path-copilot.md) | Instalador adota golden path Copilot, default novo, fim da recomendacao cruzada e pos-instalacao que ensina o caminho | corrigido |
| [SPEC-061](SPEC-061-formato-copilot-para-personas-de-produto.md) | Personas de produto e utilitarios do template so nascem em formato Claude, Copilot nunca ganha agente nem skill nativa | planejado |
| [SPEC-064](SPEC-064-fonte-de-evidencia-gate-1.md) | Gate 1 do QUALITY_GATES.md ganha fonte de evidencia e teto de prova por fase, vic-arch para de cobrar prova medida de vic-solution-arch | corrigido |
| [SPEC-065](SPEC-065-soberania-humana-divergencia-personas.md) | Aviso destacado de soberania humana quando personas divergem, doc de usuario e UI do instalador | corrigido |
| [SPEC-066](SPEC-066-instalador-preparo-ambiente-github.md) | iniciar_gui.bat vira preparo de ambiente completo, pip, PATH, requirements, GitHub CLI e GITHUB_TOKEN, mesma ajuda no instalador visual | corrigido |
| [SPEC-067](SPEC-067-criar-estrutura-proposta-etapa2.md) | Instalador visual cria no disco a estrutura de pastas ilustrada na etapa Calado do Navio, nomes editaveis | corrigido |

Feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`, tres dias de
blindagem e correcao de bug antes do fim do MVP. BUG-003, achado no Dia
2 do roteiro de geracao de cards, expos deck fundacional enviesado
inteiramente para qualidade de codigo e vacuo de persona pro desenho
macro de solucao, `vic-arch` acumulando Tech Lead e Arquiteto de
Solucoes no mesmo papel. SPEC-053 fechou os dois lados, persona
`vic-solution-arch` nova, dona de C4 Model e integracoes externas, e
`scripts/squad_cards_generator.py` ganhando deck fundacional fixo de
quatro cards, alem, nunca no lugar, dos cards de `code_review` e `qa`
que ja existiam. Tratado como excecao deliberada e documentada ao
freeze de feature nova, decisao tomada explicitamente pelo dono do
repositorio durante a propria sessao de hardening, nao descumprimento
silencioso do protocolo. [SPEC-031](SPEC-031-arquitetura-solucao-enxuta.md)
recebeu secao "Correcao de Rumo" revertendo a decisao original de manter
esse escopo dentro de `vic-arch`, sem apagar o registro historico.
Detalhe completo em `docs/BUG_TRACKER.md`, entrada BUG-003.

SPEC-055 fecha o desenho de outro achado real de operacao, dessa vez contra
`board_sync.py`. `create_github_issue` so aplica o campo `servico` como label
de issue GitHub, os campos `type` e `status` que um `cards_manifest.json`
completo ja carrega hoje nunca chegam como label real, achado confirmado
tanto por leitura direta do codigo quanto por teste do dono do produto contra
o board de uma sessao real da iniciativa vendas atacado b2b patinetes.
Contrato dos dois campos fechado, mesmo padrao literal de `servico`, e desenho
de `create_github_issue` fechado depois de um painel de tres propostas
independentes mais sintese cetica, que descartou a solucao mais simples,
`gh label create --force`, por sortear cor nova no label a cada rodada,
defeito confirmado contra o codigo fonte real do GitHub CLI. Status
`planejado`, nenhuma linha de codigo escrita ainda, implementacao autorizada
so numa sessao seguinte.

SPEC-056 evolui outra feature ja existente, `.github/copilot-instructions.md`
que `squad_instantiator.py` ja grava em toda squad instanciada, hoje texto
fixo e igual pra qualquer projeto. Novo diretorio
`template/.github/copilot-profiles/` recebe dois perfis fonte, `default.md`
generico e `java-microservices-agentic.md` especifico pra stack Java
microsservicos Spring Boot, e `squad_instantiator.py` escolhe qual dos dois
grava como `.github/copilot-instructions.md` no alvo pelo valor de
`{{TIPO_PROJETO}}` ja coletado na entrevista, java_backend leva ao perfil
especifico, qualquer outro valor leva ao generico, removendo a pasta de
perfis do alvo final logo em seguida. Excecao deliberada ao feature freeze,
pedida direto pelo dono do produto durante a propria sessao de hardening,
mesmo precedente de SPEC-053. Status `corrigido`, teste novo dedicado verde,
fixtures `hub-simulado`, `unico-migrado` e `projects/loja-virtual` ainda
carregam o `.github/copilot-instructions.md` antigo ate a proxima rodada
autorizada dos respectivos geradores, mesma doutrina de SPEC-041 e
SPEC-045.

SPEC-057, SPEC-058 e SPEC-059 fecham juntas o achado real de operacao
por tras de dois travamentos reportados pelo dono do produto tentando
montar squad nova no Copilot noutra maquina, coordenador squad-triagem
nao delegando sozinho pros agentes especialistas, e squad-cards
recusando sincronizar cards no GitHub Issues por falta de coordenador
ativo. Investigacao de nove agentes, pesquisa contra documentacao
oficial do VS Code e relato de comunidade, mais reconciliacao cetica
contra uma correcao empirica feita numa sessao separada, achou a causa
raiz real, nao onde a correcao empirica apontava. `instalar.py`, ramo
Copilot, nunca migrou `infer` pros campos atuais `disable-model-invocation`
e `user-invocable`, e sobrescrevia `tools` de todo agente com um array
fixo sem o alias `agent`/`runSubagent` que a documentacao oficial exige
pra habilitar subagente real, delegacao automatica estava desligada por
construcao. SPEC-057 corrige o instalador, restrita a `squad-montador`
por decisao deliberada, `squad-entrevistador` conduz entrevista multi
turno, incompativel com o mecanismo de subagente real. SPEC-058
generaliza o padrao Handoff sem Drama, ja usado por `squad-montador`,
pro `squad-triagem`, rede de seguranca em prosa que funciona mesmo se o
mecanismo tecnico falhar, oito relatos de comunidade confirmam
instabilidade real da propria feature do lado Microsoft. SPEC-059 e
protocolo de validacao manual dentro de VS Code real, sem isso nenhuma
das duas correcoes anteriores tem prova empirica. SPEC-057 e SPEC-058
estao `corrigido`, implementadas e mescladas em main. SPEC-059 segue
`planejado` enquanto o protocolo manual dentro do VS Code nao termina,
primeira sessao ao vivo ja registrada no runsheet do repositorio de
teste descartavel.

SPEC-060 nasce dentro da validacao ao vivo de SPEC-059, decisao direta
do dono do produto depois da primeira sessao real de Copilot com
delegacao automatica funcionando. O instalador adota o conceito de
golden path, um unico caminho abencoado de inicio. Copilot vira a
opcao 1 e o default do menu, a recomendacao antiga de formato Claude
como universal morre, entra o aviso de que instalar num formato e usar
no outro cliente parece funcionar mas perde funcoes, e o fim da
instalacao vira aula guiada, no Copilot exigindo selecionar
`squad-triagem` no seletor do chat antes de qualquer conversa, com
prompt de exemplo real tirado de `demo/prompts_respostas_fabrica.demo`
e convite pra estudar `docs/index.html`. A semantica da escolha virou
junto nos tres lugares que carregavam copia da regra, `instalar.py`,
`instalar_gui.py` e a UI Angular, com o bundle `dist` recompilado na
mesma rodada. Status `corrigido`, doze testes novos em
`tests/test_instalar_menu.py` verdes.

SPEC-061 e achado novo, real, do proprio dono do produto rodando o
primeiro fluxo de ponta a ponta com Fabrica em formato Copilot, a squad
de produto que ela monta so nasce em formato Claude, mesma classe de gap
que SPEC-057 fechou pros seis agentes da Fabrica, so que agora na camada
de dezenove personas e skills de produto dentro de template/. Spec
inicial de proposito, sem plano de correcao fechado, a primeira pergunta
em aberto e se suporte experimental do proprio Copilot a .claude/skills,
achado na pesquisa de SPEC-057, ja resolve isso sozinho antes de
justificar duplicacao de formato.

SPEC-064 corrige uma barragem real de Gate 1 observada em sessao, vic-arch
recusando o desenho de vic-solution-arch exigindo contrato versionado,
aprovacao formal de topologia, benchmark de autoscaling e RPO comprovado por
teste de failover, nenhum desses itens existe no checklist de Gate 1 de
`QUALITY_GATES.md`, que so pede estimativa de custo, nunca prova medida. Gate
1 virou tabela numerada 1.1 a 1.5 com coluna de fonte da evidencia, artefato
de `vic-solution-arch` ou repositorio conferido por `vic-arch`, secao 1
ganhou a regra "Teto de prova por fase", Gate 1 nunca aceita cobranca de
prova medida, isso so a partir do Gate 3. `vic-arch/SKILL.md` e
`vic-solution-arch/SKILL.md` ganharam regras reciprocas de checagem de fonte
e rotulo de decisao. Status `corrigido`, `fixtures/hub-simulado/`,
`projects/loja-virtual/` e `fixtures/unico-migrado/` regenerados, suite
completa verde.

SPEC-065 nasce do mesmo achado, mas cobre o caso mais amplo que a correcao
mecanica de SPEC-064 nao alcanca, duas personas podem divergir em julgamento
tecnico mesmo depois da mecanica corrigida. Pedido direto do dono do
produto, aviso destacado em `docs/guia-do-usuario.html`, callout novo na
secao Cerimonias, e na UI do instalador, bloco `.sovereign-note` novo no
painel pos-instalacao Primeira Rota, avisando que a decisao final entre
personas divergentes e sempre humana, curadoria tecnica e soberania do
orquestrador humano, nunca se transfere pra IA. So texto doutrinario, nenhum
mecanismo novo. Status `corrigido`.

SPEC-066 fecha um buraco real de `iniciar_gui.bat`, que so garantia o
Python e saia fora, sem checar pip, sem ajeitar PATH, sem instalar as
dependencias de terceiros que o projeto e `template/` usam, e sem
preparar nada de GitHub, `gh` e `GITHUB_TOKEN`, que `board_sync.py`
exige. Pedido direto do dono do produto, oito itens numerados. O `.bat`
virou fluxo linear sem saida antecipada, as checagens de GitHub CLI e
GITHUB_TOKEN passam a rodar sempre, mesmo com Python ja instalado. Um
achado de bastidor durante a validacao manual, `for /f` misturando
aspas simples e duplas pra capturar saida do Python quebra o parser do
`cmd.exe` silenciosamente, corrigido trocando por arquivo temporario
mais `set /p`. `instalar_gui.py` e a UI Angular ganharam o mesmo reforco,
card "Ambiente Tecnico" no painel pos-instalacao, pro caso do operador
pular o `.bat`. Status `corrigido`, oito testes novos, suite completa
verde. Refinado na mesma rodada, checagem de token trocada por
`gh auth status` de verdade, e o teste de fogo mais o botao de abrir o
VS Code passaram a exigir ambiente ok ou opt-out explicito de GitHub CLI.

SPEC-067 acrescenta um botao na etapa Calado do Navio, "criar pra mim a
estrutura proposta", que materializa no disco a arvore ilustrativa de
raiz mais pastas filhas, deixando o operador renomear cada pasta antes
de criar. Esqueleto do exemplo escolhido fica fixo, so o nome muda.
Sanitizacao contra `..` e caminho absoluto, nunca escreve fora da raiz
escolhida. Status `corrigido`, seis testes novos.
