---
id: SPEC-066
titulo: iniciar_gui.bat vira preparo de ambiente completo, escopo de instalacao, pip, PATH, requirements do projeto, GitHub CLI e GITHUB_TOKEN, mesma ajuda replicada no instalador visual
severidade: medio
status: corrigido
descoberto_em: 2026-08-29
corrigido_em: 2026-08-29
fase: 10
arquivos_afetados:
  - specifications/SPEC-066-instalador-preparo-ambiente-github.md (este arquivo)
  - iniciar_gui.bat (reescrito, fluxo linear sem saida antecipada)
  - instalar_gui.py (funcoes novas checar_ambiente, instalar_requirements, salvar_github_token, rotas novas)
  - installer-ui/src/app/app.ts (signals e metodos do card de ambiente)
  - installer-ui/src/app/app.html (card novo no painel pos-instalacao)
  - installer-ui/dist/ (bundle recompilado)
  - tests/test_instalar_ambiente.py (novo)
  - specifications/README.md (linha de indice desta spec)
relacionadas:
  - SPEC-060-instalador-golden-path-copilot.md, dona do fluxo pos-instalacao que este SPEC estende sem alterar seu escopo original
---

## Objetivo

Hoje `iniciar_gui.bat` so garante que o Python existe, sai fora disso sem
checar pip, sem ajeitar PATH, sem instalar as dependencias de terceiros
que o projeto e o `template/` usam, e sem preparar nada relacionado a
GitHub, gh e GITHUB_TOKEN, que `board_sync.py` exige pra sincronizar
issues e cards. O operador so descobre o que falta quando um comando
quebra no meio de uma sessao real. Este SPEC fecha esse buraco em duas
frentes, o preparo automatico no `.bat` antes de abrir a GUI, e um
reforco equivalente dentro do proprio instalador visual, pro caso de o
operador pular o `.bat` ou algo falhar silenciosamente na primeira
passada.

## Requisitos, nas palavras do dono do produto

1. `iniciar_gui.bat` pergunta se a instalacao das dependencias e so pro
   usuario atual ou pra maquina inteira, modo admin.
2. Checa se o pip esta instalado tambem, nao so o python.
3. Ajeita o PATH quando faltar entrada necessaria pras ferramentas
   instaladas.
4. Analisa os requirements que os arquivos `.py` da pasta `template/` e
   o projeto como um todo usam, e instala.
5. Se algo falhar durante o preparo, orienta o usuario que aquele
   recurso pode fazer falta mais tarde, sem travar o fluxo inteiro por
   causa de uma falha isolada.
6. Verifica se o GitHub CLI, `gh`, esta instalado, se nao tiver instala
   tambem, seguindo o mesmo principio usado pro Python, checar, instalar,
   ajeitar PATH.
7. Orienta o usuario a gerar um token classico no GitHub com permissao
   de leitura e escrita em repositorio, escopo `repo`, e colocar esse
   token na variavel de ambiente `GITHUB_TOKEN`.
8. Atencao, as verificacoes e orientacoes de GitHub CLI e GITHUB_TOKEN
   acontecem sempre, mesmo quando o Python ja estava instalado de
   antemao, nunca ficam presas dentro do ramo de download do Python.
9. Achado durante a mesma rodada, replicar a mesma ajuda de GitHub token
   e requirements dentro do proprio instalador visual, `instalar_gui.py`
   mais a UI Angular, pro caso de o operador rodar a GUI sem passar pelo
   `.bat` ou algo ter falhado na primeira passada.

## Desenho

**`iniciar_gui.bat`, fluxo linear.** As duas saidas antecipadas de hoje,
`exit /b` logo que acha o Python no PATH ou no caminho local, desaparecem.
O arquivo passa a resolver o executavel do Python numa variavel,
`PYTHON_EXE`, e seguir em frente por um unico caminho que sempre passa
por pip, PATH, requirements, GitHub CLI e GITHUB_TOKEN antes de lancar
`instalar_gui.py` no fim. Isso cobre o requisito 8 por construcao, nao
existe mais ramo que pule as checagens de GitHub.

**Escopo de instalacao.** Pergunta unica no comeco, Enter mantem a
opcao 1, usuario, igual convencao ja usada no menu de formato do
`instalar.py`. A opcao 2, admin, so vale se `net session` confirmar que
o `.bat` ja esta rodando elevado, caso contrario o script avisa e segue
no modo usuario em vez de travar. O escopo escolhido decide a flag
`--user` do `pip install` e o `InstallAllUsers` do instalador do Python
quando ele precisa ser baixado.

