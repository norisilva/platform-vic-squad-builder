---
id: SPEC-040
titulo: Validador de squad hub e spokes
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-040-validador-squad-hub-e-spokes.md (este arquivo)
  - template/.squad/management/tools/squad_validator.py (a estender, plano fechado, implementacao nao autorizada por esta SPEC)
  - projects/loja-virtual/.squad/management/tools/squad_validator.py (segunda copia fonte, muda junto com a copia de template, ver Blindagem)
  - template/.squad/management/README.md (tabela nova documentando as checagens de squad_validator.py, Fase 3)
  - template/.squad/management/DOMINIOS.yaml (nao editado de proposito, ver correcao de rumo desta linha no fim do arquivo)
  - tests/test_squad_validator_topologia.py (arquivo novo proposto, Fase 1, quando fechado)
  - tests/test_squad_validator_hub_checks.py (arquivo novo proposto, Fase 2, quando fechado)
---

## Objetivo

Especificar como `squad_validator.py`, hoje desenhado pra auditar squad
de repositorio unico, passa a reconhecer e auditar uma squad hub e
spokes. Depende de [SPEC-035](SPEC-035-schema-dominios-ledger-servico.md)
pro schema e de [SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) pro
que conta como spoke corretamente registrado.

## Nota de escopo, corrigida contra o codigo real

A regra de prefixo mais longo vence, que decide dono de caminho, nao mora
em `squad_validator.py`, mora em `staging_guard.py`, ver correcao de rumo
em [SPEC-035](SPEC-035-schema-dominios-ledger-servico.md). As checagens
novas abaixo continuam sendo estruturais, escopo certo de
`squad_validator.py`, mas o teste que confirma resolucao de dono por
prefixo com servico envolvido precisa rodar contra `staging_guard.py`,
nao contra este validador.

## Decisoes fechadas nesta revisao

**Primeira pergunta, como o validador detecta hub.** Fechado, campo novo
`metadata.topologia` dentro de `DOMINIOS.yaml`, valores literais aceitos
`hub` ou `unico`, mesmo par de valores que
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) ja fechou pra
variavel `{{TOPOLOGIA_REPOSITORIO}}` da entrevista, secao "Mecanica da
pergunta de default" daquele arquivo. Nao inferencia pela presenca de
subpasta com `.git` proprio.

```yaml
metadata:
  version: "1.0"
  last_updated: "auto"
  tipo_projeto: "microservicos"
  github_repo_slug: "..."
  topologia: "hub"
```

Justificativa. `DOMINIOS.yaml` ja e a fonte unica de propriedade de
caminho, comentario de topo do proprio arquivo, linha 1 a 3, fecha isso
pra dono de caminho individual. O mesmo principio de fonte unica se
aplica pra decidir a topologia da squad inteira, nao inventar uma segunda
fonte de verdade paralela que possa dessincronizar da declaracao, risco
que o proprio ADR-003 ja nomeia como principio geral de design deste
ferramental. Inferencia por disco tambem falha num caso real e nada raro,
hub recem montado sem nenhum spoke registrado ainda. O Fluxo 1 de
SPEC-038 monta o hub primeiro, spoke entra depois pelo Fluxo 2, nesse
intervalo o hub nao tem nenhuma subpasta com `.git` proprio, inferencia
por disco classificaria esse hub legitimo como repositorio unico, erro
ativo. Campo explicito nao tem essa lacuna, hub vazio de spokes ainda se
declara hub.

Essa decisao nao espera SPEC-035 fechar as proprias duas pendencias,
campo `servico` estruturado versus prefixo embutido, e formato de
`metadata.github_repo_slug`. Nenhuma das duas afeta `metadata.topologia`,
campo novo e independente, sem relacao com a forma que `caminho` ou
`github_repo_slug` tomam. Retrocompatibilidade por construcao, squad de
repositorio unico hoje, incluindo `projects/loja-virtual`, nao tem esse
campo, ausencia trata como `unico` por default silencioso dentro de
`montar_contexto`, nenhuma squad existente muda de comportamento. Valor
presente mas fora do par `hub` ou `unico` e erro estrutural real, gera
falha em `checar_dominios`, nunca um default silencioso, mesmo padrao que
o restante de `checar_dominios` ja usa hoje pra distinguir campo ausente
de campo malformado, comparar com o tratamento de `personas` ausente
versus `personas` nao textual.

**Segunda pergunta, relatorio por spoke ou veredito unico.** Fechado,
veredito unico pro validador inteiro, exatamente o formato que
`squad_validator.py` ja usa hoje, uma linha `[FALHA] caminho:numero
mensagem` por violacao, ou uma linha `[OK]` quando limpo. Nenhum formato
novo, nenhum agrupamento por spoke, nenhum modo JSON.

Justificativa. A secao Blindagem abaixo lista os pontos de contato reais
consumindo o formato de saida atual, quatro chamadores que so leem o
codigo de saida do processo, `pipeline_common.py` no hook de
pre-commit, `squad_builder.py` no estagio verify, `squad_pipeline.py` no
estagio verify_final, `evals/runner/verifiers.py` na funcao
`V7_validador`, mais nove testes reais que fazem assert direto na
substring `"[OK]"` dentro do stdout de algum script auditor deste
repositorio, dois deles contra o proprio `squad_validator.py`,
`tests/test_vic_biz_brd_parser.py` linha 192 e
`tests/test_vic_biz_processo_parser.py` linha 375, confirmado por
leitura direta dos dois arquivos nesta revisao. Nenhum dos consumidores
faz parsing estruturado por spoke, agrupamento ou secao, so codigo de
saida e presenca de substring. Trocar o formato pra uma estrutura por
spoke quebraria a substring `"[OK]"` nesses dois testes e arriscaria
qualquer chamador que reaproveite o mesmo padrao `[OK]` que outros sete
scripts auditores deste repositorio ja usam pra sinalizar sucesso de
CLI, confirmado por busca direta contra `tests/*.py` nesta revisao,
`test_boundaries_lint.py`, `test_ecosystem_ledger_validator.py`,
`test_guardrails_comentarios.py`, `test_intake_parser.py`,
`test_qa_context_validator.py`, `test_qa_guardrails_catalog.py` e
`test_vic_biz_render_bpmn_mermaid.py`.

