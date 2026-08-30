---
proposito: ideias futuras do dono do repositorio, capturadas cruas antes de qualquer discovery ou desenho, nao sao SPEC ainda. Cada item vira SPEC de verdade so depois de refinado, mesma disciplina de "SPEC antes de executar" que o resto do catalogo segue, aqui e so o ponto de partida.
formato: um item por ideia, prosa compacta, causa raiz quando ja articulada, referencias reais ja levantadas pra nao redescobrir depois, perguntas em aberto explicitas em vez de decisao apressada.
---

# Radar de ideias futuras, ainda nao refinadas em SPEC

Documento vivo, cresce um item de cada vez conforme o dono do
repositorio for trazendo. Nao editar pra transformar item em SPEC sem
passar pelo mesmo processo de discovery que a Fase 6 ja usou, causa
raiz primeiro, perguntas estruturadas, so depois desenho.

## Item 1, instalador vira painel de controle completo da squad

Capturado em 2026-08-22. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

`instalar.py`, hoje um instalador de execucao unica, GUI e linha de
comando, viraria um painel de controle continuo da squad ja montada.
Funcionalidades citadas, ainda sem desenho, verificacao, status dos
agentes e das skills, configurado ou nao configurado, diagnostico,
solicitacao e visualizacao de indicadores.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

Varios pedacos do que essa ideia pede ja existem hoje, espalhados, sem
painel unico juntando eles.

- `template/.squad/management/tools/squad_validator.py`, onze
  checagens estruturais, roda a cada commit, ja tem `--check` e
  `--lista`, mas so imprime texto solto no terminal, sem estado
  persistido nem visualizacao.
- `skills/squad-validation/scripts/validar-squad.py`, auditoria manual
  contra os seis invariantes de convivencia com a camada global, I1 a
  I6, script separado, nunca compartilha saida com o de cima, ver
  SPEC-040, secao Blindagem.
- `docs/PHASE_GATES.md` e `scripts/phase_gate_validator.py`, catracas
  de fase da propria Fabrica, nao da squad instanciada, mas mesmo
  espirito de "criterio automatico decide se abre ou nao".
- `ECOSYSTEM_LEDGER.md`, historico retroativo de entregas da Fabrica,
  formato append only, mesmo principio de fonte unica que
  `LEDGER.jsonl` ja usa dentro da squad.
- `evals/`, harness inteiro de avaliacao E2E, gera `REPORT.md` e
  `summary.json` por rodada, ja tem nocao de indicador e taxa de
  aprovacao, mas mede o instalador em si, nao a squad ja instanciada
  rodando no dia a dia.
- `instalar.py` real, ja tem GUI (`--global-install` e modo grafico) e
  modo CLI, documentado em `docs/instalacao.html`, esse e o ponto de
  entrada que a ideia propoe expandir, nao substituir.

### Perguntas em aberto, nenhuma decidida ainda

- Escopo de tempo de vida. O painel roda so no momento da instalacao,
  como hoje, ou vira algo que a squad ja instanciada consulta depois,
  tipo `python instalar.py --status`, contra uma squad ja rodando havia
  meses.
- Fonte dos indicadores. Le so os artefatos que ja existem hoje,
  `LEDGER.jsonl`, `DOMINIOS.yaml`, saida de `squad_validator.py`, ou
  exige gravar estado novo em algum lugar so pro painel.
- Superficie, continua CLI mais GUI local como `instalar.py` ja e hoje,
  ou pede algo tipo TUI ou pagina servida localmente, o que esbarra na
  restricao ja registrada do produto, so git e python, sem pacote
  externo.
- Unifica ou so agrega os dois validadores hoje separados,
  `squad_validator.py` e `validar-squad.py`, sem violar a fronteira que
  SPEC-040 ja reforcou entre os dois.
- Relacao com [SPEC-042](SPEC-042-extensao-vscode-companheira.md),
  extensao de VS Code companheira, ja em discovery, cobre parte do
  mesmo espaco, painel deterministico separado de Claude Code e
  Copilot. Painel de instalador e extensao de VS Code sao a mesma
  ideia com superficie diferente, ou dois produtos paralelos
  legitimos, precisa decidir antes de desenhar os dois em paralelo sem
  perceber a sobreposicao.
- Relacao com a squad hub e spokes da Fase 6. Um painel de status
  precisaria enxergar N repositorios spoke ao mesmo tempo, nao so um
  repositorio unico, isso muda a superficie inteira se a Fase 6 fechar
  primeiro.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, mesmo
processo que abriu a Fase 6, causa raiz real por tras do pedido antes
de desenhar solucao.

### Adendo, 2026-08-30, achado concreto que este item resolveria

