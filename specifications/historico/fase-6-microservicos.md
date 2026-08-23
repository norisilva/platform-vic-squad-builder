---
proposito: narrativa completa de correcoes de rumo, revisoes cepticas e decisoes da Fase 6, squad para sistema em microservicos. Movido pra fora de specifications/README.md pra manter o indice principal enxuto, ver nota la
---

# Historico narrativo, Fase 6

Este arquivo carrega o audit trail detalhado de cada fechamento, correcao
e revisao ceptica da Fase 6. `specifications/README.md` mantem so a
tabela de status e um resumo curto por SPEC, aponta pra este arquivo pra
quem precisar do detalhe completo de como cada decisao foi tomada.

Discovery em andamento, conduzido por perguntas estruturadas antes de
qualquer desenho, causa raiz real identificada, o modelo de dados do
produto assume implicitamente uma squad por repositorio, mercado alvo
opera em microservicos, uma squad cobrindo varios repositorios do mesmo
produto. Primeira tentativa de registro consolidou tudo em duas SPECs so,
corrigido depois de feedback direto do usuario, o tamanho real da mudanca
exige uma unidade de trabalho fechada por decisao, mesmo padrao que o
resto deste catalogo ja segue desde a Fase 0. Treze SPECs agora,
SPEC-032 fundacao com a causa raiz e o unico item ja fechado com fato
verificavel, descoberta de configuracao pelos dois clientes de IDE que o
produto precisa suportar, Claude Code e GitHub Copilot, sessao de IA
precisa abrir com a raiz exatamente dentro do repositorio hub, status
geral ainda `em discovery` porque o risco residual do Copilot com `.git`
aninhado so fecha empiricamente via SPEC-041. Das SPECs derivadas,
SPEC-033, SPEC-034 e SPEC-039 ja fecharam design, status `planejado`,
narradas abaixo. SPEC-035, SPEC-036, SPEC-037, SPEC-038, SPEC-040,
SPEC-041 e SPEC-043 continuam `em discovery`, decisao de schema,
mecanismo de hook, distribuicao de guardrail, fluxo de montagem,
validador, fixture de validacao e migracao, nenhuma fechada ainda.
SPEC-042, extensao de VS Code, trilha separada por pedido explicito do
usuario, tambem `em discovery`, dependente das demais pra comecar a
propria fase de escrita. SPEC-044, achado de documentacao promovido de
backlog durante a revisao ceptica, unica com status `corrigido`, porque
foi implementacao de fato, edicao de arquivo real, nao so decisao de
design como as demais desta fase.

Correcao de rumo, achada por pedido direto do usuario checando se o
status das SPECs fechadas tinha propagado pro texto deste indice. O
frontmatter de cada arquivo individual e a tabela do README ja estavam
sincronizados, conferido campo a campo, mas o paragrafo de abertura
tinha ficado parado na versao anterior a qualquer fechamento, afirmando
"SPEC-034 a SPEC-041... nenhuma fechada ainda" quando SPEC-034 e
SPEC-039 ja estavam fechadas ha varias rodadas, contradizendo os
proprios paragrafos logo abaixo que narram exatamente esses dois
fechamentos. Corrigido acima pra refletir o estado real por SPEC.

SPEC-033, vocabulario e taxonomia, fechada, status `planejado`, primeira
das SPECs derivadas a fechar de verdade. Decisao malha versus sistema
resolvida a favor de `malha`, decidido pelo arquiteto com autoridade
delegada pelo usuario, "faca apenas a proxima spec", nao termo a termo
revisado pessoalmente por ele, ecoa vocabulario que o mercado alvo do
produto, microservicos, ja reconhece. Vocabulario formal da Fase 6 a
partir de agora, squad, hub, spoke, servico, malha, montar, registrar.

Terceira camada de revisao ceptica, pedida pelo usuario logo depois do
fechamento, "revise o que voce fez", achou o proprio SPEC-033 se
contradizendo nesse mesmo fechamento, tabela de termos com tres status
ainda `Proposto` enquanto o Criterio de Saida ja alegava confirmacao
completa, e uma alegacao de verificacao de colisao "linha a linha" que so
tinha sido executada de verdade pra um termo, "Registrar", nao pra
"malha", que colide com um uso solto da mesma palavra em
`docs/presentation/roteiro-demo-construcao-agent.md`. Os dois corrigidos,
tabela consistente agora, colisao de "malha" avaliada e aceita por
desambiguacao de contexto, nao mais alegacao sem verificacao real por
tras.

