---
id: SPEC-036
titulo: Mecanismo do hook de guarda, ledger do hub alcancado a partir de um spoke
severidade: planejamento
status: em discovery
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
  que o restante do produto ja usa, nunca falha silenciosa.
- O spoke precisa de algum marcador proprio, tipo um arquivo
  `.squad-spoke` na raiz do spoke, apontando o nome do servico, ou o
  hook infere o nome do servico so pelo nome da propria pasta.
- Concorrencia, dois spokes diferentes commitando ao mesmo tempo e
  escrevendo no mesmo `LEDGER.jsonl` do hub, sem nenhuma politica de
  merge existente hoje pra se apoiar, confirmado na correcao de rumo
  acima. Precisa desenhar uma politica nova, `.gitattributes` de verdade
  criado como parte desta SPEC, ou aceitar risco documentado de conflito
  manual ocasional.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `staging_guard.py` nem em
  `pipeline_common.py`.
- Nao decide o fluxo de conexao do spoke em si, isso e SPEC-038.
- Nao da ao hook nenhum poder de escrita no ledger, papel de gate
  permanece fixo, decisao fechada por esta propria correcao de rumo, nao
  reabrir sem nova revisao de doutrina.

## Criterio de Saida

- As tres perguntas acima respondidas.
- Formato exato da mensagem de erro quando o hub nao e encontrado
  escrito e revisado.
- Politica de concorrencia desenhada do zero, incluindo se
  `.gitattributes` novo entra no escopo desta SPEC ou fica pra SPEC
  separada.
- Confirmado que o mecanismo final mantem o hook como gate puro, nunca
  writer, coerente com `docs/AGENT_BOUNDARIES.md`.
