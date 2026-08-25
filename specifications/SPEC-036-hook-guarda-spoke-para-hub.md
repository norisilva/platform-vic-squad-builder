---
id: SPEC-036
titulo: Mecanismo do hook de guarda, ledger do hub alcancado a partir de um spoke
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-036-hook-guarda-spoke-para-hub.md (este arquivo)
  - template/.squad/management/tools/staging_guard.py (a estender, quando fechado)
  - scripts/pipeline_common.py (resolvedor de hooks existente, reuso a confirmar)
---

## Objetivo

Especificar como o hook de guarda, que hoje bloqueia um commit sem
marcador de handoff dentro do proprio repositorio da squad, passa a
enxergar o ledger do hub a partir de um commit feito dentro de um spoke.
Depende de [SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md)
pro modelo de pasta e de
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) pro formato exato
do campo que a linha nova precisa preencher.

## Correcao de rumo, depois de revisao ceptica

Duas premissas da primeira versao desta SPEC se provaram erradas, achadas
numa auditoria contra o codigo real e contra a doutrina ja publicada.

**Primeira, o hook nao registra nada hoje.** A primeira versao descrevia
`staging_guard.py` como "o hook de guarda, que hoje valida e registra
handoff no commit". Falso na parte "registra". Lido o arquivo real,
`staging_guard.py` e um hook `commit-msg` que so bloqueia o commit se a
mensagem nao tiver o marcador `[handoff]`, `[intervencao]` ou
`[estrutural]`, nunca escreve nada em `LEDGER.jsonl`. Quem grava a linha
do ledger hoje e a propria skill lancadora da persona, por edicao de
arquivo, antes do commit acontecer, exatamente como
`docs/AGENT_BOUNDARIES.md` documenta, "agente isolado nunca escreve no
ledger... a skill lancadora grava". A primeira versao desta SPEC propunha
dar ao hook, um script deterministico, o poder de escrever a linha
sozinho, contradizendo essa doutrina diretamente. Corrigido abaixo, o
hook continua so bloqueando, nunca escrevendo.

Precisao adicional, achada na auditoria desta rodada de fechamento. O
paragrafo acima descreve o bloqueio como se todo commit sem marcador
fosse barrado, impreciso. Confirmado contra `staging_guard.py` linhas 163
a 201, o marcador so e exigido quando os arquivos staged cruzam dominios
de donos diferentes sem interseccao comum, `if intersecao: return 0`
antes de checar o marcador. Commit que toca so caminhos do mesmo dominio
passa sem exigir marcador nenhum. Nao muda nenhuma decisao desta SPEC,
correcao de precisao de texto.

**Segunda, nao existe politica de merge union hoje.** A primeira versao
tratava "a politica de merge union ja documentada pro ledger" como fato
assentado em `.gitattributes`. Verificado contra o repositorio real,
nenhum arquivo `.gitattributes` existe na raiz nem em `template/`, e
nenhuma politica de merge pro ledger esta configurada em lugar nenhum do
codigo. Existe uma afirmacao parecida em `docs/guia-do-usuario.html`, FAQ
publicada, "o ledger tem politica de merge union em `.gitattributes`",
que tambem nao tem lastro no codigo real, achado que fica registrado
aqui mas corrigido a parte, fora do escopo desta SPEC, ver nota no indice
de `specifications/README.md`. Pra esta SPEC, a consequencia pratica e,
a pergunta de concorrencia abaixo fica genuinamente em aberto, sem rede
de seguranca existente pra se apoiar.

## Por que a distancia fisica ficou simples depois do item A fechar

Hub e spoke moram na mesma maquina, na mesma arvore de pasta, o spoke
aninhado dentro do hub. O caminho do ledger a partir de dentro do spoke e
um caminho relativo pra cima, sem rede nem credencial envolvida,
diferente de um cenario onde hub e spoke estivessem em maquinas ou
runners diferentes. Isso simplifica achar o arquivo, nao muda quem tem
permissao de escrever nele.

## Mecanismo corrigido

A skill lancadora continua sendo a unica que escreve linha no ledger,
sem mudanca de autoridade nenhuma em relacao ao modelo de hoje. A unica
coisa que muda e o caminho que ela resolve antes de escrever, em vez de
`./.squad/management/LEDGER.jsonl` do proprio repositorio, ela resolve o
caminho subindo a arvore de pasta a partir do diretorio de trabalho atual
ate achar uma pasta com `.squad/management/LEDGER.jsonl`, mesma logica de
"caminhar pra cima ate a raiz" que o proprio Claude Code ja usa pra
descobrir `.claude/skills`, registrado em SPEC-032, agora reaproveitada
pra resolver o ledger tambem.

