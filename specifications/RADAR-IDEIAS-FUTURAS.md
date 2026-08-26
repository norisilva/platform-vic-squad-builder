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