`iniciar_gui.bat`, SPEC-066, ganhou fallback de download direto do
GitHub CLI quando `winget` falta ou falha, URL fixa apontando pra
`v2.98.0`, decisao consciente do dono do produto aceitando o custo de
precisar bump manual dessa versao no `.bat` de tempos em tempos. Um
painel de controle agentico, este item 1, resolveria essa classe de
problema de raiz, um agente consultando a API de releases do GitHub na
hora em vez de link fixo hardcoded num script estatico, mesmo raciocinio
provavelmente vale pra outras versoes fixas que o instalador acumular
com o tempo. Nao vira gatilho pra tocar este item agora, so registro do
achado no lugar certo pra nao se perder.

## Item 2, agente de organizacao continua da squad instanciada, historico em camadas por dominio

Capturado em 2026-08-23. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC. Nasceu de
`scripts/arquivar_documento.py`, script determinístico escrito nesta
mesma sessao pra mover documento da raiz deste proprio repositorio e
varrer toda referencia real, generalizada aqui pra virar agente da
squad agentica, cuidando da squad instanciada e dos projetos que ela
gera, nao mais so deste repositorio.

Causa raiz declarada pelo dono do repositorio, manter o diretorio da
squad e dos projetos dela organizado e essencial pra nao cometer erro
nem gastar token demais, artefato acumulado sem organizacao vira ruido
que qualquer persona ou sessao de IA precisa varrer toda vez que le uma
pasta de dominio.

Quatro pontos do pedido, numerados como o dono do repositorio trouxe.

1. **90% deterministico.** Maior parte do trabalho e mecanico, mover
   arquivo, varrer referencia, decidir corte por data ou por sinal
   estrutural, nao julgamento de conteudo.
2. **Historico em camadas por dominio, "glacier".** Cada subpasta de
   dominio, conforme `DOMINIOS.yaml`, ganha duas pastas de historico
   dentro dela, uma pra historico recente, outra pra historico
   profundo. A raiz de cada dominio guarda so o que o dono, agente ou
   skill precisa pro ciclo de trabalho atual, sprint se a squad
   trabalhar assim.
3. **Acionamento automatico a cada feature concluida.** A parte nao
   deterministica do agente entra aqui, cruzar o sinal deterministico
   de card fechado no board com status fechado no ledger, mais analise
   do `ROADMAP.md`, pra distinguir feature de verdade fechada por
   vic-pm de uma atividade qualquer sendo fechada.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `scripts/arquivar_documento.py`, nucleo deterministico candidato.
  Hoje move um arquivo por vez sob comando explicito, dry-run por
  padrao, varre toda referencia real no repositorio, ignora por
  default `ECOSYSTEM_LEDGER.md`, `LEDGER.jsonl` e `evals/results/`. A
  ideia pede o mesmo mecanismo rodando em lote, por dominio inteiro,
  disparado automaticamente, nao so sob pedido explicito.
- `template/.squad/management/tools/ledger_expurgo.py`, precedente real
  de "glacier" que ja existe no proprio produto, move linha
  fechada/obsoleta de `LEDGER.jsonl` pra `LEDGER_ARQUIVO.jsonl` por
  data de corte, `--simular` sem escrever nada, valida o ledger antes e
  depois, desfaz a operacao inteira se a escrita falhar no meio ou o
  resultado nao validar. Mesmo espirito de historico recente versus
  profundo que o item 2 pede, hoje existe so pro ledger, nunca pras
  pastas de dominio.
- `template/.squad/management/DOMINIOS.yaml`, fonte real das subpastas
  de dominio que a ideia quer organizar, quinze entradas hoje, `src/`,
  `tests/`, `.squad/planning/discovery/`, `.squad/planning/`,
  `.squad/management/`, `.squad/code_review/`, `.squad/qa/`,
  `.squad/integration/`, `docs/architecture/`, `docs/features/`,
  `docs/guides/`, `.squad/management/general-rules/`,
  `.claude/skills/`, `.claude/agents/`, `.github/`, cada uma com dono e
  algumas com codonos.
- Pastas reais que ja acumulam um artefato por ciclo de trabalho, boas
  candidatas a ganhar tier de historico primeiro,
  `.squad/planning/discovery/` (um documento BRD por feature, vic-biz),
  `.squad/code_review/report/` e `.squad/qa/report/` (relatorio por
  rodada), `docs/features/` (um documento por feature). `src/` e
  `tests/` provavelmente nunca migram pra historico, codigo vivo fica
  no working tree, nao e documento descartavel.
- `template/ROADMAP.md` ja tem hierarquia real, Epico maior que Feature
  maior que Issue de implementacao, secao "Ciclo Obrigatorio por
  Feature" com seis estagios nomeados, Discovery, SDD/SDA, Gherkin,
  Implementacao, Testes, Revisao. Nao tem nenhum marcador de status
  "fechado" por linha de Feature hoje, e prosa livre, `**Feature**:
  [[NOME]] -- [[RESUMO]]`, sem checkbox nem campo de status.