Visibilidade por spoke continua disponivel sem formato novo, decisao de
desenho amarrada as tres checagens desta SPEC, ver Checagens novas
propostas abaixo. Cada mensagem de falha das checagens `spokes-orfaos`,
`spokes-gitignore` e `spokes-git` cita o nome do spoke explicitamente
dentro do proprio texto. Uma malha com dez spokes e dois quebrados
aparece como duas linhas `[FALHA]` nomeando os dois spokes especificos,
mesma leitura direta que qualquer uma das oito checagens ja existentes ja
oferece hoje.

## Perguntas a fechar

As duas perguntas originais fecharam nesta revisao, ver Decisoes
fechadas acima. Nenhuma pergunta de escopo interno continua aberta pra
`squad_validator.py`. Dois itens correlatos ficaram registrados fora do
escopo direto desta SPEC, checagem de hook instalado no spoke como quarta
acao de registro, ver Limites abaixo, e um gap real de I1 e I6 dentro de
`validar-squad.py` pra spoke aninhado, ver Blindagem abaixo.

## Checagens novas propostas, revisadas

Regra de deteccao de spoke, comum as tres checagens abaixo. Subpasta
direta de `RAIZ`, nome sem comecar com ponto, contendo `.git` proprio,
arquivo ou pasta. Deliberadamente nao recursivo, so filho direto do hub,
nunca aninhamento em qualquer profundidade. Decisao fechada aqui porque
esta revisao encontrou um risco real de inconsistencia, SPEC-036 desenha
o hook subindo a arvore a partir de dentro de um spoke ate achar qualquer
ancestral com `LEDGER.jsonl`, sem limite de profundidade fixado,
mecanismo que resolve caminho de baixo pra cima, de dentro do spoke
procurando o hub. Esta checagem resolve o problema oposto, de cima pra
baixo, do hub procurando spoke, e as duas fontes de vocabulario ja
fechadas, SPEC-033 definindo spoke como "repositorio de codigo
registrado", e SPEC-038 Fluxo 2 descrevendo "clonado como subpasta do
hub", leem as duas como filho direto, nenhuma sugere aninhamento em
varios niveis. Os dois mecanismos nao se contradizem porque resolvem
direcoes diferentes do mesmo grafo de pastas.

- `spokes-orfaos`. Para cada spoke encontrado no disco pela regra acima,
  confere se alguma entrada de `dominios` em `DOMINIOS.yaml` tem
  `caminho` comecando com `{nome_do_spoke}/`. Sem nenhuma entrada
  correspondente, falha ancorada em `ARQUIVO_DOMINIOS:1`, mensagem cita o
  nome do spoke, por exemplo `spoke servico-pagamento sem entrada
  correspondente em DOMINIOS.yaml, spoke orfao`.
- `spokes-gitignore`. Para cada spoke encontrado no disco, confere se
  `.gitignore` na raiz do hub contem uma linha correspondente ao nome do
  spoke. `.gitignore` ausente com pelo menos um spoke no disco tambem e
  falha. Falha ancorada em `.gitignore:1`, mensagem cita o nome do spoke.
- `spokes-git`. Para cada entrada de `dominios` cujo primeiro segmento de
  `caminho`, antes da primeira barra, nao e `.squad`, `.claude` nem
  `.github`, confere se aquele primeiro segmento existe como pasta com
  `.git` proprio. Existe mas sem `.git` proprio, falha ancorada em
  `{nome_do_spoke}/:1`, mensagem cita o nome do spoke e que virou pasta
  comum sem identidade de repositorio.

Item descartado desta lista, dominio apontando pra subpasta que nao
existe no disco, o antigo segundo item da lista original desta SPEC.
Achado desta revisao, isso ja e coberto integralmente pela checagem
estrutural existente `checar_dominios`, que ja testa `(RAIZ /
caminho).exists()` pra toda entrada, generico, sem depender de topologia
hub ou repositorio unico, `squad_validator.py` linha 210 a 214,
confirmado por leitura direta do arquivo. Um `caminho` do tipo
`servico-fantasma/src/` que nao existe no disco ja falha por essa
checagem hoje, com ou sem hub, nenhum codigo novo necessario. Entra so
como linha nova na tabela de documentacao da Fase 3, citando
explicitamente que essa cobertura ja existia antes desta SPEC.

## Compatibilidade com squad de repositorio unico

As oito checagens mecanicas que `squad_validator.py` ja faz hoje
continuam rodando sem nenhuma mudanca de comportamento pra squad de
repositorio unico, nenhuma delas le `contexto.topologia` nem
`contexto.spokes`. As tres checagens novas desta SPEC comecam com `if
contexto.topologia != "hub": return`, mesmo padrao ja usado por
`checar_personas` quando `contexto.dominios` e `None`, `squad_validator.py`
linha 228 a 229. Squad de repositorio unico sem o campo
`metadata.topologia`, incluindo toda squad ja instanciada hoje e o
fixture `projects/loja-virtual`, recebe `contexto.topologia` igual a
`unico` por default silencioso dentro de `montar_contexto`, as tres
checagens novas nunca rodam pra essas squads, zero falha nova aparece sem
nenhuma edicao em nenhum `DOMINIOS.yaml` existente.

## Fases de implementacao

