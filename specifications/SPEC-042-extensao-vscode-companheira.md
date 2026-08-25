---
id: SPEC-042
titulo: Extensao de VS Code companheira, camada deterministica pro modelo hub e spokes
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-042-extensao-vscode-companheira.md (este arquivo)
  - Nenhum arquivo de codigo de extensao criado ainda, esta SPEC nao autoriza implementacao
---

## Objetivo

Registrar o discovery de VicPilot, nome oficial desta extensao de VS
Code fechado durante o rebrand comercial da marca Vic, ver
[SPEC-048](SPEC-048-identidade-marca-vic-triade.md). VicPilot e separada
de Claude Code e de GitHub Copilot, proposta pelo usuario como trilha
propria, pra cobrir pontos cegos que nenhum dos dois clientes de IA
resolve sozinho no modelo hub e spokes. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) pro
diagnostico de causa raiz que motiva a extensao existir,
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) pro formato de
campo que a camada de leitura precisa parsear,
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) pro mecanismo real de
escrita no ledger que VicPilot nunca duplica, e
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) pro campo
`servico` que o roteamento de card, adiado pra v2 conforme fechado nesta
rodada, vai consumir quando chegar a vez.

## Por que a extensao existe, motivo tecnico

Registrado em SPEC-032, item A, os dois clientes de IA tem falha de
descoberta sem aviso pro usuario quando a raiz do workspace esta errada.
GitHub Copilot em particular nao tem nenhum fallback, simplesmente nao
enxerga a configuracao do hub, sem mensagem de erro nenhuma. VicPilot,
por rodar como camada nativa do proprio editor, pode ficar de guarda
exatamente nesse ponto cego, e pode expor ledger e dominios do hub de
forma deterministica, leitura direta de arquivo, sem depender de nenhum
dos dois clientes de IA enxergar nada.

## Escopo proposto, v1 e v2

Escopo dividido em duas fases, chamadas de v1 e v2 nesta secao,
equivalentes ao par Fase minima e Fase de escrita que
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md),
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) e
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) ja citam
por esses nomes antigos, nenhuma referencia cruzada precisa mudar.

**v1, Fase minima, unico escopo autorizado pra implementacao imediata.**

- Guarda de raiz aberta, deteccao se o VS Code abriu numa pasta
  diferente da raiz do hub quando existe `.squad/` numa subpasta
  abaixo, aviso antes de qualquer sessao de IA comecar a trabalhar num
  contexto quebrado. Reimplementacao em TypeScript puro do mesmo
  algoritmo de subida de tres niveis que `staging_guard.py` ja usa,
  nenhuma dependencia de processo externo.
- Tree View na Activity Bar, aba propria do VS Code, dois ramos.
  Dominios, lido direto de `DOMINIOS.yaml`, topologia atual, lista de
  dominios com caminho e dono, subarvore de `metadata.spokes` com
  `tipo_projeto` e `github_repo_slug` quando presentes. Ledger, lido
  direto de `LEDGER.jsonl`, uma entrada por linha, ordem reversa por
  id, tipo, de, para e titulo visiveis, clique abre o JSON completo da
  linha. Ver secao "Especificacao de tela da Tree View de v1" abaixo
  pro desenho completo.
- Leitura estatica direta de arquivo em toda a superficie de v1,
  nenhuma execucao de script, nenhum processo Python envolvido,
  interface de observabilidade estritamente passiva.

Esta fase pode ser especificada e prototipada em paralelo ao restante
do discovery, porque nao depende de nenhum campo de schema ainda em
aberto.

**v2, Fase de escrita, registrada como roadmap, fora do escopo de
implementacao autorizada por esta SPEC.**

- Health check via `squad_validator.py`, adiado ate existir desenho
  concreto de deteccao de interpretador Python no ambiente do usuario,
  ver "Limites" abaixo.
- Pre visualizacao de roteamento de card via `board_sync.py --dry-run`,
  mesma dependencia de interpretador Python, mesmo adiamento,
  consumindo o campo `servico` de
  [SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) quando
  chegar a vez.