SPEC-034, convivencia entre os dois modelos, fechada em seguida, status
`planejado`. Unico item que faltava dependia de SPEC-038 especificar a
mecanica exata da pergunta de default do `squad-entrevistador`, hub e
spokes ou repositorio unico. Resolvido fechando so essa fatia especifica
dentro de SPEC-038, mensagem exata da pergunta e comportamento de
resposta ambigua definidos, sem precisar fechar SPEC-038 inteira, que
continua `em discovery` com quatro outros itens proprios em aberto,
perguntas de agente e limite de spoke, tensao de doutrina Fabrica versus
Produto, contrato de entrada e saida, exemplo passo a passo.

Correcao de rumo achada pela propria sessao antes de pedir revisao
externa, a primeira versao da mecanica de default desenhava prompt de
estilo terminal, colchete com letra maiuscula e default automatico depois
de duas tentativas, copiando o padrao de `instalar.py`. Errado,
`squad-entrevistador` e agente conversacional, nao script de CLI, e ja
tem regra propria de nunca assumir valor ambiguo, sempre repetir a
pergunta ate obter resposta explicita, mesma disciplina que os campos
Alvo e Tipo da entrevista classica ja aplicam. Corrigido antes de mandar
pra revisao externa desta vez, sem default silencioso nenhum.

Revisao externa rodada mesmo assim, achou mais cinco pontos finos, nenhum
grave. Secao `Decisao` de SPEC-034 descrevia o comportamento novo do
`squad-entrevistador` em tempo presente, como se ja implementado, quando
a propria SPEC ainda nao autoriza nenhuma edicao nele, corrigido pra
tempo futuro condicional. A pergunta nova de SPEC-038 nao seguia o
formato de item de lista com variavel de template que as seis perguntas
reais do agente ja usam, corrigido, ganhou campo `Topologia`, variavel
`{{TOPOLOGIA_REPOSITORIO}}`, valores literais `hub` ou `unico`. A frase
cabecalho "Regra inegociavel para Alvo e Tipo" no arquivo real do agente
precisa citar o campo novo tambem quando implementada, registrado.
Caminho do formulario, `SQUAD_FORM_INICIO`, nao tinha garantia explicita
de nunca assumir default, agora declarado, mesmo tratamento `PENDENTE`
que `board` e `tipo_projeto` ja tem em `intake_parser.py`, confirmado
contra o codigo real.

SPEC-039, board multi repositorio, fechada em seguida, status
`planejado`. Confirmado contra documentacao oficial que `gh project
item-add` e comando real, sintaxe exigindo numero, dono e URL da issue,
nao so numero como a primeira leitura tinha sugerido. Numero e dono do
Project do GitHub vem de `metadata.github_project_number` novo em
`DOMINIOS.yaml`, nulo por padrao, `board_sync.py` pula a chamada sem
erro se ausente, mesmo espirito de modo degradado que `ADVISORS.yaml` ja
usa. Jira usa label, nao componente, pra nao exigir setup previo no
admin do Jira. Achado durante o trabalho, fora do escopo desta SPEC pra
resolver, `guardrails_extractor.py` presume uma stack so pra squad
inteira, `tipo_projeto` unico, o que nao funciona pra spoke com stack
diferente do resto da squad, registrado como risco cruzado com SPEC-037,
que ganhou o mesmo registro.

Revisao externa achou dois pontos reais depois do fechamento. Primeiro,
o mesmo erro de tempo verbal que ja tinha acontecido em SPEC-034 voltou
aqui, corpo do texto descrevendo `board_sync.py` como se ja soubesse
pular `gh project item-add` e resolver `servico` pra `repo`, quando nada
disso existe no codigo real ainda. Corrigido em todo o arquivo pra tempo
futuro condicional, com nota explicita de que foi verificado contra
`board_sync.py` de verdade. Segundo, mais serio, a formula proposta pro
label do Jira, `servico-<slug-do-spoke>`, contradizia o proprio exemplo
do mesmo arquivo, aplicada em cima de um valor que ja vem prefixado ela
duplicaria o prefixo, `servico-servico-pagamento`. Corrigido, o label
passou a ser o valor literal do campo `servico`, sem formula de
concatenacao nenhuma.