Fatiamento no mesmo espirito de rigor que `docs/PHASE_GATES.md` ja
aplica ao roadmap da Fabrica, cada fase fecha um escopo nomeado antes da
proxima comecar, criterio de saida sempre verificavel, item sem rotulo e
checagem automatica por default, item com o rotulo Checagem manual exige
julgamento humano ou teste de integracao e nomeia o comando exato. Tres
fases, o escopo tecnico real desta SPEC nao sustenta um numero maior sem
fragmentar artificialmente checagens que compartilham a mesma regra de
deteccao de spoke.

### Fase 1, deteccao de topologia

Escopo. `Contexto` ganha dois campos novos, `topologia` com default
`"unico"` e `spokes`, lista de nomes de spoke encontrados no disco quando
`topologia` e `hub`. `montar_contexto` popula os dois logo apos carregar
`contexto.dominios`, mesmo ponto de insercao identificado nesta revisao,
entre as linhas 111 e 112 do arquivo atual. `checar_dominios` ganha uma
validacao nova, pequena, `metadata.topologia` presente mas fora do par
`hub` ou `unico` vira falha estrutural, campo ausente nunca vira falha.

Fica pra fase seguinte. As tres checagens novas em si, `spokes-orfaos`,
`spokes-gitignore`, `spokes-git`, essa fase so entrega a deteccao que
elas vao consumir, nenhuma delas entra no dict `CHECAGENS` ainda.

Criterio de saida.
- `contexto.topologia` e `contexto.spokes` existem e populam corretamente
  nos quatro cenarios, campo ausente, `hub` valido, `unico` valido, valor
  invalido. Checagem automatica, `pytest tests/test_squad_validator_topologia.py -q`,
  arquivo novo.
- Nenhuma das oito checagens existentes muda de comportamento pra squad
  de repositorio unico. Checagem automatica, `pytest
  tests/test_vic_biz_brd_parser.py tests/test_vic_biz_processo_parser.py
  tests/test_pipeline_e2e.py tests/test_squad_builder.py -q`, toda verde
  sem nenhuma edicao nesses quatro arquivos de teste.
- Valor invalido de `metadata.topologia` gera exatamente uma linha
  `[FALHA]` nova, ancorada em `DOMINIOS.yaml:1`, sem travar nenhuma outra
  checagem. Checagem manual, revisao humana da mensagem contra o padrao
  das mensagens ja existentes de `checar_dominios`.

### Fase 2, tres checagens estruturais novas

Escopo. `spokes-orfaos`, `spokes-gitignore` e `spokes-git` entram no
dict `CHECAGENS`, cada uma comecando com o retorno antecipado se
`contexto.topologia` nao for `hub`. As duas copias fonte do arquivo,
`template/.squad/management/tools/squad_validator.py` e
`projects/loja-virtual/.squad/management/tools/squad_validator.py`,
mudam juntas no mesmo commit, nunca uma sem a outra, ver item de risco 6
da Blindagem abaixo.

Fica pra fase seguinte. A tabela de documentacao das checagens, essa
fase so entrega o codigo, nao a documentacao.

Criterio de saida.
- As tres checagens novas cobertas por teste novo, hub sintetico
  construido em `tmp_path` com o mesmo padrao que
  `tests/test_staging_guard.py` ja usa pra `staging_guard.py`, casos, hub
  saudavel sem falha, spoke orfao, gitignore sem entrada, spoke sem
  `.git` proprio, cada um isolado. Checagem automatica, `pytest
  tests/test_squad_validator_hub_checks.py -q`, arquivo novo.
- `--check spokes-orfaos --check spokes-gitignore --check spokes-git`
  rodado direto contra a copia de `projects/loja-virtual` devolve `[OK]`
  sem falha nenhuma, prova que a ativacao condicional funciona contra
  squad real de repositorio unico. Checagem automatica, `python
  projects/loja-virtual/.squad/management/tools/squad_validator.py
  --check spokes-orfaos --check spokes-gitignore --check spokes-git`,
  resultado esperado `[OK] 3 verificacoes`. Comando aponta pra dentro da
  copia real de `projects/loja-virtual`, nunca pra copia de `template/`,
  porque `RAIZ` dentro de `squad_validator.py` resolve pela posicao do
  proprio arquivo executado, `parents[3]` de `__file__`, nunca pelo
  diretorio de trabalho corrente, `squad_validator.py` linha 23,
  confirmado nesta revisao rodando `Path(__file__).resolve().parents[3]`
  pras duas copias. Rodar a copia de `template/` nunca valida
  `projects/loja-virtual`, seja qual for o `cwd`, mesmo comportamento que
  os quatro chamadores reais ja respeitam hoje, sempre invocando a copia
  que mora dentro do alvo, nunca a copia de `template/` contra outro
  alvo.
- As duas copias fonte identicas na parte que esta SPEC toca, divergindo
  so no que ja divergia antes desta SPEC. Checagem manual, diff entre os
  dois arquivos revisado por humano.
- Mensagem de cada uma das tres checagens cita o nome do spoke
  explicitamente, decisao que fecha a segunda pergunta original sem
  formato de relatorio novo. Checagem manual, revisao humana das tres
  mensagens contra o texto proposto em Checagens novas propostas.

### Fase 3, documentacao das checagens de squad_validator.py

Escopo. Tabela nova em `template/.squad/management/README.md`, logo
apos a tabela existente "O que mora aqui", documentando as onze
checagens reais de `squad_validator.py`, as oito ja existentes mais as
tres desta SPEC, nome exato da chave em `CHECAGENS`, o que verifica, se a
linha reportada e real ou fixa em 1. Fecha o Criterio de Saida pendente
desde a correcao de rumo registrada mais abaixo neste mesmo arquivo,
nunca reaproveitando a tabela de `skills/squad-validation/SKILL.md`, que
documenta `validar-squad.py`, script diferente.