O hook de git instalado em cada spoke, mesmo resolvedor de
`scripts/pipeline_common.py` que `squad_builder.py` ja usa hoje pra
instalar hook respeitando `core.hooksPath`, conforme SPEC-025, ganha um
passo novo, mas continua so validando, nunca escrevendo. Ele resolve o
caminho do hub do mesmo jeito, sobe a arvore ate achar
`.squad/management/LEDGER.jsonl`, confere que uma linha correspondente
ao commit atual ja existe la, gravada antes pela skill, e bloqueia o
commit se nao existir. O papel do hook continua sendo gate, nunca writer,
identico ao papel que `staging_guard.py` ja tem hoje, so que agora
olhando pro ledger do hub em vez do ledger local.

## Perguntas a fechar

- Quantos niveis o hook sobe procurando o hub antes de desistir, e qual
  mensagem de erro aparece se nao achar, mesmo padrao de erro explicito
  que o restante do produto ja usa, nunca falha silenciosa. Fechado, ver
  "Decisao fechada 1" abaixo.
- O spoke precisa de algum marcador proprio, tipo um arquivo
  `.squad-spoke` na raiz do spoke, apontando o nome do servico, ou o
  hook infere o nome do servico so pelo nome da propria pasta. Fechado,
  ver "Decisao fechada 2" abaixo.
- Concorrencia, dois spokes diferentes commitando ao mesmo tempo e
  escrevendo no mesmo `LEDGER.jsonl` do hub, sem nenhuma politica de
  merge existente hoje pra se apoiar, confirmado na correcao de rumo
  acima. Precisa desenhar uma politica nova, `.gitattributes` de verdade
  criado como parte desta SPEC, ou aceitar risco documentado de conflito
  manual ocasional. Fechado, ver "Decisao fechada 3" abaixo.

## Decisao fechada 1, limite de tres niveis, mensagem de erro explicita

Duas coisas verificadas separadamente aqui, uma contra o codigo real
deste repositorio, outra por comando real de git, nenhuma das duas por
suposicao.

Primeiro, contra `scripts/pipeline_common.py`, funcao `instalar_hooks_git`
e o dict `HOOKS`, linhas 47 a 50 e 89 a 135, confirmado que o hook
`commit-msg` instalado hoje e um script `#!/bin/sh` que roda
`staging_guard.py` por caminho relativo, nunca absoluto.

Segundo, o comportamento de qual diretorio de trabalho o git usa pra
rodar esse hook, que `pipeline_common.py` nao fixa nem documenta, testado
agora por comando real, nao por conhecimento geral nao verificado. Criado
repositorio git temporario com hook `commit-msg` gravando `pwd` num
arquivo, commit disparado de dentro de uma subpasta aninhada tres niveis
abaixo da raiz, `nested/deep/`. Resultado real, o hook rodou com o
diretorio de trabalho igual a raiz do repositorio, nunca a subpasta de
onde o comando `git commit` foi chamado, git normaliza isso sozinho antes
de invocar qualquer hook. Pro spoke, isso significa que o diretorio de
trabalho no momento da busca ja e sempre a raiz do proprio spoke, mesmo
que a pessoa tenha rodado `git commit` de dentro de uma subpasta do
spoke, um nivel abaixo do hub conforme o modelo de pasta fechado em
SPEC-032, `hub-squad/servico-pagamento/`, nunca spoke aninhado dentro de
outro spoke.

Limite fechado em tres niveis acima do diretorio de trabalho atual, dois
a mais que o minimo estrutural de um nivel que o modelo de pasta exige e
que o teste real acima confirma ser sempre suficiente sozinho. Margem
existe so pra tolerar cenario que esta SPEC nao testou, `core.hooksPath`
apontando pra fora do spoke ou worktree, nunca pra "usuario commitando de
uma subpasta", risco ja eliminado pelo teste real. Margem pequena de
proposito, nunca grande o bastante pra atravessar boa parte da arvore de
arquivos do usuario, que projetou dezenas de repositorios proprios no
disco, ver SPEC-032, alguns possivelmente hub de squads diferentes lado a
lado. Subir sem limite correria o risco real de achar
`.squad/management/LEDGER.jsonl` de um hub errado, silenciosamente, o
oposto do que "nunca falha silenciosa" exige.