Terceira rodada de revisao ceptica em SPEC-039 achou tres pontos reais
a mais. Primeiro, o Contrato do campo `servico` fechava uma forma de
resolucao contra `metadata.github_repo_slug` em `DOMINIOS.yaml`, "buscado
em DOMINIOS.yaml", sem registrar que SPEC-035, dona real desse schema,
continua em discovery e ainda nao decidiu se esse campo vira lista de
slugs ou bloco de metadata por spoke. Corrigido, dependencia registrada
explicitamente em `Limites` e num novo item de Criterio de Saida.
Segundo, o exemplo de GitHub reaproveitava o mesmo dono, `norisilva`,
tanto pro hub quanto pro spoke, mascarando o caso real onde os dois tem
donos diferentes, apesar da regra escrita dizer que o `--owner` vem do
hub. Corrigido, exemplo reescrito com donos deliberadamente diferentes
pro hub e pro spoke. Terceiro, mesmo padrao de tempo verbal recorrente
voltou de novo numa unica frase que tinha escapado da correcao anterior,
"mesmo slug que DOMINIOS.yaml usa pro spoke", presente do indicativo
afirmando que o schema real ja tem essa nocao hoje, quando nenhum dos
tres `DOMINIOS.yaml` reais do repositorio tem campo `servico`. Corrigido
pra tempo futuro condicional.

Segunda correcao de rumo dentro do proprio SPEC-034, primeira versao
propunha repositorio unico como padrao e hub e spokes como opcional, o
usuario apontou que a direcao inteira estava invertida, mercado alvo
opera majoritariamente em microservicos, padrao errado forcaria a maioria
real dos usuarios a passar por fricao extra. Corrigido, hub e spokes e o
padrao assumido, repositorio unico e o caso especial declarado, mesma
inversao propagada pro texto de SPEC-038. Migracao de squad existente pra
hub, que a primeira versao de SPEC-034 tinha registrado so como lacuna,
virou SPEC-043 propria por pedido explicito do usuario, produto precisa
atender microservicos de verdade, detalhe completo exigido mesmo sem
autorizacao de implementacao ainda.

Revisao ceptica completa rodada contra as doze SPECs, tres leituras em
paralelo sem acesso a nenhuma conversa anterior, so aos arquivos em disco,
mesma metodologia que ja achou SPEC-025 a SPEC-028. Achado mais serio,
SPEC-036 dava ao hook de git poder de escrever direto no ledger do hub,
contradizendo a doutrina "agente isolado nunca escreve no ledger... skill
lancadora grava" de `docs/AGENT_BOUNDARIES.md`, com a premissa de que
`staging_guard.py` ja fazia isso hoje sendo falsa, o hook so bloqueia
commit sem marcador, nunca escreveu nada. Corrigido, hook volta a ser gate
puro, skill lancadora continua a unica escritora, so o caminho resolvido
muda. Achado tambem que SPEC-038, Fluxo 2, e SPEC-043 fazem a Fabrica
tocar squad ja instanciada fora das duas excecoes nomeadas em
`docs/ARCHITECTURE.md`, sem reconciliar isso, registrado agora como
decisao em aberto explicita nas duas SPECs, nao mais silenciosa. Achado
que SPEC-035 atribuia a regra de prefixo mais longo vence a
`squad_validator.py`, quando o dono real e `staging_guard.py`, corrigido.
Achado que nenhuma politica de merge union pro ledger existe em
`.gitattributes` neste repositorio, apesar de SPEC-036 tratar isso como
fato assentado, corrigido pra pergunta em aberto de verdade, ver Backlog
rastreado em `specifications/README.md` pro achado relacionado em
`docs/guia-do-usuario.html`. Mais quatro correcoes menores de
consistencia, referencia cruzada faltando em SPEC-032 e SPEC-043, titulo
de SPEC-034 na tabela em ordem trocada em relacao ao proprio arquivo, e
dois itens de criterio de saida que prometiam decisao sem cobrar o
fechamento dela.