- `template/.squad/management/tools/ledger_validator.py`,
  `TIPOS_VALIDOS` = `handoff`, `intervencao`, `barragem`, `decisao`,
  `checkpoint`. Nenhum tipo `feature_fechada` ou equivalente existe
  hoje, confirma que fechamento de feature nao e evento deterministico
  unico no ledger atual, precisa mesmo cruzar sinal de fora, como o
  dono do repositorio ja intuiu no ponto 3.
- `template/.squad/management/tools/board_sync.py`, confirmado lendo o
  arquivo inteiro, so sabe criar issue, nunca le status de volta do
  board. Github e Jira sao os dois providers reais hoje, nenhum dos
  dois tem leitura de status implementada, esse agente pediria
  capacidade nova de leitura, nao so escrita, ganho de escopo real
  sobre o que existe.
- `vic-pm/SKILL.md`, regra real ja existente, "O Done definitivo e seu.
  So feche apos linha de vic-qa aprovando a validacao", e "Exclusividade
  Kanban", board continuo, nao sprint fixo por calendario, relevante
  pro ponto 2, "sprint se a squad trabalhar assim" precisa confirmar
  que Kanban continuo tambem tem nocao de "ciclo atual" pra decidir o
  que fica na raiz do dominio.

### Perguntas em aberto, nenhuma decidida ainda

- Convencao de nome e local das duas pastas de historico dentro de
  cada dominio, e qual sinal decide a transicao de recente pra
  profundo, tempo corrido, numero de ciclos fechados, ou tamanho
  acumulado.
- Qual "ciclo de trabalho atual" native pra squad que roda Kanban
  continuo sem sprint fixo, `vic-pm/SKILL.md` ja deixa isso explicito
  hoje, o agente precisa de definicao propria de ciclo ou herda algo
  que ja existe.
- Fechamento de feature vira tipo novo em `LEDGER.jsonl`, mudanca de
  schema, `TIPOS_VALIDOS` cresce, ou fica so inferencia por cruzamento
  de sinais existentes sem tocar o schema do ledger.
- `board_sync.py` precisa ganhar leitura de status pra valer, dos dois
  providers reais, Github da pra checar via `gh issue view --json
  state`, comando real a verificar contra `gh` de verdade antes de
  assumir. Jira, por desenho deste produto, nunca fala direto com a
  API, token nunca entra na sessao de IA, leitura de status Jira
  provavelmente exige o mesmo padrao indireto que `jira_sync.sh` ja
  usa pra escrita, humano confirma.
- Este agente roda dentro da squad ja instanciada, Produto, como
  vic-pm ou vic-arch, ou e ferramenta da Fabrica tipo `squad-cards`?
  Mesma tensao de doutrina Fabrica versus Produto que SPEC-038 e
  SPEC-043 ja registraram pro tema hub-e-spokes, se aplica aqui de
  novo, quem tem autoridade de mover arquivo de dominio de outra
  persona sem pedir.
- `scripts/arquivar_documento.py` continua vivendo em `scripts/`,
  Fabrica, e so roda contra este proprio repositorio hoje. Portar a
  logica pra dentro de `template/.squad/management/tools/` pra rodar
  de dentro de squad ja instanciada e mudanca de escopo real, precisa
  decisao explicita antes.
- Relacao com o Item 1 deste mesmo radar, painel de controle do
  instalador. Os dois pedem visibilidade e organizacao continua da
  squad depois de instanciada, podem ser a mesma frente enxergando o
  mesmo estado, ou duas frentes legitimas com responsabilidade
  diferente, organizar arquivo versus mostrar indicador. Decidir antes
  de desenhar os dois em paralelo sem perceber a sobreposicao.
- Relacao com a squad hub e spokes da Fase 6, se ela fechar primeiro,
  este agente precisa enxergar dominio dentro de N repositorios spoke,
  nao so um repositorio unico, muda a superficie inteira do problema.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 3, epico de multiplos templates de squad conforme modelo de negocio

Capturado em 2026-08-23. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

Causa raiz declarada pelo dono do repositorio, existem muitos modelos
de squad a depender da necessidade de negocio, um template unico nunca
vai abranger tudo. Exemplos citados como eixos de variacao, nao como
lista fechada, ecossistema de microservicos em java ou em python,
provedor de nuvem azure ou aws, produto que ja existe versus produto
do zero, com ou sem camada de dados analitica deterministica separada
do backend transacional. Hoje o produto monta squad a partir de um
template unico, `template/`, e resolve variacao so por selecao de
conteudo dentro dele, nunca trocando o formato inteiro.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `template/` e hoje um diretorio unico. Toda squad instanciada recebe
  a mesma arvore, `.claude/skills`, `.squad/`, `docs/`, independente do
  que a entrevista descobrir sobre o negocio. A Fase 6, hub e spokes,
  muda quantos repositorios git uma squad cobre, nunca muda o formato
  do template em si, e um eixo ortogonal a este item.
