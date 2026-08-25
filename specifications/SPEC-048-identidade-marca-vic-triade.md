---
id: SPEC-048
titulo: Identidade de marca Vic, VicFramework, VicEngine, VicPilot
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-24
fase: 8
arquivos_afetados:
  - specifications/SPEC-048-identidade-marca-vic-triade.md (este arquivo)
  - README.md na raiz (a refinar, execucao pendente)
  - docs/ inteiro (a refinar, execucao pendente)
  - instalar.py, instalar_gui.py, installer-ui/ (a refinar, execucao pendente, so texto exibido ao usuario, nunca logica)
  - ROADMAP.md, CHANGELOG.md, ECOSYSTEM_LEDGER.md, specifications/ (exceto este indice de Fase 8), iniciar_gui.bat, .agents/rules/, copilot-instructions.md raiz (fora do escopo desta rodada, ver secao propria abaixo)
  - agent/, skills/, prompts/, template/ (excluidos do escopo por inteiro, decisao explicita do usuario, ver secao propria abaixo)
---

## Objetivo

Registrar a decisao de rebranding comercial do ecossistema antes chamado
squad-agentic-builder para a marca Vic, segmentada em tres partes, antes
de aplicar qualquer edicao de nomenclatura no corpo de documentacao do
repositorio. Decisao tomada diretamente pelo usuario nesta sessao, via
pergunta explicita, nao inferida nem assumida.

## Contexto, mudanca e apenas comercial

Regra critica explicita do usuario ao abrir esta tarefa. Isto e apenas
mudanca comercial, de comunicacao e de posicionamento de marca. Nenhuma
funcionalidade do sistema muda, engenharia pragmatica e determinismo
rigido continuam exatamente como foram projetados, scripts .py
controlando o fluxo, humanos no loop fixos como Dev e PM, IA restrita a
papeis como QA. Logica de codigo e arquitetura tecnica interna nao
mudam por conta desta SPEC.

Nomes tecnicos reais continuam exatamente como estao, nunca renomeados
por esta decisao. Nome do repositorio, squad-consultor. Scripts,
instalar.py, squad_builder.py, squad_pipeline.py. Agentes da Fabrica,
squad-triagem, squad-entrevistador, squad-montador, squad-cards,
squad-reviewer-setup, squad-qa-setup. Personas de produto instanciadas
dentro de uma squad, vic-pm, vic-arch, vic-dev, vic-reviewer, vic-qa,
vic-biz, ja usam o prefixo vic desde antes desta marca, namespace tecnico
separado, ver secao propria abaixo.

## Mapeamento fechado

| Nome comercial | O que e | Onde mora hoje no repositorio |
|---|---|---|
| Vic Squad Builder | Nome do produto geral, o ecossistema inteiro. Uso em titulo amplo, capa de documentacao, mensagem de instalador que fala do sistema como um todo | Nao mora num arquivo so, e o nome do conjunto |
| VicFramework | Estritamente a parte de modelo, template, fundacao de codigo, a base que toda squad instanciada usa | `template/` |
| VicEngine | Estritamente o motor, backend de execucao, scripts .py e condicionais if/else que entrevistam o time e montam o modelo personalizado | `agent/`, `skills/squad-*`, `scripts/`, `instalar.py` |
| VicPilot | Estritamente extensao de VS Code que facilita o ecossistema, os agentes reais rodam no Copilot/Claude, ainda em discovery de design | SPEC-042, nenhum codigo de extensao criado ainda |

## Correcao de rumo, "Vic" isolado nunca e nome de produto

Achado depois da primeira rodada de execucao desta SPEC ter usado "Vic"
sozinho como nome do sistema inteiro em `README.md`, `docs/`,
`installer-ui/`, `instalar.py` e `instalar_gui.py`. O usuario apontou
dois problemas reais. Primeiro, risco juridico de marca, nome isolado
de duas ou tres letras e fraco pra registro e fica facil de colidir com
marca de terceiro. Segundo, quebra a separacao semantica da triade,
"Vic" sozinho nao deixa claro se a frase fala do produto inteiro ou
tentaria (erradamente) equivaler a uma das tres partes.