Fica pra fase seguinte. Nenhuma, ultima fase desta SPEC.

Criterio de saida.
- Tabela publicada, onze linhas, uma por chave de `CHECAGENS`, nome
  batendo exatamente com o dict real do arquivo fonte no momento da
  publicacao. Checagem manual, revisao humana linha a linha contra
  `squad_validator.py`.
- Frase explicita na nova tabela ou na secao que a introduz, afirmando
  que `squad_validator.py` e a skill `squad-validation` sao dois
  auditores separados, sem tabela compartilhada, mesma frase de
  blindagem desta SPEC, nao uma redacao nova independente. Checagem
  manual.
- Suite completa do repositorio verde depois da fase inteira fechar.
  Checagem manual, `pytest tests/ -q`.

## Blindagem contra confusao entre squad_validator.py e squad-validation

Regra permanente, reforcada aqui porque ja foi corrigida duas vezes no
historico deste repositorio, ver a secao "Correcao de rumo" mais abaixo
neste arquivo e `specifications/historico/fase-6-microservicos.md` linha
195 a 199. `squad_validator.py`, em
`template/.squad/management/tools/`, e a skill `squad-validation`, em
`skills/squad-validation/scripts/validar-squad.py`, sao dois scripts
completamente separados. Auditorias diferentes, publicos diferentes, sem
tabela compartilhada, sem dict `CHECAGENS` compartilhado.
`squad_validator.py` e instanciado dentro de toda squad montada, roda em
cada commit via hook de pre-commit, audita oito checagens hoje mais tres
estruturais novas desta SPEC, `pontos`, `ledger`, `dominios`, `personas`,
`identidade`, `corrupcao`, `bom`, `ascii`, mais `spokes-orfaos`,
`spokes-gitignore`, `spokes-git`. `validar-squad.py` nunca e copiado pra
squad alvo, roda so quando alguem invoca a skill `squad-validation`
manualmente de fora, audita os seis invariantes de convivencia I1 a I6
com a camada global, oito checagens proprias com nomes as vezes
parecidos mas implementacao diferente, so tres nomes coincidem em texto,
`dominios`, `ledger`, `personas`, e mesmo essas tres tem codigo
diferente entre os dois scripts. Esta SPEC estende exclusivamente o
primeiro, `squad_validator.py`, nenhuma linha de `validar-squad.py` muda
por causa desta SPEC.

Pontos de contato reais que uma implementacao futura desta SPEC precisa
preservar, verificados contra o codigo real nesta revisao, nao so contra
o levantamento anterior.

1. Caminho fixo `.squad/management/tools/squad_validator.py`, hardcoded
   identico em quatro chamadores reais, `scripts/pipeline_common.py`
   linha 45, dentro do hook de pre-commit gerado, `scripts/squad_builder.py`
   linha 44, estagio verify, `scripts/squad_pipeline.py` linha 80,
   estagio verify_final, `evals/runner/verifiers.py` linha 169, funcao
   `V7_validador`. Esta SPEC nao renomeia nem move o arquivo, o caminho
   continua identico depois das tres fases.
2. Contrato de codigo de saida, zero sucesso, diferente de zero falha, e
   o unico sinal que os quatro chamadores acima consomem.
   `pipeline_common.py` usa `set -e` no hook shell, `squad_builder.py`
   sai 4 quando `squad_validator.py` falha, `squad_pipeline.py` sai 8.
   Nenhuma fase desta SPEC muda esse contrato, checagem nova que falha
   continua so incrementando a lista `falhas` e retornando 1 no fim de
   `main`, mesmo fluxo de hoje.
3. Substring literal `"[OK]"` no inicio da linha de sucesso, hoje
   `squad_validator.py` linha 352. Consumida por assert direto em dois
   testes reais, `tests/test_vic_biz_brd_parser.py` linha 192 e
   `tests/test_vic_biz_processo_parser.py` linha 375, confirmado por
   leitura direta dos dois arquivos nesta revisao. `"[OK]"` tambem e
   convencao compartilhada por pelo menos mais sete scripts auditores
   deste repositorio, confirmado por busca propria contra `tests/*.py`
   nesta revisao, `test_boundaries_lint.py`,
   `test_ecosystem_ledger_validator.py`, `test_guardrails_comentarios.py`,
   `test_intake_parser.py`, `test_qa_context_validator.py`,
   `test_qa_guardrails_catalog.py` e `test_vic_biz_render_bpmn_mermaid.py`.
   A decisao de manter veredito unico, ver Decisoes fechadas acima,
   existe em boa parte por causa desse achado, mudar o prefixo de
   sucesso quebraria um padrao maior que o proprio `squad_validator.py`.
4. Nomes de checagem sao espaco proprio de `squad_validator.py`, nunca
   reaproveitar nome ja usado por `validar-squad.py` com sentido
   diferente. `validar-squad.py` ja tem uma checagem chamada `dominios`
   com comportamento proprio, `squad_validator.py` tambem, os dois nomes
   colidem em texto desde antes desta SPEC. As tres checagens novas
   desta SPEC, `spokes-orfaos`, `spokes-gitignore`, `spokes-git`, foram
   nomeadas evitando qualquer coincidencia com as oito chaves de
   `validar-squad.py`, `estrutura`, `dominios`, `ledger`, `personas`,
   `advisors`, `caminho-usuario`, `transito-unico`, `invocacao`.
5. `squad_validator.py` roda sem flag `--raiz`, `RAIZ` e fixo pela
   posicao do proprio arquivo dentro da squad instanciada,
   `squad_validator.py` linha 23. `validar-squad.py` exige `--raiz`
   explicito e tambem tem `--estrito`. Esta SPEC nao introduz `--raiz`
   nem `--estrito` em `squad_validator.py`, `contexto.topologia`
   continua resolvido a partir da mesma `RAIZ` fixa de hoje, nunca por
   argumento de linha de comando.