- `template/.squad/code_review/CATALOGO_GUARDRAILS.yaml` ja modela
  variacao de stack dentro do mesmo template, quatro entradas hoje,
  python_backend, java_backend, typescript_backend,
  typescript_frontend. Comentario no topo do proprio arquivo confirma,
  essas quatro sao baseline generica, recomendacao ainda nao
  construida. So java_backend tem skill `guardrails-backend-*` de
  verdade atras da entrada do catalogo, oito skills reais,
  archunit-java, archunit-springboot, archunit-geral, checkstyle, pmd,
  spotbugs, comentarios, nomenclatura. python_backend e os dois
  typescript_* sao so a linha no catalogo, sem skill enriquecida
  construida.
- Skills `squad-guardrails-qa` e `squad-guardrails-reviewer`, a
  description das duas cita "Tipo de Projeto" como entrada que decide
  quais cards de fundacao extrair. Confirma que o produto ja tem uma
  nocao real de variacao por tipo de projeto, hoje restrita a escolha
  de guardrail dentro do mesmo template, nao ao formato do template
  inteiro.
- Nenhum guardrail ou card de fundacao hoje cita azure ou aws, provedor
  de nuvem nao aparece em nenhum catalogo nem skill existente, eixo
  citado pelo dono do repositorio inteiramente em aberto.
- `squad-preselecao`, skill da camada pessoal descrita em
  `template/.squad/ADVISOR-GLOBAL-COMPATIBILIDADE.md`, le agentes
  especialistas globais fora do repositorio e casa com resposta de
  entrevista de cinco blocos. Mecanismo mais proximo hoje de "escolher
  pedaco certo pra squad certa", mas atua sobre advisor individual, nao
  sobre o formato inteiro do template.
- Fase 6, hub e spokes, SPEC-032 a SPEC-046, resolve variacao de
  topologia, quantos repositorios git uma squad cobre. Nao resolve
  variacao de conteudo do template dentro de um repositorio, os dois
  problemas convivem sem se sobrepor.

### Perguntas em aberto, nenhuma decidida ainda

- Multi template significa arvore de diretorio diferente por
  combinacao de eixo, skills, personas, ROADMAP, ou mesmo esqueleto com
  selecao mais forte de conteudo dentro dele, parecido com o que
  `CATALOGO_GUARDRAILS.yaml` ja faz pra stack de linguagem hoje.
- Os eixos citados pelo dono do repositorio, linguagem do
  microservico, provedor de nuvem, produto existente ou do zero,
  presenca de camada de dados analitica, sao ortogonais entre si ou
  existe combinacao invalida. Decidir se o desenho cobre matriz
  completa ou so os pares reais que aparecerem em entrevista.
- `squad-entrevistador` precisa perguntar esses eixos de forma
  explicita na entrevista de hoje, ou parte ja e inferida pela resposta
  livre que `squad-preselecao` consome.
- Quem fica dono de manter N templates ou N variantes ao longo do
  tempo. Mesmo problema de manutencao que a Fase 6 ja enfrentou com um
  template unico, multiplicado por quantas variantes existirem.
- Guardrail de provedor de nuvem, azure ou aws, e infraestrutura como
  codigo especifica de provedor, e responsabilidade de qual persona
  hoje. vic-arch decide arquitetura, vic-reviewer decide guardrail de
  codigo, nenhuma das duas cobre provisionamento de nuvem, pode ser
  fronteira nova que nenhuma persona atual assume.
- Relacao com o Item 1 deste mesmo radar, painel de controle do
  instalador. Um instalador que monta squad a partir de multiplos
  templates precisaria expor qual template foi escolhido e por que,
  mesma superficie que o painel ja cobriria.
- Relacao com o Item 2 deste mesmo radar, agente de organizacao
  continua por dominio. `DOMINIOS.yaml` muda de forma se o template
  variar por eixo de negocio, historico em camadas por dominio
  precisaria herdar a mesma variacao.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 4, transicao de board automatizada e restrita

Capturado em 2026-08-26. Ideia crua descartada como SPEC ativa depois
de discovery completo e revisao adversarial rodarem sessao inteira,
fica registrada aqui pelo desenho real que produziu, nao por falta de
valor.

Nasceu de pedido pra criar um agente ou skill que leria `LEDGER.jsonl`
e moveria card no board sozinho a cada handoff. Discovery real achou
que `board_sync.py` hoje so cria issue, nunca le `LEDGER.jsonl`, nunca
transiciona nem fecha card existente, e que `docs/AGENT_BOUNDARIES.md`,
Invariante Transversal 5, ja fecha doutrina contra board sync virar
agente ou persona. Desenho evoluiu pra um rascunho de SPEC completo,
modelo de seis estagios com RBAC por persona, transicao de meio de
fluxo automatizada condicionada a veredito ja gravado por
[SPEC-047](SPEC-047-handoff-por-veredito-reviewer-qa.md), criacao de
card e Done/Cancelled preservados como exclusividade humana ou de
vic-pm.