Regra de nomenclatura definitiva, fechada pelo usuario. `Vic Squad
Builder` e o nome do produto geral e do ecossistema, substitui
`squad-agentic-builder` em todo titulo amplo e frase que fala do
sistema como um todo, exemplo "Documentacao do Vic Squad Builder".
`VicFramework`, `VicEngine` e `VicPilot` sao estritos, cada um refere-se
so a propria parte da arquitetura, template, motor, extensao de VS Code
que facilita o ecossistema sem rodar agente real dentro dela, os
agentes de verdade rodam no Copilot ou no Claude, nunca usados como
sinonimo do sistema inteiro. "Vic" sozinho, sem
"Squad Builder" nem um dos tres sufixos, nao sobrevive como nome de
sistema em nenhum arquivo.

A parte do sistema hoje descrita como "Ecossistema Produto", a squad ja
montada em operacao com as personas vic-pm, vic-arch, vic-dev,
vic-reviewer, vic-qa, nao e uma das partes comerciais. E o resultado
que VicFramework e VicEngine produzem juntos dentro do repositorio
alvo, continua descrita como tal, sem nome comercial proprio nesta
SPEC.

## Decisao fechada, personas de produto nao entram nesta troca

`vic-pm`, `vic-arch`, `vic-dev`, `vic-reviewer`, `vic-qa`, `vic-biz` sao
nomes de invocacao de agente ja existentes no template, namespace tecnico
separado da triade comercial nova, nao renomeados por esta SPEC. Risco de
ambiguidade de prosa registrado aqui, cuidado necessario ao escrever
texto novo que mencione os dois usos de "Vic" na mesma frase ou secao,
a marca guarda-chuva e o prefixo de persona sao coisas diferentes que
compartilham a mesma silaba por coincidencia de branding, nao por design
tecnico.

## Decisao fechada, escopo do refino de arquivos

Duas opcoes levantadas com o usuario. Cobrir todos os aproximadamente
160 arquivos do repositorio que hoje mencionam o termo antigo, incluindo
saida gerada em `fixtures/` e `projects/loja-virtual/`, ou cobrir so as
fontes de verdade.

Fechado em duas etapas. Primeira etapa listava um escopo mais largo,
`README.md`, `ROADMAP.md`, `CHANGELOG.md`, `ECOSYSTEM_LEDGER.md`,
`specifications/`, `docs/`, `instalar.py`, `instalar_gui.py`,
`iniciar_gui.bat`, `installer-ui/`, `.agents/rules/`,
`copilot-instructions.md` na raiz. Segunda etapa, o usuario restringiu
na hora de autorizar a execucao, escopo final fica so em cinco alvos.

Escopo final autorizado pra execucao. `README.md` na raiz, `docs/`
inteiro, `installer-ui/`, `instalar_gui.py`, `instalar.py`. So texto
exibido ao usuario dentro dos dois scripts Python e do projeto Angular,
nunca logica.

Tudo que a primeira etapa tinha listado e nao entrou na lista final acima
fica fora desta rodada de execucao. `ROADMAP.md`, `CHANGELOG.md`,
`ECOSYSTEM_LEDGER.md`, `specifications/` (fora deste proprio indice de
Fase 8, que ja usa a nomenclatura nova desde que foi escrito), `iniciar_gui.bat`,
`.agents/rules/fabrica-vs-produto.md`, `copilot-instructions.md` na raiz.
Nenhum motivo tecnico novo pra essa reducao, decisao de escopo do
usuario, registrada aqui pra nao reabrir sem nova autorizacao explicita.

`fixtures/` e `projects/loja-virtual/` ficam de fora do escopo. Sao
artefato regenerado a partir de `template/` pelo `squad_builder.py`,
editar a mao la diverge assim que a proxima regeneracao rodar, mesmo
risco ja documentado em SPEC-045 para `projects/loja-virtual`
especificamente e na memoria persistente sobre geradores de fixture
serem destrutivos em cima de checkout existente. A nomenclatura antiga
nesses artefatos gerados fica obsoleta ate a proxima regeneracao rodar
depois que esta SPEC fechar, isso e esperado, nao e bug.

## Correcao de rumo, todo artefato funcional removido do escopo