Segunda camada de revisao ceptica, rodada por uma sessao de IA diferente
usando o prompt de handoff registrado em
`REVISAO_SESSAO_HUB_SPOKES_HANDOFF.md`, na raiz do repositorio, achou mais
seis pontos reais, verificados por mim antes de corrigir. Achado mais
serio, SPEC-042 reintroduzia o mesmo risco que SPEC-036 ja tinha fechado,
um comando de paleta da extensao de VS Code descrito como escritor de
`LEDGER.jsonl` sem nunca dizer que a skill lancadora continua sendo a
unica autorizada, corrigido, virou decisao em aberto explicita na propria
SPEC-042, nao mais suposicao silenciosa. Achado que o titulo formal de
SPEC-033 incluia "malha" como termo ja decidido, contradizendo o proprio
corpo do arquivo, corrigido. Achado que o Criterio de Saida de SPEC-040
prometia documentacao que nao existe, a skill `squad-validation` documenta
`validar-squad.py`, script diferente de `squad_validator.py`, que e o
arquivo que aquela SPEC de fato estende, corrigido. Mais tres correcoes de
referencia cruzada faltando entre SPEC-038, SPEC-041, SPEC-042 e SPEC-043.
E o achado de backlog sobre `.gitattributes`, mencionado acima, foi
investigado a fundo por essa segunda camada, achou seis ocorrencias reais
em cinco arquivos, nao uma, e teve escopo suficiente pra virar SPEC
propria de verdade, corrigida na hora, SPEC-044, em vez de continuar como
nota de backlog esperando dado externo que nunca ia chegar.

Quarta rodada, usuario perguntou diretamente se o status de SPEC-032 a
SPEC-038 tinha propagado pro proprio frontmatter e pro README, achando
que dificultaria manutencao futura se nao. Conferido campo a campo, o
frontmatter de cada arquivo individual e a tabela do indice ja estavam
sincronizados, nenhum erro ali. O erro real estava no paragrafo
narrativo de abertura da secao Fase 6 do README, que tinha ficado parado
na versao anterior a qualquer fechamento, "SPEC-034 a SPEC-041... nenhuma
fechada ainda", contradizendo os proprios paragrafos logo acima que ja
narravam SPEC-034 e SPEC-039 fechadas. Corrigido, paragrafo reescrito
listando por SPEC qual esta `planejado` e qual continua `em discovery`.

Quinta rodada, o proprio README foi reestruturado, indice principal
manteve so tabela e resumo curto, narrativa completa de correcao de rumo,
esta que voce esta lendo agora, movida pra este arquivo separado. Motivo,
pedido explicito do usuario, o volume crescente de historico narrativo no
mesmo arquivo do indice ativo gastava atencao e contexto desnecessario
toda vez que o indice precisava ser lido ou atualizado. Nenhum conteudo
foi apagado, so realocado, mesmo espirito de nunca apagar o rastro de
correcao de rumo que este catalogo ja segue desde a Fase 0.

Sexta rodada, usuario pediu pra refinar SPEC-040 de verdade, fatiar em
fases e blindar contra inconsistencia entre `squad_validator.py` e a
skill `squad-validation`, pra virar blueprint pronto de entregar a uma
sessao de implementacao separada. Levantamento tecnico completo primeiro,
mapa linha a linha de `squad_validator.py`, da skill `squad-validation`,
da doutrina de fase que `docs/PHASE_GATES.md` ja usa no roadmap da
Fabrica, e de todo chamador real dos dois scripts validadores neste
repositorio. As duas perguntas que mantinham a SPEC em discovery fecharam
com decisao real, campo `metadata.topologia` explicito em `DOMINIOS.yaml`
em vez de inferencia por presenca de `.git`, porque um hub recem montado
sem spoke nenhum ainda quebraria a inferencia, e veredito unico de saida
em vez de relatorio por spoke, porque seis pontos de contato reais no
codigo, quatro chamadores e nove testes, so consomem codigo de saida e a
substring `[OK]`, nenhum deles faz parsing estruturado hoje. Implementacao
fatiada em tres fases, deteccao de topologia, as tres checagens estruturais
novas, documentacao das checagens de `squad_validator.py`, cada uma com
criterio de saida marcado como checagem automatica ou manual, mesmo rigor
que `docs/PHASE_GATES.md` ja usa no proprio roadmap da Fabrica. Secao de
blindagem nova lista nove pontos de contato reais que uma implementacao
futura precisa preservar, reforcando que `squad_validator.py` e
`validar-squad.py` continuam dois scripts completamente separados, e
registra um achado correlato fora do escopo desta SPEC, `validar-squad.py`
varre arquivo de regra viva so no nivel raiz, nunca recursivo, spoke
aninhado com `CLAUDE.md` proprio furaria os invariantes I1 e I6 sem
deteccao, fica como pergunta nova em aberto pra quando `squad-validation`
ganhar consciencia de spoke.