Causa raiz do abandono, declarada pelo dono do repositorio depois de
ver o desenho completo. Acoplamento contra o ecossistema real de
board, Jira, GitHub Projects, Trello, cada um com customizacao propria
de coluna, campo obrigatorio e workflow restrito. Automacao autonoma de
transicao, mesmo com RBAC bem desenhado, arrisca falhar em silencio ou
corromper o quadro na maioria das instalacoes reais de cliente por
variacao que o produto nao controla. O Invariante 5 original, board
sync so roda apos aprovacao humana, protege tambem contra esse caos de
configuracao externa, nao so contra falta de supervisao de IA.

### Referencias reais ja levantadas, pra nao redescobrir na hora do proximo discovery

- `board_sync.py` hoje, `template/.squad/management/tools/board_sync.py`,
  305 linhas, so `--provider {github,jira}`, `--input`, `--repo`,
  `--dry-run`, nunca le ledger nem `metadata.board`, so cria issue via
  `gh issue create` ou gera `jira_sync.sh` pro humano rodar.
- SPEC-047 ja fecha os quatro ramos de veredito entre vic-dev,
  vic-reviewer, vic-qa e vic-pm, sinal deterministico que qualquer
  desenho futuro de transicao de board deveria reusar em vez de
  inventar checador novo.
- `ref`, campo opcional do ledger, ja e o candidato natural pra
  correlacionar handoff com card sem exigir mudanca de schema, mas
  `ledger_validator.py` so confere que e string, nenhuma verificacao de
  formato nem de identidade contra a issue real.
- vic-reviewer e vic-qa sao lancadoras, o agente isolado delas e
  proibido por contrato de escrever em `.squad/management/`, qualquer
  desenho futuro que preveja disparo automatizado por essas duas
  precisa colocar a instrucao no `SKILL.md` da lancadora, nunca no
  `METODO.md` que o agente isolado le.
- Red team rodado contra o desenho RBAC completo achou quatro classes
  de risco real, todas com correcao desenhada mas nunca implementada,
  falsificacao de flag de aprovacao humana quando a mesma sessao de IA
  monta e executa o comando inteiro, mitigavel checando terminal
  interativo real em vez de flag, estado fantasma quando a chamada
  externa falha entre decidir o label e aplicar, mitigavel exigindo
  sucesso confirmado antes de avancar qualquer checkpoint, transicao
  concorrente sobrescrevendo estado mais novo por nao checar o label
  atual antes de escrever, e checkpoint compartilhado sem escrita
  atomica nem dono declarado.

### Condicao que precisa existir antes de reabrir isso

Dono do repositorio registrou explicitamente, retomar automacao de
transicao de board so faz sentido se o produto limitar suporte a
modelos Kanban estritos, colunas predeterminadas e travas reais no
Jira ou no GitHub, em vez de aceitar qualquer configuracao de cliente
como hoje. Sem essa restricao de escopo declarada primeiro, o mesmo
risco de acoplamento contra customizacao arbitraria volta a valer.

### Perguntas em aberto, nenhuma decidida ainda

- Suporte a Kanban estrito seria opcional por squad, campo novo em
  `metadata`, ou vira o unico modo suportado pra quem quiser automacao
  de transicao.
- `board_sync.py` precisaria descobrir a forma real do board do
  cliente antes de agir, `gh project field-list` ou equivalente Jira,
  ou o cliente declara a forma manualmente numa configuracao nova.
- O desenho RBAC do rascunho descartado, seis estagios, tabela de
  permissao por persona, correlacao por `ref`, continua valido como
  ponto de partida se essa restricao de escopo for aceita, ou precisa
  ser refeito do zero contra o modelo de Kanban estrito.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 5, agentes globais como adaptadores de saida de artefato da squad

Capturado em 2026-08-27. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

Agentes ou skills globais, instalados na pasta do usuario, fora da
squad instanciada, funcionando como adaptadores de saida. Exemplo
citado, transformar o mermaid que vic-arch ou vic-solution-arch produz
em formato draw.io ou Ardoq, ou transformar o desenho de processo de
negocio que vic-biz produz em PowerPoint. Esses agentes seriam
totalmente desacoplados da squad agentica, receberiam como parametro
os artefatos que a squad ja produz, e poderiam funcionar como
subagents se isso for vantajoso.

Segunda direcao do mesmo item, trazida pelo dono do repositorio junto
com o exemplo real citado abaixo, integracao com agente ou skill
global que a empresa ja mantem hoje e que gera report proprio, nao so
transformar artefato que a squad ja produziu. Sentido inverso do
mesmo mecanismo, a squad ou o instalador consumiria o report de um
agente global ja existente em vez de so exportar o que a squad
mesma escreveu.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `template/.claude/skills/vic-biz/SKILL.md`, unica geracao real de
  mermaid do produto hoje, saida em `.squad/planning/discovery/<slug>/`,
  tres arquivos, `processo.md`, `processo.json` validado contra
  `schemas/processo.schema.json`, `processo.mmd`. A propria skill
  declara postura contraria a exportacao de formato, "o mesmo
  fluxograma em Mermaid puro, nunca draw.io nem imagem binaria",
  decisao de produto que um adaptador de saida precisaria reverter ou
  contornar, nao so tecnica.