Achado em duas rodadas seguidas depois da primeira versao desta SPEC.
Primeira correcao, o usuario apontou que `agent/` e funcional, nao entra
no refino. Segunda correcao, o usuario reforcou com forca que a regra e
mais ampla, nenhum skill e nenhum agent entram, em lugar nenhum do
repositorio, a tarefa inteira e so reposicao de marca.

Fechado agora, regra unica e simples. Esta SPEC nunca edita arquivo que
seja contrato funcional de skill ou de agent, nem os que o proprio
usuario ja controla o dia a dia, `agent/`, `skills/`, nem os que moram
dentro do template e sao instanciados em toda squad nova,
`template/.claude/agents/`, `template/.claude/skills/`, nem qualquer
outro arquivo dentro de `template/`, incluindo `.squad/` template e
scripts `.tmpl`, porque a fronteira entre prosa e logica la dentro nao e
obvia o suficiente pra arriscar sem necessidade. `prompts/` tambem fica
de fora, sao formulario operacional que alimenta a entrevista da
Fabrica, nao material de marketing.

Removido do escopo, pastas inteiras, nao arquivo por arquivo. `agent/`,
`skills/`, `prompts/`, `template/` inteiro. A tabela de mapeamento acima
continua correta como descricao tecnica de onde a logica do VicEngine e
do VicFramework moram hoje no disco, isso e fato de arquitetura, nao
decisao de escopo de edicao. Mas nenhuma edicao de prosa roda dentro
dessas quatro pastas por causa desta SPEC. Risco que motivou a correcao,
contrato de skill ou de agent real invocado por sessao de IA, mudanca de
termo mesmo so em prosa pode alterar comportamento de invocacao ou
interpretacao, risco que este repositorio nao aceita sem necessidade
comprovada, e o usuario deixou claro que a intencao desta SPEC nunca foi
essa.

## Limites

- Esta SPEC nao autoriza nenhuma edicao de codigo, so registra a decisao
  de nomenclatura e o escopo de arquivos.
- A aplicacao real da troca de termo em cada arquivo do escopo listado
  acima e trabalho de execucao desta SPEC, ainda pendente, nenhuma SPEC
  anterior cobre isso.
- `fixtures/` e `projects/loja-virtual/` ficam desatualizados em relacao
  a nomenclatura ate a proxima regeneracao rodar. Aceito por decisao
  explicita, nao e desvio a corrigir.
- `agent/`, `skills/`, `prompts/` e `template/` inteiro ficam fora do
  escopo de execucao por completo, decisao explicita e reforcada do
  usuario, nenhuma edicao de nomenclatura roda nessas pastas, nem agora
  nem em SPEC futura sem nova autorizacao explicita.
- `ROADMAP.md`, `CHANGELOG.md`, `ECOSYSTEM_LEDGER.md`, `specifications/`,
  `iniciar_gui.bat`, `.agents/rules/` e `copilot-instructions.md` na
  raiz ficam fora desta rodada de execucao por decisao final do usuario,
  podem virar SPEC ou item de execucao futuro, nao autorizados aqui.

## Execucao rodada, cinco alvos do escopo final

Execucao real feita nesta sessao, apos confirmacao explicita do usuario
sobre o escopo final de cinco alvos. `search and replace` de
`squad-agentic-builder` (e a variante em titulo `Squad Agentic Builder`)
por `Vic`, arquivo por arquivo, sempre lido por inteiro antes de editar.

- `README.md` na raiz, titulo e dez ocorrencias no corpo, todas trocadas.
- `docs/` inteiro, treze arquivos com ocorrencia, `index.html`,
  `comece-aqui.html` e `.md`, `instalacao.html`, `INSTALACAO.md`,
  `guia-do-usuario.html`, `arquitetura.html`, `fronteiras.html`,
  `catracas.html`, `ARCHITECTURE.md`, `archive/TEMPLATE_REFACTOR_CONTEXT.md`,
  `presentation/roteiro-demo-construcao-agent.md`. `docs/AGENT_BOUNDARIES.md`
  e `docs/PHASE_GATES.md` nao tinham ocorrencia nenhuma, nada a trocar.