**pip.** Depois de resolver `PYTHON_EXE`, roda
`PYTHON_EXE -m pip --version`. Se faltar, tenta
`PYTHON_EXE -m ensurepip --upgrade` e confere de novo, avisando se
mesmo assim continuar faltando, sem travar o resto do script.

**PATH da pasta Scripts do usuario.** Calculado via
`sysconfig.get_path('scripts', 'nt_user')` chamado no proprio Python ja
resolvido, evitando hardcode de versao. A escrita no registro usa
`[Environment]::SetEnvironmentVariable` via PowerShell contra a chave
de usuario isolada, nunca `setx` direto sobre o `%PATH%` inteiro do
processo, que arrisca truncar o valor por causa do limite de 1024
caracteres do `setx` e duplicar entradas de sistema a cada execucao.

**requirements do projeto.** `evals/requirements.txt` ja e a fonte
unica real, o levantamento de todo import de terceiro em `template/` e
na raiz do repositorio, `claude_agent_sdk`, `anthropic`, `pyyaml`,
`pytest`, `anyio`, bate exatamente com esse arquivo, nenhuma dependencia
nova precisou ser descoberta. O `.bat` roda
`PYTHON_EXE -m pip install [--user] -r evals\requirements.txt` e so
avisa em caso de falha, sem interromper o restante do preparo.

**GitHub CLI.** Checa via `where gh`. Se faltar, tenta `winget install
--id GitHub.cli` com `--scope user` ou `--scope machine` conforme o
escopo escolhido no passo 1. Sem `winget` disponivel, o script orienta
instalacao manual em vez de tentar hospedar um instalador proprio, o
nome do arquivo do instalador oficial muda a cada versao, um link fixo
pra `latest/download` quebraria na primeira atualizacao do `gh`.

**GITHUB_TOKEN.** So orientacao impressa, passo a passo pra gerar um
token classico com escopo `repo` em `https://github.com/settings/tokens`
e definir a variavel via `setx GITHUB_TOKEN` numa sessao nova. O `.bat`
nunca captura nem grava o valor do token, evita eco de segredo na tela e
no historico do terminal.

**Instalador visual, reforco equivalente.** `instalar_gui.py` ganha tres
funcoes puras, testáveis sem subir servidor HTTP, seguindo o mesmo
contrato de `print` em sucesso e `raise RuntimeError` em falha que
`/api/install` ja usa, `checar_ambiente()` le pip, `gh` e
`GITHUB_TOKEN` sem instalar nada, `instalar_requirements()` roda
`pip install --user -r evals/requirements.txt`, e
`salvar_github_token(token)` grava via `setx` e atualiza
`os.environ` do processo atual pra status refletir na hora. Tres rotas
novas, GET `/api/env-status` devolve o dict de `checar_ambiente`, POST
`/api/install-requirements` e POST `/api/set-github-token` seguem o
mesmo padrao de resposta success ou error dos outros comandos de
`do_POST`. Na UI Angular, o painel pos-instalacao "Primeira Rota" ganha
um card novo depois do checklist, mostrando o status dos tres itens,
botao pra instalar as dependencias e campo mais botao pra salvar o
token, reusando os estilos `card`, `input-group`, `btn` e o painel
`terminal` que ja existem, sem CSS novo. `checkEnv()` dispara sozinho
assim que a instalacao termina com sucesso, junto com `showOnboarding`.

## Limites

- Nao mexe na logica interna de `instalar.py` nem na geracao de agente,
  so no preparo de ambiente que roda antes, e no reforco equivalente
  dentro da GUI.
- Nao implementa `gh auth login` nem grava o token em arquivo, o
  operador guarda o segredo, a ferramenta so orienta a variavel de
  ambiente e, na GUI, oferece salvar via `setx` a pedido explicito.
- Nao cria um `requirements.txt` novo na raiz, reusa
  `evals/requirements.txt`, que ja cobre o conjunto real de dependencias
  de terceiros de todo o repositorio.
- Instalacao automatica do GitHub CLI depende de `winget`, padrao em
  Windows 10 atualizado e Windows 11, sem `winget` o script orienta
  instalacao manual em vez de arriscar um link de instalador que fica
  desatualizado a cada release do `gh`.
- O botao de reparo de requirements na GUI sempre usa `--user`, sem
  alternativa de escopo admin dentro da propria interface, o `.bat` ja
  cobre esse caso antes da GUI abrir.

## Resolucao

Implementado em 2026-08-29, no mesmo dia do registro.