- `template/.claude/skills/vic-biz/scripts/render_bpmn_mermaid.py`,
  funcao pura, `processo.json` valido entra, string Mermaid
  deterministica sai, candidato real de entrada pra um adaptador
  consumir.
- `specifications/SPEC-031-arquitetura-solucao-enxuta.md` descreve
  `render_c4_context_mermaid.py` planejado pra vic-arch, C4 Model em
  mermaid nativo, `status: planejado`, nunca implementado, confirmado
  que o script nao existe no disco. Hoje so vic-biz gera mermaid de
  verdade, vic-arch e vic-solution-arch ainda nao.
- Nenhuma mencao a draw.io, Ardoq, PowerPoint ou pptx em nenhum outro
  lugar do repositorio, busca completa sem resultado.
- `skills/squad-preselecao/SKILL.md`, unico precedente real de agente
  global desacoplado hoje, nunca le corpo inteiro de agente terceiro
  por `Read` direto, "o carregamento de corpo inteiro de terceiros no
  contexto quebra o invariante I4", varre so `name` e `description` via
  `scripts/scan_agents.py`. `template/.squad/integration/ADVISORS.yaml`
  hoje so tem binding `advisory-readonly`, sempre nulo, nunca escreve
  arquivo nem transforma artefato. Diferente do que este item pede,
  agente que recebe artefato como parametro e devolve arquivo
  transformado em outro formato.
- `specifications/SPEC-057-instalador-copilot-subagente-real.md`, unico
  mecanismo real de "subagent" hoje, e delegacao intra squad de persona
  pra agente isolado, tipo vic-reviewer pro agente-vic-reviewer, nao
  camada global consumindo artefato da squad de fora.
- Agente global real citado pelo dono do repositorio, nao encontrado
  em busca no repositorio porque vive fora dele, na pasta do usuario,
  formato Copilot, apelido IAMASHITA, analisa microsservico Kubernetes
  e suas configuracoes de deploy, gera nota de qualidade. Primeiro
  exemplo concreto trazido pelo dono do repositorio de agente global
  de terceiro ja em uso hoje que gera report proprio, confirma que a
  necessidade de integracao com agente global de report ja existente,
  nao so adaptador de saida da squad, e real e anterior a este radar,
  precisa entrar no discovery com o mesmo peso que o exemplo de
  draw.io e PowerPoint.

### Perguntas em aberto, nenhuma decidida ainda

- Adaptador le so o artefato final ja materializado, ou precisa
  acompanhar o schema fonte, tipo `processo.schema.json`, pra
  continuar valido se a squad mudar o formato interno.
- vic-biz hoje rejeita explicitamente draw.io no texto da propria
  skill, mudar essa postura de produto e decisao que precisa vir antes
  de qualquer desenho tecnico de adaptador.
- Acionamento manual, usuario aponta pro arquivo produzido, ou hook
  automatico disparado quando vic-biz, vic-arch ou vic-solution-arch
  termina o proprio artefato.
- Relacao com squad-preselecao e `ADVISORS.yaml`. Mecanismo global
  hoje e so consultivo e read-only, invariante I1. Um adaptador de
  saida escreve arquivo novo, escopo maior que o invariante atual
  cobre, precisa decisao explicita se isso e extensao do mesmo
  mecanismo ou familia nova.
- Quantos adaptadores diferentes valem a pena manter, cada ferramenta
  de destino, draw.io, Ardoq, PowerPoint, tem formato proprio, vira N
  pacotes separados ou um so parametrizado por destino.
- IAMASHITA e agente de terceiro que a empresa ja mantem, fora do
  controle deste produto. Integracao precisaria so ler o report ja
  produzido por ele, mesmo padrao read-only que squad-preselecao ja
  usa hoje pra agente global, ou precisaria de algum tipo de contrato
  ou protocolo de chamada mais forte. Levantar tambem se existem
  outros agentes globais de report ja em uso na empresa alem do
  IAMASHITA, antes de desenhar contra um exemplo so.
- Relacao com o Item 7 deste mesmo radar, adaptador de historia pra
  modelo corporativo de escrita. Os dois pedem a mesma familia de
  agente global desacoplado, um pra artefato visual, outro pra texto,
  podem compartilhar a mesma infraestrutura de adaptador.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 6, ecossistema extensivel de templates customizados pelo usuario

Capturado em 2026-08-27. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