- Comando de paleta relacionado a handoff no ledger do hub a partir de
  dentro de um spoke. Correcao de rumo, achada em auditoria ceptica, a
  primeira versao descrevia isso como "registrar handoff... a extensao
  vira uma segunda forma de disparar a mesma escrita, nao um mecanismo
  concorrente", mas nunca dizia quem de fato grava o arquivo. Ver
  "Decisao fechada, mesmo invariante de escritor unico do ledger"
  abaixo pro mecanismo real. Este comando nao executa nenhum script
  Python, mas mesmo assim fica dentro do bloco v2, pra manter v1
  estritamente leitura e v2 como o unico lugar de qualquer fluxo de
  escrita ou preparo de escrita, decisao do usuario nesta rodada.

Correcao de rumo, achada nesta propria rodada. O terceiro item
originalmente listado aqui, checagem de desvio de guardrail comparando
a config local de cada spoke contra a config canonica do hub, saiu da
lista. Verificado contra o texto real de
[SPEC-037](SPEC-037-guardrail-compartilhado-ci-spokes.md), a opcao 3,
sincronizacao automatizada com checagem de desvio, foi descartada, o
mecanismo escolhido resolve o workflow reutilizavel do GitHub Actions
por `@main` em tempo de execucao, tornando esse tipo de desvio
impossivel por construcao. O proprio Criterio de Saida de SPEC-037 ja
registra que a opcao 3 nao foi a escolhida. Nada sobrou pra essa
checagem consumir, item removido, nunca implementado.

## Decisao fechada, mesmo invariante de escritor unico do ledger

Achado em auditoria ceptica de segunda camada. O comando de paleta do
bloco v2 acima nao pode escrever `LEDGER.jsonl` diretamente, so a skill
lancadora tem essa autoridade, conforme fechado em
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md). Duas saidas foram
propostas.

- O comando de paleta prepara o conteudo, resolve o caminho do hub,
  monta o texto da linha, mas so entrega isso como rascunho pro humano
  colar ou pra sessao de IA confirmar, nunca grava sozinho.
- O comando de paleta invoca a skill lancadora de verdade, via algum
  mecanismo de integracao entre a extensao e a sessao de Claude Code ou
  Copilot aberta, delegando a escrita real pra ela, nunca escrevendo por
  conta propria.

Fechado, primeira saida, comando de paleta so prepara rascunho, nunca
escreve nem aciona escrita por conta propria.

A segunda saida verificada, nao suposta. Busca real feita antes de
decidir, nao alegacao de "nenhuma API existe" sem checar. Pra Claude
Code, issues publicas reais do repositorio `anthropics/claude-code`
confirmam a lacuna, "External message injection API for active Claude
Code sessions" e "Inter-agent message injection... allow external
processes to send prompts to a running Claude Code session", ambas ainda
abertas como pedido de feature, nao capacidade existente, mecanismos hoje
disponiveis sao comando sem parametro de prompt, URI scheme que abre aba
nova sem submeter, ou colar via area de transferencia, nenhum deles
injeta comando numa sessao interativa ja aberta. Pra GitHub Copilot Chat,
a VS Code Chat Extension API deixa uma extensao terceira registrar o
proprio participante de chat, mas nao expoe mecanismo pra uma extensao
externa acionar ou injetar comando dentro da sessao de chat do Copilot em
si, confirmado contra a documentacao real do `microsoft/vscode-copilot-chat`
e issues abertas pedindo mais API exposta pra integracao de terceiros.
Confirmado empiricamente que a lacuna e real hoje, nao suposta.

Mesmo se existisse, contradiria a propria razao de ser desta extensao,
ver `vscode-extension-companion.md` na memoria persistente, "Uma extensao
de VS Code, separada de Claude Code e Copilot, pra cobrir os pontos
cegos" que os dois clientes tem, mais o frontmatter da mesma memoria,
"camada deterministica de apoio ao modelo hub e spokes", citacao dividida
em duas por vir de dois trechos diferentes do mesmo arquivo, nao uma
frase unica contigua. Uma extensao que passa a depender de acionar sessao
de IA especifica deixaria de ser deterministica e separada, viraria
acoplada ao cliente de IA que por acaso estiver aberto no momento,
exatamente o oposto do motivo pelo qual o usuario propos essa trilha
separada, ver "Por que a extensao existe" acima. Comando de paleta gera o
texto candidato da linha, JSON valido pronto, e oferece copiar pra area
de transferencia ou abrir num arquivo temporario, humano ou sessao de IA
decide o que fazer com ele, a skill lancadora grava do jeito que ja grava
hoje. Extensao nunca vira segundo escritor, nem direto nem por controle
remoto de outro processo.