`iniciar_gui.bat` reescrito em fluxo linear, `PYTHON_EXE` resolvido uma
vez e usado do fim ao fim, sem `exit /b` antes das checagens novas. Um
achado de bastidor rodou durante a propria validacao manual do `.bat`,
o `for /f` do bloco de PATH tentando capturar a saida de
`"%PYTHON_EXE%" -c "..."` com aspas simples e duplas misturadas quebra
o parser do `cmd.exe`, ele reparte o comando de forma errada e retorna
erro silencioso. Trocado por redirecionar a saida do Python pra um
arquivo temporario e ler de volta com `set /p`, testado e confirmado
idempotente, roda duas vezes seguidas sem duplicar entrada no PATH.

`instalar_gui.py` ganhou `checar_ambiente`, `instalar_requirements` e
`salvar_github_token`, as tres seguindo o mesmo contrato de `print` em
sucesso e `raise RuntimeError` em falha que os comandos existentes de
`do_POST` ja usavam, mais as rotas `GET /api/env-status`,
`POST /api/install-requirements` e `POST /api/set-github-token`. A UI
Angular ganhou o card "Ambiente Tecnico" no painel pos-instalacao
"Primeira Rota", reusando `card`, `panel`, `checklist`, `input-group` e
`btn` que ja existiam, sem CSS novo, `checkEnv()` dispara sozinho
assim que `showOnboarding` vira true. Bundle de `installer-ui/dist`
recompilado com `ng build` na mesma rodada.

Oito testes novos em `tests/test_instalar_ambiente.py`, mais a suite
completa, `pytest tests/ -q`, verde, 439 aprovados e 3 pulados sem
relacao com esta mudanca.

Achado 2, direto do dono do produto testando a propria GUI, checar so a
presenca de uma variavel chamada `GITHUB_TOKEN` nao garante que o `gh`
funciona de verdade, o nome real na maquina do operador pode ser outro,
`GITHUB_PAT` foi o exemplo citado. Trocado por `verificar_autenticacao_gh`,
que roda o mesmo `gh auth status` que `board_sync.py` ja usa antes de
sincronizar, cobrindo tanto quem logou via `gh auth login` quanto quem
exportou `GH_TOKEN` ou `GITHUB_TOKEN`, os dois unicos nomes que o `gh`
reconhece. `salvar_github_token` passou a rodar essa checagem depois do
`setx` e informa na mensagem se a autenticacao pegou ou nao. O campo
`github_token` da rota `env-status` virou `github_auth`.

Achado 3, mesma rodada, o painel pos-instalacao liberava o teste de fogo
e o botao de abrir no VS Code mesmo com o ambiente quebrado, o operador
só ia descobrir o problema no meio da conversa. O card de ambiente
passou pra frente do checklist, e um `computed` novo, `ambienteOk`,
bloqueia o botao de abrir o VS Code e o proprio checklist ate pip estar
presente e o GitHub autenticado. Pedido explicito do dono do produto,
quem nao quiser usar GitHub CLI agora pode marcar essa opcao e seguir
em frente, com aviso de que os cards iniciais do board vao exigir
cadastro manual sem a sincronizacao automatica.

Achado 4, mesma rodada, o campo de token e o opt-out continuavam
aparecendo mesmo com `gh auth status` ja confirmando autenticacao,
pedindo uma acao que nao serve pra nada. `githubAuthConfirmed`, computed
novo, esconde os dois quando `env.github_auth` ja veio `true`.

Achado 5, dono do produto pedindo dois ajustes de UX na mesma tela. O
botao "Instalar dependencias do projeto" nao mudava de rotulo depois de
instalar com sucesso, `requirementsInstalled` novo troca o texto pra
"Dependencias instaladas, reinstalar". E a caixa sys.log, unica pros
comandos install, uninstall, update, openInEditor e installRequirements,
ficava fora da vista no fim de um painel comprido, `scrollToLog()` rola
ate ela assim que qualquer uma dessas acoes comeca, e a classe `.pinned`
deixa a caixa `position: sticky` enquanto `isLoading()` for verdadeiro.

Achado 6, pedido de continuidade do dono do produto. `logPinned`, signal
proprio desacoplado de `isLoading`, mantem a caixa grudada por 20
segundos depois da acao terminar, `scheduleUnpin()` agenda `backToTop()`,
que desgruda e rola a pagina de volta ao topo. Botao manual "Voltar ao
topo" aparece no cabecalho da caixa enquanto `logPinned()` for
verdadeiro, cancela o timer e volta na hora. O card "Ambiente Tecnico"
tambem ganhou colapso automatico, `envAllGood` fecha o card sozinho
quando pip, gh e autenticacao vem todos verdes, chevron no cabecalho
reabre a qualquer momento.