Sistema robusto que permitisse ao ecossistema se estender alem da
pasta `template/` unica de hoje. Uma pasta tipo `custom-templates/`
onde o usuario poderia criar templates infinitos pra qualquer tipo de
projeto, com uma serie de validadores, guardrails e facilitadores, um
frontend totalmente visual e interativo por exemplo, garantindo que
todo template criado pelo usuario permaneca valido contra o
ecossistema principal.

Angulo diferente do Item 3 ja existente neste radar. O Item 3 e sobre
o produto escolher ou combinar template por eixo de negocio declarado
em entrevista, linguagem, nuvem, produto existente versus do zero.
Este item e sobre o usuario final criar template proprio inteiro, sem
depender do catalogo que o produto ja oferece, mais parecido com um
kit de construcao de template do que com selecao de eixo.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `instalar.py`, linha 37, `for sub in ("scripts", "template",
  "prompts")`, nome fixo, sem parametrizacao de qual template usar,
  confirma que hoje so existe uma pasta de template possivel.
- Nenhuma mencao a `custom-templates`, multi template ou template
  proprio em nenhum outro lugar do repositorio, busca completa sem
  resultado.
- `template/.squad/management/tools/squad_validator.py`, hoje com doze
  checagens registradas, cresceu das onze citadas no Item 1 deste
  radar, roda contra marcador de instantiator ainda nao substituido,
  `PERSONAS_DELEGADAS` hardcoded pra `vic-reviewer` e `vic-qa`. Ou
  seja, o validador de hoje ja assume a forma exata do template unico,
  nao e generico pra qualquer template arbitrario.
- `skills/squad-validation/SKILL.md`, auditoria externa contra os seis
  invariantes I1 a I6, documentada como "nao substitui o validador da
  squad, ele audita de fora o que o de dentro deveria cobrar", ja
  existe a separacao de papel entre validador interno e externo que um
  sistema de template customizado precisaria herdar ou estender.
- `installer-ui/`, projeto Angular real ja existente, mas e GUI do
  instalador de squad a partir do template unico, nao um construtor ou
  validador visual de template.

### Perguntas em aberto, nenhuma decidida ainda

- Relacao com o Item 3 ja existente no radar. Mesma frente com escopo
  diferente, produto fecha eixo fechado de negocio versus usuario abre
  ecossistema infinito proprio, ou dois problemas paralelos que podem
  conviver, precisa decidir antes de desenhar os dois em paralelo.
- `squad_validator.py` hoje assume forma exata do template unico, nome
  fixo de persona e skill de ferramenta. Sistema de template
  customizado precisaria generalizar esse validador pra qualquer forma
  valida, ou construir validador novo especifico.
- Onde fica a fronteira entre o que e obrigatorio em qualquer template
  customizado e o que fica livre pro usuario decidir, os seis
  invariantes I1 a I6 que `squad-validation` ja audita seriam o piso
  minimo.
- Frontend visual interativo citado, e parte real do escopo deste
  item, ou fica pra depois. O produto ja tem restricao registrada de
  so git e python sem pacote externo, mesma restricao que o Item 1
  deste radar ja registrou pro instalador, um frontend interativo de
  validacao de template esbarra na mesma restricao.
- Quem valida e aprova um template customizado antes dele virar
  disponivel pro ecossistema, so o proprio usuario dono, ou existe
  curadoria central.
- Relacao com o Item 2 deste mesmo radar, agente de organizacao
  continua por dominio. `DOMINIOS.yaml` muda de forma se o template
  variar por template customizado do usuario, historico em camadas por
  dominio precisaria herdar a mesma variacao.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 7, agentes globais que adaptam historia e card pra modelo corporativo de escrita

Capturado em 2026-08-27. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

Agentes globais que pegassem a historia e o card ja escritos pela
squad e adaptassem pra qualquer modelo corporativo de escrita que uma
empresa cliente exigisse. Exemplo citado, modelo Scrum Alliance, ou
empresa que exige cenario em linguagem Gherkin, dependencias
explicitas e outros campos obrigatorios proprios.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `template/.claude/skills/vic-pm/SKILL.md`, regra 4, "historia
  amadora e proibida", toda user story ja sai com BDD, criterios de
  aceite tangiveis e artefatos de arquitetura envolvidos declarados.
- `template/.squad/planning/templates/FEATURE_SPEC_TEMPLATE.md`,
  formato real de card hoje, vinte secoes fixas, secao 3 User Story
  formato Como Quero Para, secao 6 Criterios de Aceite formato Dado
  Quando Entao, secao 8 Gherkin dedicada com bloco de codigo ja
  pronto, secao 10 Dependencias ja dividida em Features, Componentes,
  Dados, Ambiente.
- `template/ROADMAP.md`, ciclo obrigatorio por feature, item 3
  explicito, "Gherkin, especificacao de cenarios em linguagem natural
  e executavel". Confirma que Gherkin ja e estagio obrigatorio do
  ciclo hoje, nao precisa ser importado de fora.