Verificacao ceptica desta mesma revisao achou um problema real antes da
SPEC virar arquivo final, o criterio de saida da Fase 2 mandava rodar a
copia de `template/` com o diretorio de trabalho mudado pra
`projects/loja-virtual`, comando que nem executa, e mesmo corrigido
testaria o arquivo errado, porque `RAIZ` dentro de `squad_validator.py`
resolve pela posicao do proprio arquivo executado, nunca pelo diretorio
de trabalho. Corrigido, o comando aponta direto pra copia real de
`projects/loja-virtual`, mesmo padrao que os quatro chamadores reais ja
usam. A revisao tambem corrigiu uma premissa errada do proprio pedido do
usuario, que citava SPEC-038 como uma quarta SPEC ja fechada `planejado`
junto de SPEC-033, SPEC-034 e SPEC-039, verificado contra o arquivo real,
SPEC-038 continua `em discovery`, so um item dela fechou. Status do
frontmatter de SPEC-040 mudou pra `planejado`, mesma semantica que as
outras tres, plano fechado, implementacao ainda nao autorizada.

Setima rodada, primeira implementacao real de codigo desta fase.
Usuario autorizou "vamos implementar a proxima spec", TDD real seguido,
teste vermelho escrito e confirmado falhando antes de qualquer linha de
`squad_validator.py` mudar, mesmo padrao que o resto do catalogo ja usa
desde SPEC-011. `Contexto` ganhou `topologia` e `spokes`,
`montar_contexto` popula os dois lendo `metadata.topologia` de
`DOMINIOS.yaml`, tres checagens novas, `spokes-orfaos`,
`spokes-gitignore`, `spokes-git`, entraram no dict `CHECAGENS`, cada uma
com retorno antecipado pra topologia diferente de `hub`. Catorze testes
novos em dois arquivos, `tests/test_squad_validator_topologia.py` e
`tests/test_squad_validator_hub_checks.py`, mais tabela de documentacao
nova em `template/.squad/management/README.md` com as onze checagens
reais do validador. As duas copias fonte, `template/` e
`projects/loja-virtual/`, mudaram juntas, comando manual contra a copia
real de `loja-virtual` devolveu `[OK] 3 verificacoes em 15 arquivos`
como o Criterio de Saida exigia. Suite completa rodada nesse momento,
`pytest tests/ -q`, 237 testes, toda verde, nenhuma regressao nos
quatro arquivos de teste que a propria SPEC nomeava como risco. Status
do frontmatter mudou de `planejado` pra `corrigido`, mesmo vocabulario
que SPEC-044 ja usa pra decisao com implementacao real, nao so desenho,
detalhe completo na secao "Correcao de rumo, implementacao das tres
fases" de `specifications/SPEC-040-validador-squad-hub-e-spokes.md`.

Oitava rodada, revisao de code review externo achou cinco pontos reais
na implementacao da setima rodada, todos confirmados por reproducao
direta antes de corrigir. Bug funcional real,
`checar_spokes_gitignore` usava `spoke in linha`, substring solta,
falso negativo real quando um spoke e substring do nome de outro, por
exemplo `pagamento` dentro de `novo-pagamento`, reproduzido e
corrigido, comparacao virou token inteiro apos strip. Comentario do
`Contexto` prometia que valor invalido de topologia sobrevive intacto,
so valia pra string, inteiro, lista e booleano caiam no default
silencioso, corrigido pra qualquer tipo. Texto desta SPEC alegava saida
"exata" `[OK] 3 verificacoes` quando a saida real sempre teve o sufixo
`em 15 arquivos`, corrigido. Tabela nova de `template/.squad/management/README.md`
tinha tres erros, `ledger` como linha sempre fixa em 1 quando na
maioria das falhas reais e linha real, confirmado com ledger sintetico,
`oito invariantes I1 a I6` fundindo dois numeros distintos, oito
checagens mecanicas mais seis invariantes, e a linha `personas`
faltando duas das quatro sub-checagens reais, tudo corrigido na tabela.
E a propria secao de fechamento da SPEC nao citava saida real de
`pytest` pra Fase 1 nem confirmava que o `diff` entre as duas copias
fonte foi de fato revisado, quebrando o precedente que SPEC-028,
SPEC-029 e SPEC-030 ja seguem de citar contagem exata de teste,
corrigido. Durante esta rodada, achado tambem que uma sessao paralela,
`DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md`, ja estava editando o
mesmo diretorio de trabalho ao mesmo tempo, sem isolamento de git
worktree, ja tinha produzido SPEC-046 e tocado varios arquivos de teste
e skills do template. Por causa disso, o numero total de `pytest
tests/ -q` deixou de ser citavel com confianca como pertencente so a
esta SPEC, texto ajustado pra citar so os dezesseis testes dos dois
arquivos proprios de SPEC-040.