- `installer-ui/src/app/app.html`, titulo do app e dois rotulos de tela.
  `app.ts`, `app.css` e o resto do projeto Angular nao tinham ocorrencia.
- `instalar_gui.py`, uma ocorrencia em mensagem de log.
- `instalar.py`, sete ocorrencias em `print`, `help` e `description` de
  `argparse`, nenhuma linha de logica tocada.

Verificacao final, `grep` recursivo case insensitive sobre os cinco
alvos aprovados retornou zero ocorrencia de `squad-agentic-builder` ou
`Squad Agentic Builder` depois da execucao. `git status` conferido
depois, nenhum arquivo fora do escopo aprovado apareceu como modificado
por esta SPEC.

Achado registrado, nao corrigido por esta SPEC. `fixtures/hub-simulado/`,
`projects/loja-virtual/` e `template/`, todos em
`.squad/management/tools/board_sync.py`, apareceram modificados no
`git status` desta sessao sem relacao com este trabalho, mudanca de
outra sessao paralela em andamento sobre board multi repositorio,
mesma familia de `specifications/SPEC-039`. Nao tocado, nao revertido,
so registrado aqui pra nao confundir com o escopo desta SPEC.

## Execucao corrigida, "Vic" isolado virou "Vic Squad Builder"

Segunda rodada de execucao, direto em cima da primeira, apos a
correcao de rumo registrada acima. `search and replace` de `Vic`
isolado, delimitado por borda de palavra pra nunca tocar `vic-pm`,
`vic-arch`, `vic-dev`, `vic-reviewer`, `vic-qa`, `vic-biz`, por `Vic
Squad Builder`, nos mesmos dezesseis arquivos da primeira rodada,
`README.md`, os treze arquivos de `docs/`,
`installer-ui/src/app/app.html`, `instalar_gui.py`, `instalar.py`.

Verificacao final, busca por `\bVic\b` sobre o escopo inteiro depois da
correcao encontrou zero ocorrencia de `Vic` isolado sem `Squad Builder`
atras, zero ocorrencia de duplicacao tipo `Squad Builder Squad
Builder`, e confirmou por contagem que as seis personas de produto
`vic-*` continuam intactas nos tres arquivos onde aparecem,
`arquitetura.html`, `fronteiras.html`, `guia-do-usuario.html`. Nenhum
arquivo fora do escopo aprovado tocado nesta rodada.

## Criterio de Saida

- Mapeamento da triade fechado, feito, com correcao de rumo incluindo
  `Vic Squad Builder` como quarto termo, nome do produto geral.
- Decisao sobre personas de produto fechada, feito.
- Escopo de arquivos fechado, feito, apos tres rodadas de correcao de
  rumo do proprio usuario. Escopo final autorizado pra execucao, so
  cinco alvos, `README.md` na raiz, `docs/` inteiro, `installer-ui/`,
  `instalar_gui.py`, `instalar.py`.
- Execucao da troca de termo nos cinco alvos do escopo final, feito em
  duas rodadas, primeira trocou `squad-agentic-builder` por `Vic`,
  segunda corrigiu `Vic` isolado pra `Vic Squad Builder`. Zero
  ocorrencia residual de qualquer forma antiga confirmada por busca
  depois de cada rodada.

## Correcao de rumo, status fechado como corrigido

Registrado em sessao de saneamento de metadados posterior. Escopo mais
largo da primeira versao desta SPEC, `ROADMAP.md`, `CHANGELOG.md`,
`ECOSYSTEM_LEDGER.md`, `.agents/rules/`, `copilot-instructions.md` na
raiz, confirmado por decisao explicita do usuario como fora do
criterio de fechamento desta SPEC, nao pendencia dela. `grep`
recursivo conferido de novo nesta sessao sobre os cinco alvos do
escopo final, `README.md`, `docs/` inteiro, `installer-ui/`,
`instalar.py`, `instalar_gui.py`, zero ocorrencia residual do termo
antigo, nomenclatura nova presente e correta. Escopo largo fica
registrado como possivel SPEC ou item de execucao futuro, autorizacao
em aberto, nao bloqueia o fechamento desta.

Status `corrigido`. Decisao fechada e execucao dos cinco alvos do
escopo final concluida e verificada.