Achado 7, mesma rodada, o card de soberania humana da SPEC-065 vinha
depois do botao "Abrir Repositorio no VS Code", o operador podia clicar
sem nunca ler. Card movido pra antes do botao, ganhou checkbox de
aceite explicito, `sovereignAcknowledged`, e o botao so libera com a
caixa marcada, clique sem marcar rola ate o card em vez de abrir. Achado
tecnico durante a implementacao, um replace_all as cegas trocando
`scrollToLog()` por `pinLog()` acertou tambem a chamada interna dentro
da propria definicao de `pinLog()`, criando recursao infinita que
estouraria a pilha no primeiro clique em qualquer acao. Pego em revisao
antes de build, sem chegar a rodar no navegador.

## Criterio de Saida

- `iniciar_gui.bat` nao tem mais `exit /b` antes das checagens de pip,
  PATH, requirements, GitHub CLI e GITHUB_TOKEN.
- Rodar o arquivo com Python ja instalado ainda executa as checagens de
  GitHub CLI e GITHUB_TOKEN.
- `checar_ambiente`, `instalar_requirements` e `salvar_github_token`
  cobertos por teste unitario com `subprocess.run`, `shutil.which` e
  `os.environ` simulados via monkeypatch.
- Rotas novas de `instalar_gui.py` seguem o mesmo contrato de erro dos
  endpoints existentes.
- `pytest tests/ -q` verde.

## Achado 8, pos-release v0.1.4, fallback de download do GitHub CLI

Pedido direto do dono do produto, o limite original desta spec dizia
que sem `winget` o script so orienta instalacao manual, pra nao
depender de um link de instalador que fica desatualizado a cada
release do `gh`. Decisao revista, o dono do produto forneceu a URL
fixa do pacote zip oficial, `v2.98.0`, e a estrutura de pastas
esperada, aceitando o custo de precisar atualizar essa versao no
`.bat` de tempos em tempos.

`iniciar_gui.bat` agora tenta `winget` primeiro, e se faltar ou o
`winget install` falhar, baixa
`https://github.com/cli/cli/releases/download/v2.98.0/gh_2.98.0_windows_amd64.zip`
via PowerShell, extrai em `%USERPROFILE%\github` e ajeita o PATH do
usuario pra apontar pra `%USERPROFILE%\github\bin`, mesmo mecanismo
seguro de `[Environment]::SetEnvironmentVariable` ja usado pra pasta
Scripts do Python, nunca `setx` direto sobre `%PATH%` inteiro. Testado
de ponta a ponta baixando o pacote de verdade, `gh.exe` roda e reporta
a versao correta depois da extracao. A estrutura real do zip e plana,
`LICENSE` e `bin/gh.exe` na raiz, sem pasta com nome de versao por
cima, confirmado batendo o zip de verdade antes de escrever o script.

URL fixa em `v2.98.0` comentada no `.bat` apontando pro item 1 de
`specifications/RADAR-IDEIAS-FUTURAS.md`, painel de controle agentico
do instalador resolveria essa classe de versao fixa de raiz, um agente
consultando a API de releases do GitHub em vez de link hardcoded.

## Achado 9, GITHUB_PAT no lugar de GITHUB_TOKEN, ordem importa

Achado do dono do produto, pode ser que a variavel do token esteja
guardada como `GITHUB_PAT` em vez de `GITHUB_TOKEN` dependendo do
sistema. Trocada a checagem por `gh auth status` de verdade, igual a
SPEC-066 ja fez em `instalar_gui.py`, e adicionada uma ponte
`GITHUB_PAT` para `GITHUB_TOKEN` quando a checagem inicial falha.

Bug real pego em teste contra esta maquina de desenvolvimento, que tem
`GITHUB_PAT` invalida definida e um login valido no keyring do `gh`. A
primeira versao do script setava `GITHUB_TOKEN` a partir de
`GITHUB_PAT` sem checar antes se a autenticacao ja estava ok, e o `gh`
da prioridade pra variavel de ambiente sobre a sessao logada, entao um
`GITHUB_PAT` invalido e ja presente na maquina do operador derrubaria
um login que ja funcionava. Corrigido invertendo a ordem, `gh auth
status` roda primeiro sem nenhuma alteracao de ambiente, a ponte
`GITHUB_PAT` so e tentada se essa checagem falhar e `GITHUB_TOKEN`
ainda nao existir, e desfeita se nao ajudar, pra nao deixar a sessao
pior do que estava pro resto do script.