6. `squad_validator.py` existe em duas copias fonte reais,
   `template/.squad/management/tools/squad_validator.py`, a fonte de
   instanciacao, e `projects/loja-virtual/.squad/management/tools/squad_validator.py`,
   fixture de projeto de exemplo ja instanciado. As duas precisam mudar
   juntas em cada fase desta SPEC, ja registrado como criterio de saida
   da Fase 2 acima, risco real confirmado, as duas copias ja divergem
   levemente em numero de linha total hoje, antes mesmo desta SPEC.
7. `staging_guard.py` cita "squad_validator" como texto solto de ajuda
   ao usuario, nao como import, nas duas copias fonte, `template/.squad/management/tools/staging_guard.py`
   linha 115 e `projects/loja-virtual/.squad/management/tools/staging_guard.py`
   linha 108. Nenhum teste cobre essa string. Esta SPEC nao renomeia o
   arquivo, entao essa string continua correta sem edicao, mas fica
   registrado aqui pra quem um dia renomear `squad_validator.py` lembrar
   de procurar essa string nas duas copias.
8. `BUG_ANALYSIS_HANDOFF.md`, secao "Pendente, Prioridade 5", linha 214,
   afirma na linha 217 que `squad_validator.py` "perdeu seis invariantes
   que o antigo validar-squad.py, de antes da migracao pra template,
   checava". Verificado nesta revisao, essa afirmacao trata os dois
   scripts como uma linhagem historica, um migrando do outro com perda
   de checagens, contradizendo a correcao de rumo ja registrada nesta
   mesma SPEC e em `skills/squad-validation/SKILL.md` linha 46 a 48, que
   estabelece os dois como scripts sempre distintos, nunca uma migracao.
   Essa entrada do handoff continua marcada "nao comece sem confirmar
   com o usuario", nao executada. Registrado aqui pra nao virar isca pra
   uma sessao futura de implementacao desta SPEC tratar como fato sem
   ler o codigo primeiro.
9. `docs/AGENT_BOUNDARIES.md` e `docs/ARCHITECTURE.md` nao mencionam
   `squad_validator.py` nem `validar-squad.py` em nenhuma linha,
   confirmado por busca nos dois arquivos completos. `squad_validator.py`
   aparece so transitivamente, `squad-montador` aciona
   `scripts/squad_builder.py`, que por dentro chama `squad_validator.py`
   no estagio verify, nenhum dos dois documentos de doutrina desce ate
   esse detalhe. Esta SPEC nao exige corrigir isso, mas fica registrado,
   se uma secao de doutrina formal sobre os dois scripts for escrita um
   dia, hoje nao existe base nenhuma nesses dois arquivos pra ancorar
   essa secao.

Achado correlato, fora do escopo desta SPEC. Esta revisao encontrou um
pressuposto real de repositorio unico dentro de `validar-squad.py`, nao
dentro de `squad_validator.py`. A funcao `arquivos_de_regra_viva`,
`validar-squad.py` linha 499 a 509, e a descoberta de `dirs_agents`
dentro de `montar_contexto`, mesmo arquivo linha 211 a 213, varrem
`CLAUDE.md`, `AGENTS.md`, `copilot-instructions.md` e `agents/*.md` so no
nivel direto da raiz informada por `--raiz`, nunca recursivamente. Um
spoke aninhado com `CLAUDE.md` ou `AGENTS.md` proprio, citando caminho
de perfil de usuario, quebraria o invariante I6, `SKILL.md` linha 103,
ou o sub-check de nome externo do invariante I1, `validar-squad.py`
linha 480 a 496, sem essa checagem detectar, falso negativo mecanico
real quando a malha crescer pra spokes com regra propria. Esta SPEC nao
fecha esse achado porque ele mora inteiro dentro de `validar-squad.py`,
fora do arquivo que esta SPEC autoriza tocar, e porque
`squad_validator.py` explicitamente nao especifica o gabarito manual dos
seis invariantes de convivencia, ver Limites abaixo. Fica registrado
como pergunta nova em aberto, sem numero de SPEC proprio ainda, pra
quando `squad-validation` ganhar consciencia de spoke.

## Limites

- Esta SPEC fecha o desenho completo das tres fases acima, mas nao
  autoriza a implementacao comecar sozinha, autorizacao de implementar e
  ato separado do usuario, mesma semantica que o status `planejado` ja
  tem em SPEC-031, SPEC-033, SPEC-034 e SPEC-039.
- Nao especifica o gabarito manual dos seis invariantes de convivencia
  I1 a I6 pra squads hub, isso continua fora do escopo de
  `squad_validator.py`, mora em `squad-validation`, ver o achado
  correlato registrado na Blindagem acima, nao fechado aqui.
- Nao edita `validar-squad.py` nem `skills/squad-validation/SKILL.md`,
  mesmo quando o achado correlato acima descreve um gap real dentro
  deles.
- Nao decide a regra de prefixo mais longo vence, continua exclusiva de
  `staging_guard.py`, ver Nota de escopo acima, decisao ja fechada, nao
  reabrir.
- Nao espera SPEC-035 fechar as proprias duas decisoes em aberto, campo
  `servico` estruturado versus prefixo embutido e formato de
  `metadata.github_repo_slug`, porque as tres checagens desta SPEC leem
  `caminho` como string inteira, nunca como campo estruturado, e nenhuma
  delas depende de `github_repo_slug`.