Mesmo limite e mesma logica de busca valem tanto pro hook, que so le,
quanto pra skill lancadora, que escreve, ja que "Mecanismo corrigido"
acima descreve as duas subindo a mesma arvore pelo mesmo motivo. Um
resolvedor so, compartilhado pelas duas pontas quando a implementacao
acontecer, evita o mesmo risco de achar hub errado se cada lado tivesse
sua propria busca com limite diferente.

Mensagem de erro fechada, mesmo padrao `[FALHA]` que `staging_guard.py` e
`squad_validator.py` ja usam hoje, mesmo texto pro hook e, com o rotulo
inicial trocado pra refletir quem chama, pra skill lancadora,

```
[FALHA] guarda de staging nao achou o hub, subiu 3 pastas a partir de
<diretorio atual> procurando .squad/management/LEDGER.jsonl e nao achou.
Confirme que este commit esta sendo feito dentro de um spoke registrado
corretamente, ou que o hub nao foi movido ou renomeado depois do
registro.
```

Commit bloqueado quando essa mensagem aparece, mesmo comportamento de
saida diferente de zero que todo `[FALHA]` deste produto ja tem. Skill
lancadora que nao acha o hub trata como falha explicita da mesma forma,
nunca grava linha nenhuma nem deixa o commit prosseguir sem handoff
correspondente.

## Decisao fechada 2, sem marcador proprio, nome inferido da propria pasta

Nenhum arquivo `.squad-spoke` novo. O hook infere o nome do servico
direto do nome da propria pasta do spoke, o mesmo valor que
`Path.cwd().name` devolve quando o hook roda com o diretorio de trabalho
na raiz do spoke, conforme "Decisao fechada 1" acima.

Duas razoes reais, nao preferencia. Primeira, consistencia com o unico
mecanismo real que ja existe hoje pra saber quais spokes uma squad hub
tem, `detectar_spokes()` em `squad_validator.py`, linhas 107 a 117,
confirmado no levantamento de SPEC-035, que ja usa exatamente o nome da
pasta como identificador do spoke, nunca um arquivo de marcador. Um
`.squad-spoke` com conteudo proprio abriria uma segunda fonte de verdade
pro mesmo dado, com risco real de divergencia entre o nome que o arquivo
declara e o nome real da pasta, sem nenhum ponto do codigo hoje cruzando
os dois pra pegar esse desvio. Segunda, `.squad-spoke` contradiria a
descricao do Fluxo 2 de registrar spoke, especificada em
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md), que ja declara "Nao
cria `.squad/` nem `.claude/` dentro do spoke, o spoke fica sem
configuracao propria por design, ver SPEC-032".

Correcao de rumo, achada nesta propria auditoria. A primeira versao deste
paragrafo atribuia essa citacao a SPEC-032 diretamente, chamando-a de "ja
fechada". Errado nas duas partes, verificado buscando o texto exato em
`specifications/SPEC-032-fundamentos-discovery-microservicos.md` inteira,
que nao contem essa frase nem equivalente, so o modelo de pasta em
diagrama. A frase real mora em SPEC-038, linha 48 a 49, que so cita
SPEC-032 como pano de fundo do modelo de pasta, sem repetir essa garantia
la. SPEC-038 hoje esta `corrigido`, os tres fluxos, incluindo o Fluxo 2 de
registrar spoke, tem implementacao real e validada, e essa frase
especifica sobre o spoke ficar sem configuracao propria continua
descrevendo o Fluxo 2 corretamente, corrigido pra citar a fonte certa com
o status real dela. Um
arquivo de marcador continua sendo configuracao propria do spoke, ainda
que pequena, o oposto exato do que essa descricao ja fechada do Fluxo 2
exige. Nome de pasta como unica fonte de identidade de servico, sem
excecao.

## Decisao fechada 3, concorrencia, risco documentado aceito, `.gitattributes` fora de escopo

Correcao de rumo, achada nesta propria rodada de fechamento. A pergunta
original enquadrava a questao inteira como "politica de merge... sem
`.gitattributes`", mas isso mistura dois problemas tecnicos diferentes.
Confirmado lendo [SPEC-044](SPEC-044-politica-merge-ledger-jsonl.md)
inteira, ja `corrigido`, o cenario que `.gitattributes` resolveria, duas
branches git divergentes cada uma adicionando linha nova, e um caso que o
formato JSONL append-only mais o merge de texto padrao do git ja resolve
sozinho na maioria dos casos, sem merge driver customizado nenhum, e o
caso residual real, duas pessoas escolhendo o mesmo proximo `SQ-NNN`, ja
e pego por `ledger_validator.py`, checagem de id duplicado, confirmada no
codigo real. SPEC-044 ja registrava explicitamente que essa mesma decisao
ficava pendente aqui.