- `scripts/squad_cards_generator.py` e as skills
  `squad-guardrails-qa`/`squad-guardrails-reviewer`, geram cards de
  fundacao, formato de configuracao de setup por catalogo, distinto do
  formato de user story de vic-pm, nao confundir os dois na hora do
  discovery.
- Nenhum adaptador de formato corporativo tipo Scrum Alliance
  encontrado hoje. `template/.claude/skills/github-issue-sync/SKILL.md`
  so replica titulo e descricao pro GitHub via `gh issue create`, sem
  nenhuma adaptacao de formato.

### Perguntas em aberto, nenhuma decidida ainda

- O produto ja escreve Gherkin nativamente hoje, dependencias
  explicitas ja tem secao propria tambem. A ideia pede adaptacao pra
  modelo de fora, ou so exportacao do que ja existe pra outro layout
  de arquivo, precisa separar os dois casos antes de desenhar.
- Modelo corporativo e coisa fixa e catalogavel, tipo N formatos
  conhecidos de mercado com Scrum Alliance entre eles, ou e sempre
  customizado por cliente e o agente precisaria aprender o formato a
  partir de exemplo fornecido.
- Fica agente global fora da squad, como a ideia pede, ou vira mais
  uma opcao dentro do proprio `FEATURE_SPEC_TEMPLATE.md`, parametrizada
  por `CLAUDE.md`, do jeito que vic-pm ja faz hoje pra nome de coluna
  de board customizado.
- Relacao com o Item 5 deste mesmo radar, adaptador de saida de
  artefato visual. Os dois pedem a mesma familia de agente global
  desacoplado, um pra diagrama, outro pra texto de historia, podem
  compartilhar a mesma infraestrutura de adaptador, decidir antes de
  desenhar os dois em paralelo.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.

## Item 8, agentes globais que geram indicador do trabalho da squad e exportam pra BI

Capturado em 2026-08-27. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

Agentes globais que criassem indicadores com base no trabalho real da
squad ja instanciada e exportassem pra ferramenta externa tipo Tableau
ou Power BI.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

- `template/.squad/management/LEDGER.jsonl`, fonte de evento bruto,
  log de transito append only, sem campo de metrica nem KPI, sem
  agregacao. Linha real de exemplo, tipo `handoff`, status `fechado`,
  de vic-arch pra vic-pm.
- `template/.squad/management/tools/ledger_validator.py`,
  `TIPOS_VALIDOS` hoje sao `handoff`, `intervencao`, `barragem`,
  `decisao`, `checkpoint`, `migracao`, nenhum tipo de indicador
  agregado existe no schema.
- `evals/`, unico harness que ja produz `REPORT.md` e `summary.json`,
  mas mede o instalador na fase de entrevista e montagem, nunca a
  squad ja instanciada trabalhando no dia a dia.
- `squad_validator.py`, so imprime texto solto no terminal, nenhum
  estado persistido, mesmo achado que o Item 1 deste radar ja
  registrou.
- `ledger_expurgo.py` e `ECOSYSTEM_LEDGER.md`, os dois historicos reais
  do produto hoje, ambos texto ou JSONL append only, nenhum gera
  metrica agregada nem tem exportador.
- Nenhuma mencao a Tableau, Power BI ou exportacao pra BI externa em
  nenhum outro lugar do repositorio, busca completa sem resultado.

### Perguntas em aberto, nenhuma decidida ainda

- Que evento vira indicador de verdade, contagem de handoff por
  persona, tempo entre abertura e fechamento de feature no
  `ROADMAP.md`, taxa de aprovacao de vic-qa e vic-reviewer, nenhum
  desses hoje e campo estruturado pronto pra agregar.
- Fonte do indicador fica so no que ja existe hoje, `LEDGER.jsonl`,
  `DOMINIOS.yaml`, saida de `squad_validator.py`, ou exige gravar
  estado novo so pra alimentar indicador, mesma pergunta que o Item 1
  deste radar ja fez pro painel de controle.
- Formato de exportacao, arquivo CSV ou JSON que o usuario importa
  manual no Tableau ou Power BI, ou integracao ativa direto com a
  ferramenta. A segunda esbarra na restricao do produto de nao falar
  direto com API externa sem confirmacao humana, mesmo padrao que Jira
  ja segue hoje.
- Relacao com o Item 1 deste mesmo radar, painel de controle do
  instalador, que ja cita indicador como funcionalidade citada sem
  desenho. Podem ser a mesma frente, indicador interno do painel
  versus exportacao externa pra BI e so a camada de saida do mesmo
  dado, ou dois produtos paralelos, decidir antes de desenhar os dois.
- Relacao com o Item 2 deste mesmo radar, agente de organizacao
  continua por dominio, que tambem cita cruzar ledger com
  `ROADMAP.md` pra distinguir feature de verdade fechada, mesmo sinal
  que um indicador de BI precisaria calcular.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, causa
raiz real por tras de cada pergunta em aberto antes de desenhar
solucao.