- Nao inclui checagem de hook de guarda instalado no spoke como quarta
  acao de registro, apesar de SPEC-038 Fluxo 2 descrever instalar o hook
  como parte do registro de spoke. SPEC-036, dona do mecanismo do hook,
  ainda nao fechou o detalhe necessario pra essa checagem existir de
  verdade, se o spoke precisa de arquivo marcador proprio tipo
  `.squad-spoke` ou se o nome do servico e inferido pelo nome da pasta,
  pergunta propria daquele arquivo ainda em aberto. Fica registrado como
  candidato a quarta checagem estrutural, pra quando SPEC-036 fechar.

## Criterio de Saida

- As duas perguntas originais respondidas, ver Decisoes fechadas acima.
  Feito.
- Lista final de checagem mecanica nova escrita, uma por item, tres
  checagens novas mais um item absorvido pela checagem estrutural ja
  existente, ver Checagens novas propostas acima. Feito.
- Tres fases de implementacao com escopo exato e criterio verificavel
  escritas, ver Fases de implementacao acima. Feito.
- Secao de blindagem contra confusao entre `squad_validator.py` e
  `squad-validation` escrita, com nove pontos de contato reais e o
  achado correlato sobre `validar-squad.py` registrado. Feito.
- Tabela nova documentando as onze checagens reais de
  `squad_validator.py` criada pela primeira vez em
  `template/.squad/management/README.md`, nunca reaproveitando a tabela
  de `skills/squad-validation/SKILL.md`. Feito, ver "Correcao de rumo,
  implementacao das tres fases" abaixo.

## Correcao de rumo, implementacao das tres fases

Autorizacao de implementar dada pelo usuario apos esta SPEC fechar o
proprio desenho, mesma semantica de ato separado que a secao "Limites"
ja registrava. As tres fases foram implementadas em sequencia, TDD real,
teste vermelho escrito e confirmado falhando antes de qualquer linha de
`squad_validator.py` mudar, mesmo padrao que o resto deste catalogo ja
usa desde SPEC-011.

Fase 1, `Contexto` ganhou os campos `topologia` e `spokes`,
`montar_contexto` popula os dois lendo `metadata.topologia` de
`DOMINIOS.yaml`, `detectar_spokes` varre subpastas diretas de `RAIZ`
procurando `.git` proprio, `checar_dominios` ganhou a validacao de valor
invalido. `tests/test_squad_validator_topologia.py`, `pytest
tests/test_squad_validator_topologia.py -q` devolve `8 passed`, os
quatro cenarios do Criterio de Saida mais o caso de hub sem spoke
nenhum no disco que a propria justificativa do desenho cita, mais um
teste de regressao acrescido depois de code review, ver "Correcao de
rumo, achados de code review externo" abaixo.

Fase 2, as tres checagens novas, `checar_spokes_orfaos`,
`checar_spokes_gitignore`, `checar_spokes_git`, entraram no dict
`CHECAGENS`, cada uma com o retorno antecipado `if contexto.topologia !=
"hub"` como desenhado. `tests/test_squad_validator_hub_checks.py`,
`pytest tests/test_squad_validator_hub_checks.py -q` devolve `8
passed`, hub saudavel, os tres tipos de falha isolados, confirmacao de
que nenhuma delas roda pra topologia unico, um teste de integracao via
CLI confirmando o registro real no dict, mais um teste de regressao
acrescido depois de code review. Comando manual do Criterio de Saida
rodado de verdade contra a copia real de `projects/loja-virtual`, saida
literal `[OK] 3 verificacoes em 15 arquivos`, confirmando ativacao
condicional funcionando contra squad real de repositorio unico. As duas
copias fonte, `template/.squad/management/tools/squad_validator.py` e
`projects/loja-virtual/.squad/management/tools/squad_validator.py`,
mudaram juntas nas duas fases, `diff` real entre as duas rodado nesta
revisao, todas as linhas divergentes continuam sendo exatamente as
mesmas ja documentadas na Blindagem, item 6, imports de
`dominios_loader.py`, placeholders `{{...}}` versus caminho literal,
`SKILLS_DE_FERRAMENTA` e implementacao de `carregar_dominios`, nenhuma
linha nova do trabalho desta SPEC diverge entre as duas copias.

Nota, achada durante saneamento geral do repositorio em 2026-08-23,
depois desta implementacao fechar. `loja-virtual` foi regenerada de
novo por SPEC-045 (artefato gerado sob demanda, nunca mais editado a
mao) pra sincronizar com evolucao posterior do `template/`, o numero de
arquivos escaneados cresceu de 15 pra 28 nesse processo, legitimo,
template ganhou skills novas entre o fechamento desta SPEC e aquele
saneamento. `[OK] 3 verificacoes em 15 arquivos` acima continua sendo o
registro fiel do que foi observado no momento desta implementacao, nao
corrigido retroativamente, mas o numero de arquivos nao e mais 15 hoje,
confira o real antes de repetir esse numero em qualquer lugar novo.

Fase 3, tabela de onze checagens publicada em
`template/.squad/management/README.md`, logo apos a tabela "O que mora
aqui", com a frase de blindagem afirmando que `squad_validator.py` e
`squad-validation` sao auditores separados sem tabela compartilhada,
mesmo texto de blindagem desta SPEC. Tabela corrigida depois de code
review achar tres imprecisoes reais, ver secao seguinte.

Suite completa do repositorio rodada depois das tres fases,
`pytest tests/ -q`, incluindo os quatro arquivos de regressao nomeados
no Criterio de Saida da Fase 1, `test_vic_biz_brd_parser.py`,
`test_vic_biz_processo_parser.py`, `test_pipeline_e2e.py`,
`test_squad_builder.py`, nenhum dos quatro editado por este trabalho,
nenhuma regressao, no momento em que essa suite foi rodada. Status muda
de `planejado` pra `corrigido`, mesmo vocabulario que SPEC-044 ja usa
pra decisao com implementacao real, nao so desenho.