Reavaliado contra o schema real que SPEC-035 fechou e o mecanismo real
que SPEC-036 fechou, nenhuma incompatibilidade. O rascunho que o comando
de paleta monta usa prefixo de servico embutido na string de `caminho`,
nunca campo estruturado separado, ver "Decisao fechada 1" de SPEC-035, e
o campo `metadata.spokes.<nome>` quando o rascunho precisar do
`github_repo_slug` de um spoke especifico, ver "Decisao fechada 2" do
mesmo arquivo. Caminho do hub que o rascunho usa pra montar o texto e o
mesmo que SPEC-036 ja fecha, subir a arvore de pasta ate achar
`.squad/management/`, limite de tres niveis, nenhum mecanismo novo
inventado aqui. Papel da extensao continua so preparar o rascunho, nunca
ler nem escrever fora desse proposito.

## Decisao fechada, VicPilot nunca aciona spoke_registrador.py pra escrever

Secao nova desta rodada, por analogia direta com a decisao acima sobre
o ledger. Achado real contra o codigo, `spoke_registrador.py` nao tem
nenhuma flag de simulacao ou pre visualizacao, todas as checagens de
precondicao rodam e na sequencia ele grava `DOMINIOS.yaml`, `.gitignore`
do hub, o hook de guarda no spoke e `ci.yml` quando aplicavel, sem
intervalo pra revisao humana antes da escrita real. Achado tambem contra
a doutrina, a skill `registrar-spoke` amarra essa escrita a autoridade
da persona vic-arch ativa na sessao, "Esta skill executa somente sob
autoridade da Vic. Se vic-arch nao esta ativa na sessao e o usuario nao
autorizou em nome dela, nao registre nenhum spoke", citacao literal do
proprio arquivo da skill.

VicPilot nunca aciona `spoke_registrador.py` pra escrever, em nenhuma
fase, v1 nem v2 futuro. Uma camada deterministica sem IA nao tem como
simular nem substituir autoridade de persona, e sem modo de simulacao
no proprio script, mostrar uma pre visualizacao confiavel antes da
escrita real tambem nao e possivel hoje. O unico uso legitimo deste
script pra VicPilot, se algum dia vier a existir, e leitura do
resultado dele via `DOMINIOS.yaml`, nunca acionamento.

## Decisao fechada, extensao cobre repositorio unico tambem, nao exclusiva de hub e spokes

Fechado, a extensao nao e exclusiva do modelo hub e spokes. A v1, guarda
de raiz aberta mais Tree View de leitura, funciona sem modificacao
nenhuma pra squad de repositorio unico. A guarda de raiz vira no-op
inofensivo quando nao existe `.squad/` numa subpasta abaixo da raiz
aberta, nada de errado pra avisar. A Tree View de leitura, dominios e
ledger, tem o mesmo valor nos dois casos.

Correcao de precisao, achada nesta propria auditoria. A primeira versao
deste paragrafo alegava que SPEC-034 "ja confirmou" que "repositorio
unico e o modelo real de toda squad ja instanciada", mais forte do que
aquele arquivo realmente diz. Verificado contra o texto real de
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md), secao
"Impacto em retrocompatibilidade", a garantia registrada la e so sobre
`projects/loja-virtual` especificamente, "continua valido exatamente como
esta", e sobre squad ja em producao nao precisar migrar, nunca uma
generalizacao sobre "toda squad ja instanciada". Corrigido, o argumento
correto e mais simples, nao precisa dessa generalizacao, `projects/loja-virtual`
sozinho ja e evidencia concreta suficiente de squad real de repositorio
unico que se beneficiaria da Tree View de leitura. Restringir v1 ao
modelo hub e spokes exigiria reescrever a extensao mais tarde sem motivo
tecnico real pra essa restricao existir hoje. O bloco v2 continua com
valor real nos dois casos tambem, prepara rascunho de linha de handoff
independente de topologia.