O risco real do cenario hub e spokes nao e esse. Hub e spoke moram na
mesma maquina, ver secao acima, e a skill lancadora grava a linha do
ledger por edicao direta de arquivo, leitura do conteudo atual mais
escrita do conteudo inteiro de volta, nunca por um comando de append
atomico. Duas sessoes distintas, cada uma trabalhando dentro de um spoke
diferente, gravando handoff no mesmo `LEDGER.jsonl` do hub em janelas de
tempo genuinamente sobrepostas, é uma corrida de escrita de arquivo
comum, fora do git inteiramente, git so entra em cena depois, no commit.
Se as duas leituras acontecerem antes de qualquer escrita, a escrita que
vence por ultimo sobrescreve o arquivo inteiro, apagando a linha da outra
sessao sem deixar rastro nenhum, nao gera id duplicado pra
`ledger_validator.py` pegar, porque a linha perdida nunca chega a
existir no arquivo final. Pior que o cenario que motivou a duvida
original, e `.gitattributes` nao ajuda em nada aqui, esse mecanismo so
atua durante `git merge`, nunca durante duas escritas de working tree
concorrentes antes de qualquer commit acontecer.

Esse risco ja existe hoje, numa squad de repositorio unico, sempre que
duas sessoes de IA distintas tentam gravar handoff no mesmo `LEDGER.jsonl`
ao mesmo tempo, nao e um risco criado por esta SPEC. O modelo hub e
spokes amplifica a chance real de acontecer, porque convida N sessoes
paralelas, uma por spoke sendo trabalhado ao mesmo tempo, todas
escrevendo no mesmo arquivo compartilhado, em vez de uma squad por sessao
como o modelo de hoje tende a ser usado.

Decisao, `.gitattributes` fica fora do escopo desta SPEC, nao resolveria
o risco real de qualquer forma. Risco aceito e documentado, mesma
segunda saida que a pergunta original ja propunha, nao a primeira.
Validacao empirica fica deferida a
[SPEC-041](SPEC-041-fixture-simulacao-hub-e-spokes.md), cenario de dois
spokes de mentira simulando handoff em janela sobreposta contra o mesmo
hub, mesmo padrao de decisao que SPEC-032 ja usa pro risco residual do
Copilot com `.git` aninhado, mecanismo real de mitigacao, escrita
atomica ou trava de arquivo na skill lancadora, fica registrado como
melhoria possivel pra quando essa validacao empirica confirmar que o
risco se materializa na pratica, nao desenhado a cegas agora.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `staging_guard.py` nem em
  `pipeline_common.py`.
- Nao decide o fluxo de conexao do spoke em si, isso e SPEC-038.
- Nao da ao hook nenhum poder de escrita no ledger, papel de gate
  permanece fixo, decisao fechada por esta propria correcao de rumo, nao
  reabrir sem nova revisao de doutrina.

## Criterio de Saida

- As tres perguntas acima respondidas, feito.
- Formato exato da mensagem de erro quando o hub nao e encontrado
  escrito, feito, ver "Decisao fechada 1". Decidido pelo arquiteto com
  autoridade delegada pelo usuario, "pode seguir a sequencia inteira",
  mesmo padrao de registro honesto de nivel de confirmacao que SPEC-033,
  SPEC-035 e SPEC-038 ja usam.
- Politica de concorrencia desenhada do zero, incluindo se
  `.gitattributes` novo entra no escopo desta SPEC ou fica pra SPEC
  separada, feito, ver "Decisao fechada 3", fora de escopo, nao resolve o
  risco real, risco documentado aceito com validacao deferida a
  SPEC-041.
- Confirmado que o mecanismo final mantem o hook como gate puro, nunca
  writer, coerente com `docs/AGENT_BOUNDARIES.md`, feito, nenhuma das tres
  decisoes fechadas nesta rodada muda quem escreve o ledger, so como o
  hook acha o caminho e como ele resolve o nome do spoke.

Todos os itens fechados. SPEC-036 fechou como `planejado` e depois como
`corrigido`, mecanismo implementado e validado. `staging_guard.py`
resolve a raiz do hub subindo ate `NIVEIS_BUSCA_HUB = 3` pastas e imprime
a mensagem `[FALHA]` exata especificada na "Decisao fechada 1" quando nao
acha, e `spoke_registrador.py` instala o hook `commit-msg` no spoke
apontando pro `staging_guard.py` do hub, ver
`tests/test_staging_guard.py` e `tests/test_spoke_registrador.py`.