Nota, nao repita o numero total de `pytest tests/ -q` sem rodar de
novo. Uma sessao paralela, ver
`DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md` na raiz do repositorio,
edita o mesmo diretorio de trabalho ao mesmo tempo, sem isolamento de
git worktree, e ja modificou esses quatro arquivos de teste por conta
propria depois desta verificacao, motivo alheio a esta SPEC, SPEC-046.
O numero exato e atribuivel a esta SPEC continua sendo os testes dos
dois arquivos proprios dela, `tests/test_squad_validator_topologia.py`
e `tests/test_squad_validator_hub_checks.py`, oito casos cada, dezesseis
no total, confirmados de verdade nesta revisao.

## Correcao de rumo, achados de code review externo

Revisao ceptica rodada contra a implementacao das tres fases, achou
cinco pontos reais, todos verificados por reproducao direta antes de
corrigir, nunca aceitos so pela alegacao do relatorio.

**Bug funcional real, `checar_spokes_gitignore` usava substring
solta.** `spoke in linha` casava qualquer linha que contivesse o nome
do spoke como substring, nao token inteiro. Reproduzido de duas formas
independentes, hub com spokes `pagamento` e `novo-pagamento`,
`.gitignore` so com a entrada `novo-pagamento/`, a checagem nao acusava
que `pagamento` ficou sem entrada propria, porque `pagamento` e
substring de `novo-pagamento`. Falso negativo real na checagem cujo
proposito inteiro e garantir entrada propria por spoke. Severidade
media. Corrigido, funcao nova `_linha_ignora_spoke` compara token
inteiro apos `strip()`, ignora linha de comentario, remove barra final
antes de comparar. Teste de regressao novo,
`test_gitignore_nao_aceita_substring_de_outro_spoke_como_entrada`,
confirmado vermelho contra o codigo antigo antes da correcao, verde
depois.

**Comentario do `Contexto` prometia mais do que o codigo cumpria.** O
comentario dizia que valor presente e invalido de `metadata.topologia`
sobrevive intacto ate `checar_dominios`, nunca normaliza sozinho. Só
era verdade pra string. Testado com inteiro, lista e booleano, os tres
caiam silenciosamente no default `"unico"` dentro de `montar_contexto`,
contradizendo o proprio comentario. Sem efeito pratico no comportamento
observavel hoje, porque `checar_dominios` relê o YAML bruto de novo e
ainda gera a falha certa por outro caminho, mas era risco latente pra
qualquer consumidor futuro que decidisse com base em
`contexto.topologia` direto. Severidade baixa. Corrigido, qualquer
valor presente e nao nulo agora sobrevive intacto, independente do
tipo. Teste de regressao novo,
`test_topologia_valor_invalido_nao_string_tambem_sobrevive_intacto`,
cobrindo inteiro, booleano e lista.

**Texto desta SPEC alegava saida "exata" que nao era exata.** A versao
anterior deste arquivo e do historico citavam `[OK] 3 verificacoes`
como "resultado exato", truncando o sufixo real, `em 15 arquivos`, que
o comando sempre devolveu desde a primeira execucao. Nao e bug de
codigo, o sufixo ja existia antes desta SPEC, mesmo padrao de
`main()` em todo o arquivo. Corrigido acima, citando a saida literal
completa.

**Tabela nova em `template/.squad/management/README.md` tinha tres
imprecisoes.** A mais seria, a linha `ledger` dizia "Fixa em 1" pra
toda falha, falso pra maioria dos casos reais, reproduzido rodando o
validador contra um ledger sintetico com JSON invalido na linha 2, a
saida citou `LEDGER.jsonl:2`, confirmado lendo `ledger_validator.py`,
so BOM e as checagens de sequencia contra HEAD usam linha fixa, o
resto usa `_falha(numero, ...)` com o numero real. Severidade alta,
e a checagem que mais roda no dia a dia. Segunda, a frase sobre
`squad-validation` fundia "oito invariantes I1 a I6" num numero so,
quando o `SKILL.md` real separa oito checagens mecanicas de seis
invariantes, dois numeros distintos. Terceira, a linha `personas`
descrevia so duas das quatro sub-checagens reais de `checar_personas`,
faltavam skill sem `SKILL.md` e persona delegada sem agente executor.
As tres corrigidas na tabela, com nota de correcao de rumo la tambem.

**Esta propria secao de fechamento nao citava a evidencia que os
Criterios de Saida exigiam.** A narrativa da Fase 2 e da Fase 3 citava
saida de comando ao descrever o proprio trabalho, mas a Fase 1 dizia
"sete casos, todos verdes" sem numero de teste nem saida real de
`pytest`, e a alegacao de que as duas copias mudaram juntas nunca
citava que o `diff` de fato foi rodado e revisado, apesar do fato em si
ser verdadeiro. Este catalogo ja tem precedente forte de citar contagem
exata de teste na frase de fechamento, SPEC-028, SPEC-029 e SPEC-030
sempre fazem isso, esta SPEC quebrou o proprio precedente sem motivo.
Corrigido acima, Fase 1 e Fase 2 agora citam saida literal de `pytest`,
Fase 2 cita que o `diff` real foi rodado nesta revisao e o que ele
mostrou.

## Lacuna registrada de proposito, nao fechada aqui

A cobertura de teste desta implementacao e toda unitaria, chama as
funcoes de `squad_validator.py` direto contra raiz sintetica em
`tmp_path`. Nenhum
cenario de `evals/scenarios/*.yaml` exercita a deteccao de hub ponta a
ponta, porque nenhum fluxo real de entrevista e montagem hoje produz
`metadata.topologia: hub`, isso depende de
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) fechar antes.
Registrado como Criterio de Saida novo em
[SPEC-041](SPEC-041-fixture-simulacao-hub-e-spokes.md), fixture de
simulacao, pra quando existir fluxo real capaz de gerar essa squad.