## Decisao fechada, TypeScript e API padrao de extensao do VS Code

Fechado, TypeScript contra a API padrao de extensao do VS Code,
confirmado por busca contra a documentacao oficial do proprio VS Code
sobre desenvolvimento de extensao,
`code.visualstudio.com/api/get-started/your-first-extension`, "TypeScript
e a linguagem recomendada e primaria pra desenvolvimento de extensao...
JavaScript tambem e suportado como alternativa" pra quem preferir.
Correcao de precisao, achada nesta propria auditoria, uma segunda URL
citada antes, `code.visualstudio.com/docs/languages/typescript`, tratava
de uso geral de TypeScript dentro do editor, nunca de recomendacao de
linguagem pra desenvolver extensao, removida por nao sustentar a
alegacao especifica feita aqui. Nao
existe alternativa tecnica real pra uma extensao nativa de VS Code fora
dessas duas, escolha obvia confirmada, nao inventada, mesmo espirito de
nunca assumir sem checar que o resto desta fase ja segue, so que aqui a
checagem confirmou que realmente nao ha decisao de produto genuina em
aberto, e regra de plataforma externa, nao escolha deste time.

Reforcado nesta rodada pelo escopo de v1 fechado na mesma sessao.
Nenhuma superficie de v1 depende de interpretador Python nem de
qualquer outro processo externo, unico requisito de ambiente e o
proprio VS Code rodando a extensao. Dependencia de Python so volta a
aparecer no bloco v2, quando esse bloco ganhar desenho de verdade numa
rodada de discovery futura.

## Estrutura tecnica de pastas

Pasta nova `vic-pilot/` na raiz do repositorio, decisao do usuario
nesta rodada. Irma de `installer-ui/`, `scripts/`, `template/`, projeto
TypeScript independente, `package.json` proprio, nenhuma dependencia
compartilhada com o projeto Angular de `installer-ui/`. Proposito
completamente diferente entre os dois, `installer-ui/` instala e
desinstala o proprio VicEngine via `instalar_gui.py` numa porta HTTP
local, VicPilot roda dentro do processo de extensao do VS Code, runtime
incompativel entre os dois, nunca a mesma base de codigo.

Nenhum script de `.squad/management/tools/` e vendorizado dentro de
`vic-pilot/`. Achado desta rodada, `squad_validator.py`,
`spoke_registrador.py`, `board_sync.py` e `staging_guard.py` nao moram
em `scripts/` na raiz da Fabrica, cada squad ja instanciada carrega sua
propria copia dentro de `.squad/management/tools/`, confirmado
identico hoje em `template/`, `fixtures/hub-simulado/`,
`fixtures/unico-migrado/` e `projects/loja-virtual/`. VicPilot, quando o
bloco v2 chegar, sempre vai operar contra a copia que ja existe no
workspace aberto, nunca uma copia propria embutida na extensao, mesmo
tipo de drift entre template e squad instanciada que a Fase 7 deste
repositorio ja precisou achar e corrigir, ver
[DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md).

## Especificacao de tela da Tree View de v1

View container proprio na Activity Bar do VS Code, icone e titulo
VicPilot, nao reaproveita a arvore padrao do Explorer. Duas arvores
dentro do container.

**Arvore Dominios.** Raiz mostra o valor de `metadata.topologia` lido de
`DOMINIOS.yaml`, hub ou repositorio unico. Filhos diretos da raiz sao as
entradas da lista `dominios`, label com `caminho` e `dono`, tooltip
mostrando `codonos` quando presente. Quando a topologia e hub, uma
segunda subarvore lista `metadata.spokes`, uma entrada por spoke, label
com o nome do spoke, tooltip mostrando `tipo_projeto` e
`github_repo_slug` quando presentes no bloco daquele spoke, em branco
quando o bloco vier vazio.

**Arvore Ledger.** Uma entrada por linha de `LEDGER.jsonl`, ordem
reversa por `id`, entrada mais recente no topo. Label mostra `id`,
`tipo` e `titulo`. Tooltip mostra `de`, `para`, `data`, `status` e
`caminhos`. Clique na entrada abre um documento somente leitura do VS
Code com o JSON completo daquela linha, formatado, nunca edita o
arquivo original.