Quatro cenarios testados com um `gh` falso compilado em C# na hora,
`csc.exe` do .NET Framework ja disponivel no Windows, autenticacao ja
ok, ponte que ajuda, ponte que nao ajuda e reverte, nada definido.
Todos batem o comportamento esperado.

## Achado 10, transparencia total e deteccao de ambiente ja pronto

Pedido direto do dono do produto, o `.bat` deve ser transparente sobre
tudo que vai conferir e instalar, apresentacao mais amigavel, deixar
claro logo de cara que depois a interface visual abre e o operador nao
precisa instalar nada de novo, e ter inteligencia pra detectar sozinho
quando o ambiente ja esta pronto.

Secao 0 nova, diagnostico so leitura antes de qualquer pergunta,
resolve `PYTHON_EXE` de forma equivalente a secao 2 sem baixar nada,
confere pip, um import de sonda contra os cinco pacotes reais de
`evals/requirements.txt` pra nao precisar rodar `pip install` de novo
so pra confirmar que ja esta tudo la, `gh` no PATH e `gh auth status`.
Imprime uma lista OK ou FALTA por item. Se os cinco vierem OK, pula
direto pro lancamento da GUI via `goto :lancar_gui`, sem nem perguntar
o escopo de instalacao. Se alguma coisa faltar, avisa que so vai cuidar
do que estiver marcado FALTA e que da proxima vez o `.bat` reconhece
sozinho que ja esta pronto.

Bug real pego durante o teste desta secao, nao relacionado a ela.
`if not defined GH_OK ( ... )`, dentro da secao 6, tinha um bloco de
seis linhas de comentario `::` referenciando o item do painel de
controle agentico, e comentario `::` dentro de bloco parentizado quebra
o parser do `cmd.exe`, "O sistema nao pode encontrar a unidade
especificada", tres vezes, sem abortar o script mas sujando a saida.
Corrigido trocando por `rem`, unico jeito seguro de comentar dentro de
bloco em batch. Auditado o arquivo inteiro atras de outras ocorrencias
do mesmo padrao, so essa existia.

Testado com um `gh` falso compilado em C#, PATH restrito excluindo a
pasta do GitHub CLI real pra simular ausencia sem quebrar Python nem
winget, dois cenarios, tudo ja instalado pula direto pra GUI sem
perguntar nada, e falta GitHub CLI mostra a lista certa e segue o fluxo
normal ate o fim sem erro.

## Achado 11, template/requirements.txt separa usuario normal de quem desenvolve a Fabrica

Achado do dono do produto, `evals/requirements.txt` e pesado demais
pro usuario normal, carrega `claude-agent-sdk` e `anthropic`, coisa de
quem desenvolve ou testa a propria Fabrica, nao de quem so quer montar
uma squad. `template/requirements.txt`, arquivo novo criado pelo dono
do produto com `pyyaml` e `pytest`, e o que a squad instanciada
realmente precisa pra funcionar no dia a dia.

`iniciar_gui.bat`, secao 5, e `instalar_gui.py`,
`instalar_requirements`, agora instalam `template/requirements.txt`
por padrao. `instalar_requirements` ganhou parametro `dev=False`, com
`dev=True` apontando pra `evals/requirements.txt`, a rota HTTP
continua chamando sem o parametro, sem opcao de modo dev na GUI ainda,
so a funcao pura fica pronta pra isso.

Secao 8 nova no `.bat`, depois do token e antes do lancamento, pergunta
opcional, "instalar os componentes de teste de hardening agora", padrao
nao, Enter mantem. Se sim, confere `where claude` e avisa se faltar,
`claude_agent_sdk` chama o comando `claude` por baixo pra dirigir
sessao, depois instala `evals/requirements.txt`. Secao 0, diagnostico,
tambem trocou a sonda de import de cinco pacotes pra so `yaml` e
`pytest`, batendo o novo arquivo alvo do usuario normal.

Dois testes novos em `tests/test_instalar_ambiente.py` travando qual
arquivo cada modo usa, `dev=False` bate `template/requirements.txt`,
`dev=True` bate `evals/requirements.txt`. Testado de ponta a ponta com
PATH restrito simulando GitHub CLI ausente, respondendo a pergunta do
modo dev com "s", `claude` encontrado, os dois `pip install` rodam
contra os arquivos certos e terminam limpos.