## Mudanca de status sugerida

Status do frontmatter mudou de `em discovery` pra `planejado`. As duas
perguntas que mantinham esta SPEC aberta fecharam nesta revisao com
decisao real e justificada, as tres checagens novas tem regra de
deteccao exata e mensagem exata escritas, as tres fases de implementacao
tem escopo e criterio verificavel, e a secao de blindagem cobre os
riscos de regressao reais encontrados contra o codigo. Mesmo padrao que
SPEC-033, SPEC-034 e SPEC-039 ja usaram, plano fechado, implementacao
ainda nao autorizada.

Correcao necessaria antes de aceitar essa mudanca. O pedido que originou
esta revisao citava SPEC-038 como uma quarta SPEC que ja teria fechado
pra `planejado` junto de SPEC-033, SPEC-034 e SPEC-039. Verificado nesta
revisao, isso e falso, lido o arquivo real,
`specifications/SPEC-038-fluxo-montagem-hub-e-spoke.md` continua com
status `em discovery` no proprio frontmatter, e a ultima linha do
arquivo confirma, "Status desta SPEC continua em discovery, so o item da
mecanica de default fechou, os outros quatro seguem pendentes".
`specifications/README.md` traz a mesma linha, `em discovery`. Esta
mudanca de status de SPEC-040 se apoia so em SPEC-033, SPEC-034 e
SPEC-039, tres precedentes reais, nao quatro.

Isso tambem significa que SPEC-040 fecha o proprio desenho antes de dois
arquivos dos quais ela depende textualmente no Objetivo, SPEC-035 e
SPEC-038, ainda estarem fechados. Nao e inconsistencia nova neste
repositorio, SPEC-033 ja fechou como `planejado` antes de SPEC-035,
SPEC-036, SPEC-037 e SPEC-038, todas dependentes dela, fecharem, e
SPEC-034 fechou como `planejado` delegando o mecanismo exato pra
SPEC-038, ainda aberta hoje. O padrao ja estabelecido neste repositorio
trata `planejado` como propriedade do documento individual estar
completo, nao como exigencia de que toda SPEC dependente tambem tenha
fechado. Esta revisao segue o mesmo padrao, com o cuidado extra de
desenhar as tres checagens novas de forma neutra as duas decisoes que
SPEC-035 ainda nao fechou, ver Limites acima, pra nao herdar retrabalho
se SPEC-035 fechar pra qualquer um dos dois lados.

## Correcao de rumo, referencia de documentacao errada

Achado em auditoria ceptica de segunda camada. A primeira versao do
Criterio de Saida prometia seguir "o mesmo formato que a skill
squad-validation ja documenta pras oito existentes". Falso, verificado
contra os dois arquivos reais. A skill `squad-validation`, em
`skills/squad-validation/SKILL.md`, documenta as oito checagens de
`scripts/validar-squad.py`, um script auditor diferente, que audita
qualquer squad de fora contra os seis invariantes de convivencia com
camada global. As oito checagens reais de `squad_validator.py`, o
arquivo que esta SPEC de fato estende, `pontos`, `ledger`, `dominios`,
`personas`, `identidade`, `corrupcao`, `bom`, `ascii`, nao tem tabela
documentada em lugar nenhum do produto hoje, so o docstring de uso no
topo do proprio arquivo. Os nomes batem em so tres das oito, `dominios`,
`ledger`, `personas`, e mesmo essas tres tem implementacao diferente
entre os dois scripts. Corrigido, esta SPEC nao promete mais formato
documentado que nao existe, ganha como criterio de saida novo, abaixo,
criar essa documentacao pela primeira vez.

## Correcao de rumo, criterio de saida da Fase 2 nao rodava

Achado em verificacao ceptica desta mesma revisao de fatiamento em
fases. O primeiro rascunho do segundo criterio de saida da Fase 2 mandava
rodar `squad_validator.py` da copia de `template/` com o diretorio de
trabalho mudado pra `projects/loja-virtual`, alegando que isso provaria a
ativacao condicional contra squad real de repositorio unico. Testado de
verdade nesta revisao, o comando como escrito falha com arquivo nao
encontrado, e mesmo corrigido pra um caminho que rode, continuaria
testando a copia errada, porque `RAIZ` dentro de `squad_validator.py`
resolve pela posicao do proprio arquivo executado, nunca pelo diretorio
de trabalho, `squad_validator.py` linha 23. Corrigido acima, o comando
aponta direto pra `projects/loja-virtual/.squad/management/tools/squad_validator.py`,
sem mudanca de diretorio de trabalho nenhuma, mesmo padrao que os quatro
chamadores reais listados na Blindagem ja usam.

## Correcao de rumo, arquivos_afetados citava edicao que nunca aconteceu

Achada em revisao de fechamento, 2026-08-23. O frontmatter listava
`template/.squad/management/DOMINIOS.yaml (campo novo metadata.topologia,
exemplo de hub, quando fechado)` desde a versao de desenho, antes da
autorizacao de implementar. As tres fases realmente implementadas nunca
tocaram o `DOMINIOS.yaml` real do template, confirmado agora, `grep -n
topologia template/.squad/management/DOMINIOS.yaml` nao acha nada. O
bloco YAML com `topologia: "hub"` que aparece na secao "Decisoes
fechadas" acima sempre foi ilustrativo, dentro da prosa deste proprio
arquivo, nunca uma instrucao pra editar o template real. Adicionar esse
campo ao `DOMINIOS.yaml` base seria, alias, incoerente com a propria
Blindagem desta SPEC, squad de repositorio unico precisa continuar sem
o campo, ausencia vira `unico` por default silencioso, retrocompatibilidade
por construcao. Corrigido, linha do frontmatter agora diz explicitamente
que o arquivo nao foi editado, de proposito.