**Atualizacao automatica.** As duas arvores se atualizam sozinhas por
`FileSystemWatcher` do VS Code apontado pra `DOMINIOS.yaml` e
`LEDGER.jsonl` dentro da raiz ja resolvida pela guarda de raiz aberta,
nenhum polling, refresh dispara so quando o arquivo muda de verdade no
disco.

**Guarda de raiz aberta.** Roda na ativacao da extensao, fora das duas
arvores, mesmo algoritmo de subida de tres niveis que `staging_guard.py`
ja usa hoje, `NIVEIS_BUSCA_HUB = 3`, reimplementado em TypeScript puro.
Se `.squad/management/LEDGER.jsonl` existir numa subpasta ate tres
niveis abaixo da raiz aberta no VS Code, mostra aviso com botao pra
reabrir a janela na raiz certa. Vira no-op silencioso quando nao acha
nada em nenhum nivel, cobrindo sem tratamento especial o caso de squad
de repositorio unico que nunca teve `.squad/` numa subpasta abaixo pra
comecar.

**Fora de escopo desta tela.** Catracas de fase, mencionadas na secao
"Por que a extensao existe" desta SPEC como parte da motivacao original,
ficaram fora da Tree View de v1 por decisao do usuario nesta rodada, sem
fonte de dado ainda confirmada neste repositorio pra elas. Registrado
aqui pra nao virar suposicao silenciosa numa rodada futura.

## Decisoes em Aberto, registro original preservado

Correcao de rastro, achada nesta propria auditoria, contra a disciplina
de nunca apagar o texto de uma pergunta original so porque ela fechou,
mesmo padrao que SPEC-036 ja corrigiu uma vez nesta fase. As quatro
perguntas originais, texto identico ao que este arquivo sempre teve,

- Nome da extensao, ainda nao escolhido. Continua em aberto, ver secao
  "Decisoes em Aberto, continuam pendentes" abaixo.
- Publicacao interna da empresa versus VSIX privado versus marketplace
  publico, nao decidido, depende de quem mais vai usar isso alem do
  proprio usuario. Continua em aberto, ver secao "Decisoes em Aberto,
  continuam pendentes" abaixo.
- Se a extensao tambem precisa cobrir o caso de squad num repositorio so,
  o caso especial declarado conforme a politica fechada em
  [SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md), ou se e
  exclusiva do modelo hub e spokes, que e o padrao. Fechado, ver "Decisao
  fechada, extensao cobre repositorio unico tambem" logo abaixo.
- Estrutura tecnica da extensao, linguagem TypeScript e API padrao de
  extensao do VS Code assumidas como caminho obvio, nao confirmadas com o
  usuario ainda. Fechado, ver "Decisao fechada, TypeScript e API padrao"
  logo abaixo.

Correcao de rumo, achada nesta rodada. Os dois primeiros itens da lista
acima, nome e publicacao, fecharam nesta mesma sessao, ver secao
"Decisoes em Aberto, ambas fechadas nesta rodada" logo abaixo, nome novo
da secao que a lista acima ainda cita pelo nome antigo "continuam
pendentes", preservado ali de proposito junto do resto do texto
original.

## Decisao fechada, extensao cobre repositorio unico tambem

Ver secao "Decisao fechada, extensao cobre repositorio unico tambem, nao
exclusiva de hub e spokes" acima, mesma decisao, nome curto usado aqui so
pra bater com a citacao da lista anterior.

## Decisoes em Aberto, ambas fechadas nesta rodada

Nome ja fechado, e publicacao tambem.

- Nome da extensao, fechado, VicPilot, decisao do usuario tomada
  durante o rebrand comercial da marca Vic, registrada em
  [SPEC-048](SPEC-048-identidade-marca-vic-triade.md). Substitui o
  valor anterior, "Squad Agentic Builder Companion", que tinha sido
  registrado antes do rebrand fechar e nunca tinha sido atualizado
  neste arquivo ate esta rodada.
- Publicacao interna da empresa versus VSIX privado versus marketplace
  publico, fechado, privada, decisao do usuario, dado que so o dono do
  produto tem hoje.

