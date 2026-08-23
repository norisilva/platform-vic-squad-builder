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

Registrar o discovery de uma extensao de VS Code separada de Claude Code
e de GitHub Copilot, proposta pelo usuario como trilha propria, pra
cobrir pontos cegos que nenhum dos dois clientes de IA resolve sozinho no
modelo hub e spokes. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) pro formato de
campo que a fase de escrita precisa ler,
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) pro mecanismo real de
escrita no ledger que a fase de escrita so pode acionar, nunca duplicar, e
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md) pro campo
`servico` que o roteamento de card consome.

## Por que a extensao existe, motivo tecnico

Registrado em SPEC-032, item A, os dois clientes de IA tem falha de
descoberta sem aviso pro usuario quando a raiz do workspace esta errada.
GitHub Copilot em particular nao tem nenhum fallback, simplesmente nao
enxerga a configuracao do hub, sem mensagem de erro nenhuma. Uma extensao
de VS Code, por rodar como camada nativa do proprio editor, pode ficar de
guarda exatamente nesse ponto cego, e pode expor ledger, dominios e
catracas do hub de forma deterministica, leitura direta de arquivo, sem
depender de nenhum dos dois clientes de IA enxergar nada.

## Escopo proposto, duas fases

**Fase minima, sem dependencia de outra decisao em aberto.**

- Guarda de raiz aberta, detecta se o VS Code abriu numa pasta diferente
  da raiz do hub quando existe `.squad/` numa subpasta abaixo, avisa
  antes de qualquer sessao de IA comecar a trabalhar num contexto
  quebrado.
- Painel de leitura, aba propria mostrando ledger, dominios e catracas do
  hub, parse direto dos arquivos, sem IA envolvida, sem escrita.

Esta fase pode ser especificada e prototipada em paralelo ao restante do
discovery, porque nao depende de nenhum campo de schema ainda em aberto.

**Fase de escrita, dependente de SPEC-035 e SPEC-036 fecharem.**

- Comando de paleta relacionado a handoff no ledger do hub a partir de
  dentro de um spoke. Correcao de rumo, achada em auditoria ceptica, a
  primeira versao descrevia isso como "registrar handoff... a extensao
  vira uma segunda forma de disparar a mesma escrita, nao um mecanismo
  concorrente", mas nunca dizia quem de fato grava o arquivo. Se a
  extensao escrevesse `LEDGER.jsonl` ela mesma, seria um segundo
  escritor, violando o mesmo invariante que SPEC-036 ja fechou, "a skill
  lancadora continua sendo a unica que escreve linha no ledger... decisao
  fechada, nao reabrir sem nova revisao de doutrina". Este comando nao
  pode escrever o arquivo diretamente, ver Decisoes em Aberto abaixo pro
  mecanismo real ainda sem escolha.
- Roteamento de card pra repositorio certo, exibindo pra revisao antes de
  `board_sync.py` criar a issue, consumindo o campo `servico` de
  SPEC-039.
- Checagem de desvio de guardrail, comparando a config local de cada
  spoke contra a config canonica do hub, alimenta a opcao 3 de SPEC-037
  se ela for a escolhida.

## Decisao fechada, mesmo invariante de escritor unico do ledger

Achado em auditoria ceptica de segunda camada. O comando de paleta da
fase de escrita, acima, nao pode escrever `LEDGER.jsonl` diretamente, so
a skill lancadora tem essa autoridade, conforme fechado em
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

## Decisao fechada, extensao cobre repositorio unico tambem, nao exclusiva de hub e spokes

Fechado, a extensao nao e exclusiva do modelo hub e spokes. A Fase minima,
guarda de raiz aberta mais painel de leitura, funciona sem modificacao
nenhuma pra squad de repositorio unico. A guarda de raiz vira no-op
inofensivo quando nao existe `.squad/` numa subpasta abaixo da raiz
aberta, nada de errado pra avisar. O painel de leitura, ledger, dominios e
catracas, tem o mesmo valor nos dois casos.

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
unico que se beneficiaria do painel de leitura. Restringir a Fase minima
ao modelo hub e spokes exigiria reescrever a extensao mais tarde sem
motivo tecnico real pra essa restricao existir hoje. A Fase de escrita
continua com valor real nos dois casos tambem, prepara rascunho de linha
de handoff independente de topologia.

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

## Decisoes em Aberto, continuam pendentes, dependem so do usuario

- Nome da extensao, ainda nao escolhido, decisao cosmetica sem
  consequencia tecnica em cascata pra nenhuma outra SPEC desta fase, fica
  pro usuario decidir quando quiser, nao bloqueia nenhum design tecnico
  restante.
- Publicacao interna da empresa versus VSIX privado versus marketplace
  publico, nao decidido, depende de quem mais vai usar isso alem do
  proprio usuario, dado que so o dono do produto tem, nunca inventado
  aqui.

Correcao de rumo, achada nesta propria rodada, contra o proprio erro que
esta fase ja cometeu uma vez com SPEC-038, "premissa errada... citava
SPEC-038 como uma quarta SPEC ja fechada quando so um item dela tinha
fechado". Mesmo risco de contagem aqui, conferido com cuidado pra nao
repetir. Das quatro Decisoes em Aberto originais, duas fecharam nesta
rodada, escopo repositorio unico e estrutura tecnica, duas continuam
pendentes, nome e publicacao, ver bullets acima. A decisao de escritor
unico do ledger e uma quinta decisao, separada das quatro originais desde
sempre, secao propria neste arquivo, tambem fechada nesta rodada. Total
tres decisoes fechadas, duas das quatro originais mais a de escritor
unico, nunca "tres das quatro". Status desta SPEC continua `em discovery`
de proposito, nao vira `planejado` enquanto nome e publicacao nao
fecharem, mesmo criterio que SPEC-032 ja usa, ficar `em discovery`
explicitamente por causa de item especifico pendente, nunca por descuido
de nao verificar.

## Limites

- Esta SPEC nao autoriza criar nenhum arquivo de codigo de extensao.
- A fase de escrita nao comeca antes de SPEC-035 e SPEC-036 fecharem,
  as duas ja fecharam nesta mesma sessao, condicao satisfeita.
- Nenhum escopo de publicacao, marketplace ou distribuicao decidido
  ainda.

## Criterio de Saida

- Decisoes em Aberto acima resolvidas com o usuario, incluindo a decisao
  de escritor unico do ledger, nao so as quatro originais. Parcial,
  escritor unico, escopo repositorio unico e stack tecnica fechados,
  nome e publicacao continuam pendentes, ver secao propria acima.
- Fase minima com especificacao de tela e campo fechada, pronta pra virar
  SPEC de implementacao propria. Ainda em aberto, nao escrita nesta
  rodada, prioridade ficou em fechar a fase de escrita que dependia de
  SPEC-035 e SPEC-036, agora desbloqueada.
- Fase de escrita reavaliada depois que SPEC-035 e SPEC-036 fecharem, pra
  confirmar que o desenho ainda bate com o schema final, e confirmado que
  nenhuma versao final da extensao escreve `LEDGER.jsonl` por conta
  propria. Feito, ver paragrafo "Reavaliado contra o schema real" no fim
  da secao "Decisao fechada, mesmo invariante de escritor unico do
  ledger" acima, nenhuma incompatibilidade encontrada, comando de paleta
  so prepara rascunho, nunca escreve.

SPEC continua `status: em discovery`, tres decisoes tecnicas fecharam
nesta rodada, duas decisoes cosmeticas de produto e a especificacao
detalhada da Fase minima continuam pendentes.