Correcao de rumo, achada nesta propria rodada, contra o proprio erro que
esta fase ja cometeu uma vez com SPEC-038, "premissa errada... citava
SPEC-038 como uma quarta SPEC ja fechada quando so um item dela tinha
fechado". Mesmo risco de contagem aqui, conferido com cuidado pra nao
repetir. Das quatro Decisoes em Aberto originais, duas fecharam numa
rodada anterior, escopo repositorio unico e estrutura tecnica, duas
continuavam pendentes naquele momento, nome e publicacao. A decisao de
escritor unico do ledger e uma quinta decisao, separada das quatro
originais desde sempre, secao propria neste arquivo, fechada na mesma
rodada anterior. Total tres decisoes fechadas naquele momento, duas das
quatro originais mais a de escritor unico, nunca "tres das quatro".

Correcao de rumo desta rodada, nome e publicacao, as duas decisoes que o
paragrafo acima registrava como pendentes naquele momento, fecham agora.
Nome vira VicPilot conforme
[SPEC-048](SPEC-048-identidade-marca-vic-triade.md), publicacao continua
privada. Com as duas fechando, soma cinco decisoes fechadas no total, as
quatro originais mais a de escritor unico do ledger, mais a decisao nova
desta rodada de nunca acionar `spoke_registrador.py` pra escrever, seis
ao todo. Nenhuma decisao cosmetica de produto continua pendente. Status
desta SPEC, porem, continua `status: em discovery`, motivo mudou, nao e
mais nome nem publicacao, e o bloco v2 ter ficado adiado de proposito
pra uma rodada de discovery futura, ver secao "Escopo proposto, v1 e v2"
acima.

## Limites

- Esta SPEC nao autoriza criar nenhum arquivo de codigo de extensao alem
  do que v1 cobre exatamente como especificado na secao "Especificacao
  de tela da Tree View de v1" acima.
- O bloco v2 nao comeca antes de SPEC-035 e SPEC-036 fecharem, as duas
  ja fecharam, condicao satisfeita, mas v2 continua bloqueada por
  decisao do usuario nesta rodada, nao por dependencia tecnica
  restante.
- Nenhum escopo de publicacao, marketplace ou distribuicao decidido
  alem de privada.
- v1 nao executa nenhum script Python nem comando externo em nenhuma
  hipotese, superficie inteira e leitura estatica de arquivo.
- v2 fica bloqueada ate existir desenho concreto de deteccao de
  interpretador Python no ambiente do usuario, essa parte nunca
  autorizada por esta SPEC sozinha, precisa de rodada de discovery
  propria.
- VicPilot nunca aciona `spoke_registrador.py` pra escrever, em nenhuma
  fase, ver "Decisao fechada, VicPilot nunca aciona spoke_registrador.py
  pra escrever" acima.

## Criterio de Saida

- Decisoes em Aberto acima resolvidas com o usuario, incluindo a decisao
  de escritor unico do ledger e a decisao nova de nunca acionar
  `spoke_registrador.py` pra escrever. Fechado nesta rodada, nome e
  publicacao tambem fecharam, nenhuma decisao cosmetica de produto
  continua pendente.
- v1 com especificacao de tela e campo fechada, pronta pra virar SPEC de
  implementacao propria. Fechado nesta rodada, ver secao "Especificacao
  de tela da Tree View de v1" acima.
- O bloco v2 reavaliado depois que SPEC-035 e SPEC-036 fecharem, pra
  confirmar que o desenho ainda bate com o schema final, e confirmado
  que nenhuma versao final de VicPilot escreve `LEDGER.jsonl` por conta
  propria. Feito antes desta rodada, ver paragrafo "Reavaliado contra o
  schema real" acima, nenhuma incompatibilidade encontrada. v2 continua
  sem especificacao de tela propria, adiado de proposito pra uma rodada
  de discovery futura, quando a deteccao de interpretador Python tiver
  solucao concreta.

SPEC continua `status: em discovery`, v1 fecha especificacao completa
nesta rodada e fica pronta pra virar SPEC de implementacao propria, v2
fica registrado como roadmap, nenhuma decisao cosmetica de produto
continua pendente.
