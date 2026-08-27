---
id: SPEC-051
titulo: Redesenho visual da documentacao e do instalador, tema nautico nordico Vic
severidade: planejamento
status: concluido
descoberto_em: 2026-08-24
concluido_em: 2026-08-24
fase: 8
arquivos_afetados:
  - specifications/SPEC-051-redesenho-visual-docs-instalador-vic.md (este arquivo)
  - docs/index.html, docs/comece-aqui.html, docs/instalacao.html, docs/arquitetura.html, docs/fronteiras.html, docs/catracas.html, docs/assets/site.css, editados, icones SVG inline e reforco de profundidade aplicados
  - docs/guia-do-usuario.html, docs/comece-aqui.md, docs/INSTALACAO.md, docs/presentation/ (herdam o CSS compartilhado ou tiveram so copy corrigida, sem edicao estrutural de layout nesta SPEC)
  - docs/assets/site.js (novo, terceira rodada), utilitario de copiar-pra-clipboard progressive enhancement pra todo bloco pre, exceto diagrama Mermaid
  - docs/index.html, docs/comece-aqui.html, docs/comece-aqui.md (terceira rodada), glass ampliado, pitch tambem no hero de index.html, secao Quick Starter nova em comece-aqui.html com checklist visual, reforco de honestidade sobre VicPilot
  - docs/assets/site.css (terceira rodada), textura ambiente no body, glass em nav-card/value-card/callout/gate/diagram-wrap/table-wrap, estilo de copy-btn, correcao de contraste de <code> no hero escuro, correcao de celula vazia em value-grid
  - installer-ui/src/app/app.html, installer-ui/src/app/app.css, installer-ui/src/app/app.ts, installer-ui/src/styles.css, installer-ui/src/index.html, editados, projeto Angular confirmado
  - installer-ui/angular.json, editado, budget de CSS por componente ajustado de 4kB para 8kB
  - instalar_gui.py (analisado, sem alteracao, nao tem configuracao de janela nativa nem webview pra tocar, so http.server) e iniciar_gui.bat (fora do escopo desta execucao)
  - installer-ui/src/app/app.html, installer-ui/src/app/app.css, installer-ui/src/app/app.ts (quinta rodada), etapa Calado do Navio ganhou seletor de exemplo de arquitetura, microsservicos deixou de ser o unico exemplo mostrado
---

## Objetivo

Registrar escopo e direcoes de design para atualizar a identidade
visual da documentacao publicada em `docs/` e da interface grafica do
instalador, `instalar_gui.py` mais o projeto Angular em `installer-ui/`
mais `iniciar_gui.bat`, para refletir o conceito de marca Vic fechado em
[SPEC-048](SPEC-048-identidade-marca-vic-triade.md) e explorado na
exploracao de branding desta mesma sessao, bussola, carta nautica,
farol, runas, timao, nos maritimos, proa de drakkar, cordame. Pedido
explicito do usuario, com sugestao de explorar linguagem visual de jogo
eletronico onde for viavel.

## Contexto, mudanca e apenas visual e de comunicacao

Mesma regra critica de SPEC-048 se aplica aqui. Redesenho e so de
aparencia, CSS, copy de tela, iconografia e microcopy. Nenhuma logica de
instalacao muda, `instalar_gui.py` continua chamando exatamente os
mesmos comandos de `instalar.py` por baixo, nenhum fluxo de script,
nenhuma estrutura de arquivo gerada pelo instalador e alterada por esta
SPEC.

## Escopo de telas

Documentacao estatica em `docs/`, oito paginas HTML mais o guia em
Markdown, `index.html`, `comece-aqui.html`, `instalacao.html`,
`arquitetura.html`, `fronteiras.html`, `catracas.html`,
`guia-do-usuario.html`, todas compartilhando `docs/assets/site.css`
hoje.

Interface grafica do instalador, projeto Angular em `installer-ui/`,
componente principal `app.html` e `app.css`, mais a camada Python que o
lanca, `instalar_gui.py` e `iniciar_gui.bat`.

## Direcoes de design propostas, avaliadas pelo usuario

**Opcao A, carta nautica funcional.** HUD estilo mapa nautico, paleta
azul marinho e dourado, progresso de instalacao desenhado como trajeto
num mapa, marcos de instalacao como portos. Risco baixo de esforco de
engenharia, casa com o minimalismo que `docs/assets/site.css` ja tem
hoje, sensacao de jogo fica sutil, quase decorativa.

**Opcao B, jogo de exploracao leve.** Barra de progresso do instalador
vira navio navegando por rota animada, cada etapa concluida libera um
"emblema" de conquista, por exemplo VicFramework ancorado, VicEngine a
bordo, checklist de instalacao em estilo diario de bordo, microcopy
trocando mensagem generica tipo "instalacao concluida" por texto tematico.
Esforco maior, principalmente no lado Angular de `installer-ui/`, que
precisaria de componente novo para animacao e estado de conquista.

**Opcao C, hibrido, documentacao estatica sobria e instalador mais
jogo.** `docs/` recebe a identidade visual nautica completa, carta
nautica, bussola, farol, sem elemento de jogo pesado, porque e conteudo
de leitura, nao interativo. `installer-ui/` recebe a camada mais
proxima de jogo, progresso de navio e emblema de conquista, porque e
onde o usuario realmente clica e avanca passo a passo ao vivo, contexto
onde a sensacao de progresso gamificado rende mais.

Recomendacao registrada aqui era Opcao C, por separar bem os dois
contextos. Decisao executiva do usuario abaixo escolheu caminho
diferente, ver secao seguinte.

## Decisao fechada, Opcao A escolhida, decisao executiva de Produto e Arquitetura

Fechado pelo usuario, decisao executiva, Opcao A, carta nautica
funcional, para docs/ e para o instalador (instalar_gui.py mais
installer-ui/ em Angular), nao a recomendacao C que esta SPEC tinha
registrado. Diretriz obrigatoria a partir de agora, design sobrio e
funcional, estetica de carta nautica, minimalista, tecnica, tipografia
limpa. Sem gamificacao pesada, sem barra de progresso animada em forma
de navio, sem sistema de emblema ou conquista. Foco em usabilidade
profissional e elegancia, nao em jogo eletronico.

Isso descarta por completo a Opcao B e a metade "jogo" da Opcao C que
esta SPEC tinha proposto antes. As duas continuam registradas acima
como historico da exploracao de design, nunca apagadas, mas nenhuma das
duas se aplica mais a implementacao. Toda referencia a navio navegando,
emblema de conquista ou diario de bordo animado nas secoes anteriores
deste arquivo e descartada, preservada so como registro do que foi
avaliado e rejeitado.

## Riscos e restricoes tecnicas conhecidas

- `docs/` ja usa esqueleto compartilhado via `docs/assets/site.css` e
  teve bug real corrigido em sessao anterior, pagina com `<style>`
  inline duplicado sem usar o CSS compartilhado, ver memoria persistente
  sobre o discovery hub e spokes. Qualquer redesenho precisa manter
  todas as paginas no mesmo esqueleto, nunca reintroduzir estilo inline
  solto por pagina.
- `docs/arquitetura.html` carrega Mermaid via CDN externo, jsdelivr,
  decisao de aceitar essa dependencia ou vendorizar continua em aberto
  de sessao anterior, registrar como dependencia cruzada se o redesenho
  tocar essa pagina.
- `installer-ui/` e projeto Angular real, `angular.json`,
  `package.json`, `src/app/app.ts`, confirmado nesta SPEC por leitura
  direta do diretorio, nao suposto. Qualquer elemento de jogo ali,
  Opcao B ou C, e trabalho de componente Angular novo, nao so CSS.
- Acessibilidade, tema visual mais pesado, animacao e cor forte, nao
  pode comprometer legibilidade nem contraste da documentacao tecnica,
  que continua sendo material de trabalho do dia a dia, nao so vitrine.

## Decisoes em Aberto, registro original preservado

Texto identico ao que este arquivo sempre teve, nenhum item apagado so
porque fechou, mesma disciplina ja seguida em SPEC-042.

- Qual das tres direcoes de design, Opcao A, B ou C, ou variacao
  proposta pelo usuario. Fechado, ver secao "Decisao fechada, Opcao A
  escolhida" acima.
- Nivel de intensidade da linguagem de jogo se Opcao B ou C for
  escolhida, leve so icone e microcopy, media com animacao de
  progresso, ou pesada com sistema de conquista completo. Fechado por
  consequencia da escolha de Opcao A, resposta e nenhuma, sem
  gamificacao em nenhum nivel.
- Se o redesenho entra no mesmo ciclo de execucao do refino de
  nomenclatura de SPEC-048 ou fica como fase separada, depois. Continua
  em aberto, nao resolvido pela decisao executiva, ver plano de ataque
  apresentado fora desta SPEC para a sequencia real de execucao.

## Limites

- Redesenho ficou estritamente em camada visual e de copy, nenhuma
  mudanca de logica de instalacao, fluxo de script ou estrutura de
  arquivo gerada pelo instalador foi tocada. `instalar_gui.py` continua
  chamando exatamente os mesmos comandos de `instalar.py` por baixo.
- `instalar_gui.py` foi lido por completo e nao tem nenhuma
  configuracao de janela nativa, cor de fundo de container ou webview
  pra ajustar, ele so sobe um `http.server` e abre o navegador padrao
  apontando pro build do Angular, por isso ficou fora da execucao real.
- Especificacao detalhada de tela por tela, com wireframe ou mockup,
  nao foi necessaria, a direcao de design fechada, carta nautica sobria
  sem gamificacao, bastou pra guiar a implementacao direto no CSS e HTML.

## Execucao real, registro do que foi aplicado

**`installer-ui/` (Angular):**
- Paleta nova em `src/styles.css` e `src/app/app.css`, tokens de cor
  compartilhados, fundo midnight navy (`#0E1A24`/`#16283A`), texto gelo
  (`#E7EEF3`), acento ambar contido (`#E0A659`), perigo em terracota
  apagado (`#B3543A`) pro botao de purgar, sem vermelho vivo.
- Profundidade, gradiente radial e linear sutil no `body`, sem nenhuma
  imagem raster.
- Glassmorphism nos cards e no terminal, `backdrop-filter: blur` com
  fundo translucido.
- Elevacao, `box-shadow` em camadas nos cards e botoes, com leve
  `translateY` no hover.
- Micro-interacoes, `transition` em botoes, cards e icones, glow no
  hover do botao primario.
- Grade tecnica tipo blueprint no header, feita com
  `repeating-linear-gradient` puro, sem imagem.
- Icones SVG inline, estilo line-art, `stroke="currentColor"`,
  substituindo o glifo antigo do logo, nos tres cards de secao, nos
  tres botoes de acao e no cabecalho do terminal, que ganhou tambem um
  indicador de status animado via `stroke-dasharray`.
- Fonte trocada de Segoe UI pra IBM Plex (Sans, Sans Condensed, Mono),
  carregada via Google Fonts em `src/index.html`, mesma familia tipografica
  de `docs/`.
- `angular.json`, budget de CSS por componente subido de 4kB pra 8kB
  pra acomodar o CSS mais rico sem gerar warning de build falso.
- Build de producao validado, `ng build --configuration production`,
  sem erro.

**`docs/` (documentacao estatica):**
- `docs/assets/site.css`, gradiente radial sutil no `body`, elevacao e
  transicao de hover em `.nav-card`, `.value-card`, `.callout`,
  `.gate`, `.diagram-wrap`, blocos `pre`/`code.block` com cantos
  arredondados. `.title-block` do hero ganhou tratamento de vidro,
  `backdrop-filter: blur` sobre o fundo blueprint escuro, unico lugar
  onde o glass entra em `docs/`, porque e o unico painel que fica sobre
  um fundo escuro o suficiente pra o efeito ler bem sem prejudicar
  contraste do texto tecnico.
- Icones SVG inline, mesmo estilo line-art do instalador, adicionados
  nos quatro nav-cards do hub em `index.html`, em todo `.callout` das
  paginas afetadas (triangulo de alerta pra "Atencao", circulo com "i"
  pra "Fonte canonica" e notas), nos quatro `.gate-head` de
  `catracas.html` (icone de catraca) e na legenda de pills auto/manual
  no topo da mesma pagina.
- Decisao deliberada, os `.value-card` numerados (01 a 06) em
  `index.html` e `guia-do-usuario.html` mantiveram o contador tipografico
  em vez de ganhar icone, e os pills inline dentro das listas de gate
  nao ganharam icone repetido em cada ocorrencia, pra nao virar ruido
  visual dentro de um checklist tecnico denso, foco em legibilidade
  continua valendo mais que cobertura decorativa total.
- Confirmado por screenshot real, via Chromium headless, das paginas
  `index.html`, `catracas.html` e `instalacao.html`, sem erro de
  console, grade tecnica, cards e icones renderizando como esperado.

## Extensao de escopo, roteiro e UX narrativa, sem gamificacao visual

Rodada seguinte de execucao, mesma sessao, mesma direcao de design
Opcao A mantida sem excecao. Pedido do usuario, absorver do video game
so o roteiro, o ritmo de progressive disclosure e a arquitetura de
informacao, nunca elemento visual de jogo, sem barra de progresso
animada, sem emblema, sem sistema de conquista, essas continuam
descartadas por decisao anterior desta mesma SPEC.

Pitch aprovado pelo usuario, texto curto conectando precisao e
resiliencia do navegador nordico antigo com o engenheiro que hoje
navega dado distribuido e arquitetura que muda sob os pes. Inserido em
duas telas, tela 1 do instalador (`installer-ui/`) e hero de
`docs/comece-aqui.md`/`comece-aqui.html`.

Acronimo tecnico decidido pelo usuario pra VIC em ingles, `Versed
Intelligence Copilot`, registrado aqui como historia de
origem/tagline, nao como nome formal de produto. Regra de SPEC-048
continua valendo sem excecao, `Vic Squad Builder` e o unico nome formal
do produto, `VicFramework`, `VicEngine`, `VicPilot` continuam as tres
partes, `Vic` isolado nunca e nome de sistema em nenhum arquivo. O
acronimo nao foi impresso literalmente em nenhuma tela do produto nesta
rodada, fica registrado aqui como lore aprovado, disponivel pra usar em
material de marca se o usuario pedir explicitamente depois.

**`installer-ui/` (Angular), fluxo quebrado em quatro etapas:**
- Estado novo, `currentStep` (`signal`, 1 a 4) em `app.ts`, com
  `nextStep()`, `prevStep()`, `goToStep()`. Nenhum metodo de instalacao
  existente, `install()`, `uninstall()`, `update()`, teve assinatura ou
  corpo alterado, mesmo payload HTTP pro backend Python de
  `instalar_gui.py`.
- `app.html` reestruturado em quatro `<section class="step-panel">`
  com `*ngIf="currentStep() === N"`, uma decisao por tela.
  1. O Desafio, so o paragrafo do Pitch, sem decisao, botao Avancar.
  2. Calado do Navio, escolha de escopo Projeto/Global, aviso condicional,
     campo de caminho, era a primeira metade do card antigo "Selecionar
     Escopo".
  3. Bussola e Rota, escolha de formato de IDE, era o card antigo
     "Persona", aviso de conflito de IDE mantido identico.
  4. Lancamento, botoes de Instalar e Purgar, painel de Atualizacao
     Remota e o terminal de log, era o resto da tela antiga inteira.
- Navegacao por indicador de etapas no topo, `.step-nav`/`.step-dot`,
  numero e rotulo em mono, estado ativo e concluido so por cor/borda,
  sem barra animada, clicavel em qualquer direcao a qualquer momento.
- CSS novo em `app.css`, `.step-nav`, `.step-dot`, `.step-panel` com
  fade-in leve respeitando `prefers-reduced-motion`, `.intro-card`,
  `.pitch`. Paleta, glassmorphism, icones SVG e demais tecnicas da
  rodada anterior desta SPEC mantidos sem alteracao.
- Build de producao validado de novo depois da mudanca,
  `ng build --configuration production`, sem erro. Confirmado por
  screenshot real das quatro etapas via Chromium headless.

**`docs/` (documentacao estatica):**
- `docs/comece-aqui.md` e `docs/comece-aqui.html`, paragrafo do Pitch
  inserido no hero, logo apos o lede existente, sem substituir nenhuma
  frase antiga.
- Uma linha de moldura narrativa por passo tecnico, reaproveitando o
  componente `.steps`/`.step-item` que ja existia, nenhum componente
  visual novo. Passo 1, "Antes de zarpar, o motor precisa de um porto
  onde atracar." Passo 2, "Toda travessia comeca com a tripulacao
  alinhando o destino antes de icar a vela." Passo 3, "Rota tracada,
  hora de icar as velas e conferir o conves antes de partir." Nenhuma
  instrucao tecnica, comando ou caminho foi cortada ou reescrita por
  causa da moldura.
- `docs/assets/site.css`, classes novas `.hero .pitch` e `.step-item
  .step-frame`, tipografia discreta, sem caixa, sem cor forte, coerente
  com o resto do documento tecnico.
- Confirmado por screenshot real de `comece-aqui.html`, sem erro de
  console, pitch e molduras renderizando como planejado.

## Segunda extensao de escopo, teaser do VicPilot

Rodada seguinte ainda na mesma sessao. Pedido do usuario, dar destaque
visual ao VicPilot, a extensao de VS Code registrada em SPEC-042,
status `em discovery`, nenhum codigo de extensao existe ainda.
Restricao de honestidade aplicada sem pedir confirmacao, por ser
decorrencia direta de fato ja registrado em SPEC-042, nunca apresentar
o VicPilot como algo que esta tela instala ou ativa hoje. Por esse
motivo a opcao de "toggle" sugerida pelo usuario foi trocada por um
cartao informativo com selo "Em preparacao" e borda tracejada, visual
deliberadamente mais discreto que os cartoes de decisao real da mesma
tela, nenhum controle falso que pareceria fazer algo e nao faz nada.

**`installer-ui/`, Etapa 3, Bussola e Rota:**
- Novo `.preview-card` depois do cartao de escolha de formato de IDE,
  borda tracejada, `border-left` neutro em vez do acento ambar dos
  cartoes de decisao real, sem hover de elevacao.
- Icone SVG inline novo, retangulo com divisoria vertical perto da
  borda esquerda, remete a painel lateral de editor/extensao, mesmo
  estilo line-art `stroke="currentColor"` dos demais icones desta SPEC.
- Selo `.badge-soon`, pilula com borda ambar, texto "Em preparacao",
  reaproveitavel em qualquer superficie que precise sinalizar feature
  futura sem implicar controle funcional.
- Texto conecta o VicPilot a metafora do "painel de instrumentos" que
  se acopla ao editor, deixa explicito que a tela nao instala nem ativa
  nada da extensao ainda.
- Build de producao validado de novo, confirmado por screenshot real da
  Etapa 3 com o novo cartao.

**`docs/comece-aqui.md` e `.html`:**
- Novo bloco depois dos tres passos, reaproveitando `.callout`
  existente com modificador `.callout.preview`, mesma borda tracejada e
  selo "Em preparacao" do instalador, mesmo icone de painel de editor.
- Texto conecta o VicPilot ao acronimo `Versed Intelligence Copilot`
  registrado na extensao de escopo anterior desta SPEC, primeira vez
  que esse acronimo aparece de fato impresso numa pagina do produto,
  autorizado explicitamente pelo usuario nesta rodada, como explicacao
  do "Copilot" dentro do nome tecnico da extensao, nunca como troca do
  nome formal do produto, que continua Vic Squad Builder.
- Link direto pra SPEC-042 no GitHub, mesma pratica ja usada pelos
  outros callouts de "Fonte canonica" nas demais paginas de `docs/`.
- Confirmado por screenshot real do bloco renderizado, sem erro de
  console.

## Terceira extensao de escopo, pos-instalacao, Primeira Rota / Quick Starter

Rodada seguinte, mesma sessao. Pedido do usuario, a jornada nao podia
terminar numa tela morta depois do instalador reportar sucesso, o
verdadeiro "aha moment" e o primeiro comando rodado dentro do editor,
nao o fim da copia de arquivo. Esta rodada introduz a primeira mudanca
funcional real desta SPEC, alem de puramente visual, autorizada
explicitamente pelo usuario, "ajuste o script Python `instalar_gui.py`
para suportar a tentativa de abertura do VS Code".

Duas correcoes de conteudo aplicadas sem pedir confirmacao previa, por
serem decorrencia direta de fato ja registrado em SPEC-042, VicPilot
`em discovery`, nenhum codigo de extensao existe, nenhum participante de
chat `@vic-pilot` esta registrado em lugar nenhum. O roteiro original
do usuario pedia um passo "confirme se o VicPilot esta selecionado no
seletor de contexto do chat" e um comando de teste `@vic-pilot verifique
o status da fundacao`, os dois substituidos pelo unico fluxo que
realmente funciona hoje, abrir Claude Code ou GitHub Copilot e invocar
`squad-triagem` em prosa, exatamente como `comece-aqui` ja documentava
antes desta SPEC. Sem essa troca, o Quick Starter instruiria o usuario a
rodar um comando que erra na cara dele.

**`installer-ui/`, Etapa 4, Lancamento:**
- Novo estado `showOnboarding` (signal) em `app.ts`, ligado a
  `res.status === 'success'` da resposta real do backend, nao a
  qualquer resposta HTTP 200, backend sempre responde 200 mesmo em erro
  logico, `status` no corpo e que diferencia.
- Painel `.onboarding-card` substitui os botoes de acao e o card de
  Atualizacao Remota assim que a instalacao termina com sucesso,
  mantendo o principio de uma tela, um foco. Botao "Pular checklist"
  reverte pro mesmo `showOnboarding = false` e devolve a tela as acoes
  normais, serve tanto de "fechar painel" quanto de "voltar pra tela
  utilitaria" pro mesmo estado.
- Botao primario novo, "Abrir Repositorio no VS Code", so aparece
  quando `targetType() === 'project'`, despacha `POST /api/open-editor`
  com o caminho do projeto. Modo Global mostra nota explicando que nao
  ha uma pasta unica pra abrir automaticamente.
- Checklist de 3 itens com numeracao circular propria, reaproveitando o
  comando real, `quero montar uma squad nova, use o agente
  squad-triagem`, com botao de copiar, icone SVG inline novo de dois
  retangulos sobrepostos, `navigator.clipboard.writeText`, confirmado
  por leitura real do clipboard num teste headless com permissao
  concedida.
- Icone SVG inline novo pro botao de abrir editor, colchetes angulares
  `<>`, mesmo estilo line-art das demais.
- **Decisao de implementacao, toggle trocado por card informativo com
  acao real.** O pedido original sugeria um "toggle" pro Quick Starter,
  mantido como card com botao de acao de verdade aqui porque, ao
  contrario do card do VicPilot da rodada anterior, esta acao
  realmente faz algo, abre o editor, differente daquele caso onde nao
  havia nada real pra ligar.

**`instalar_gui.py`, mudanca funcional real:**
- Nova funcao `abrir_no_editor(destino)`, usa `shutil.which("code")`
  pra checar se o comando existe no PATH antes de tentar, nunca
  presume, se nao existir so avisa "abra manualmente em `<caminho>`"
  em vez de travar ou mentir que abriu. Se existir, `subprocess.Popen`
  com o binario resolvido, forma de lista, nunca `shell=True`, elimina
  risco de injecao mesmo o caminho vindo de campo de texto do usuario.
- Novo branch `/api/open-editor` no `do_POST`, mesmo padrao de captura
  de stdout que os outros endpoints ja usavam, nenhuma mudanca na forma
  do contrato HTTP existente, `instalar.py` e os demais endpoints
  continuam identicos.
- Validado com `curl` direto contra o endpoint real e com instalacao
  real de teste num diretorio isolado de scratch, fora do repositorio,
  nunca contra o proprio `squad-consultor` nem contra `projects/`,
  seguindo a mesma cautela ja registrada na memoria persistente sobre
  geradores de fixture serem destrutivos em cima de checkout existente.
- Fluxo completo confirmado ponta a ponta via Chromium headless contra
  o servidor Python real, os quatro passos, instalacao numa pasta de
  teste, aparecimento do painel de pos-instalacao, clique em abrir no
  editor, copia do comando pro clipboard, e clique em pular, todos
  gerando o log e a tela esperados, sem erro de console.

**`docs/comece-aqui.md` e `.html`:**
- Nova secao final, "Primeira Rota, o Quick Starter", fora do bloco
  `.steps` numerado porque nao e um passo a mais da instalacao, e um
  recapitulativo pra quem instalou por terminal ou pulou a tela final
  do instalador grafico. Mesmo comando `code "caminho"` e mesmo
  checklist de 3 itens do instalador, sem botao de copiar em HTML
  estatico, mesma convencao ja usada em todo bloco de comando da pagina,
  selecionar e copiar a mao.
- Confirmado por screenshot real, sem erro de console.

## Quarta extensao de escopo, glass ampliado, copy-to-clipboard e Quick Starter reformulado em docs/

Rodada seguinte, sessao nova, mesmo SPEC-051. Pedido do usuario, retomar
o redesenho de `docs/` com foco total em glassmorphism evidente em
todos os cards, exterminio de qualquer emoji remanescente, pitch
tambem no hero de `index.html`, e uma secao Quick Starter em
`comece-aqui.html` com checklist visual e botao de copiar.

Achado antes de qualquer edicao, leitura direta confirmou que a maior
parte do pedido ja estava implementada sem commit no working tree
pelas rodadas anteriores desta mesma SPEC, zero emoji em todas as sete
paginas de `docs/`, icones SVG inline ja presentes, IBM Plex ja
carregada, pitch ja em `comece-aqui.html`. Isso mudou a natureza do
trabalho de "modernizar do zero" pra "estender o que ja existe",
confirmado com o usuario antes de prosseguir.

Tres pontos de atrito levantados e resolvidos com o usuario via
pergunta direta:
- Glassmorphism amplo pedido agora contra a restricao registrada na
  rodada 1 desta SPEC, glass so no hero por risco de contraste.
  Resolvido, estender com cuidado, opacidade de superficie alta o
  bastante pra manter contraste AA (78 a 85 por cento dependendo do
  componente), com textura ambiente nova no `body`, blobs radiais
  extras mais grade `repeating-linear-gradient` bem sutil (12 a 16 por
  cento de opacidade), pra o blur ter material pra distorcer em toda a
  pagina, nao so atras do hero.
- Honestidade sobre o VicPilot, reforcada com frase explicita nos dois
  callouts que citam a extensao, tanto o existente quanto o novo, "nao
  e um assistente de IA novo nem tem processamento de linguagem
  proprio, organiza e expoe a mesma conversa que voce ja tem hoje com o
  Claude Code ou o GitHub Copilot".
- Reaproveitar versus refazer, decidido reaproveitar o conteudo textual
  integralmente e so reestruturar HTML onde necessario, na pratica
  nenhuma pagina precisou de reestruturacao alem da nova secao Quick
  Starter, porque as classes de card ja existentes (`.nav-card`,
  `.value-card`, `.callout`, `.gate`, `.diagram-wrap`) ja aceitavam o
  novo CSS sem mudanca de marcacao.

Colisao real detectada em tempo real, nao so WIP parado. Durante esta
rodada, duas edicoes desta sessao voltaram com aviso de "arquivo
modificado em disco desde a ultima leitura", em `docs/comece-aqui.html`
e neste proprio arquivo SPEC-051.md, evidencia de outra frente editando
ao vivo o mesmo recurso, "Primeira Rota / Quick Starter", em paralelo a
esta sessao, ver a secao "Terceira extensao de escopo" acima.
Duplicidade real encontrada e resolvida, uma secao `#primeira-rota`
simples (`ol.plain`, sem icone, sem botao de copiar) apareceu inserida
em `comece-aqui.html` entre a leitura inicial desta sessao e a escrita
da nova secao `#quickstart`, consolidada numa unica secao, conteudo
textual identico preservado, nenhuma perda.

Contradicao real entre as duas frentes, nao so estilo, a rodada
anterior desta SPEC fechou "sem botao de copiar em HTML estatico,
mesma convencao ja usada", esta rodada implementa exatamente esse botao
por pedido explicito e reforcado do usuario nesta sessao, "Eu exijo...
sem atalhos". Confirmado com o usuario via pergunta direta qual decisao
prevalece, resposta, manter o botao de copiar desta rodada, a instrucao
explicita do usuario nesta sessao prevalece sobre a convencao default
que a outra frente tinha adotado sem confirmar com o usuario.

**`docs/assets/site.js` (novo):**
- Utilitario de copiar-pra-clipboard, progressive enhancement, escaneia
  todo `<pre>` da pagina no load, exceto `pre.mermaid`, envolve num
  wrapper `.code-block` e injeta um `.copy-btn` com icone SVG inline e
  feedback "Copiado" temporario, via `navigator.clipboard.writeText`.
  Sem dependencia externa, se o navegador nao suportar Clipboard API o
  bloco de codigo continua legivel e selecionavel a mao, mesmo
  comportamento de antes.
- Carregado via `<script src="assets/site.js" defer>` nas sete paginas
  HTML de `docs/`, antes do script do Mermaid em `arquitetura.html` pra
  evitar qualquer ordem de carregamento ambigua, embora os dois nunca
  se toquem, `pre.mermaid` e explicitamente ignorado pelo utilitario.

**`docs/assets/site.css`:**
- Textura ambiente nova no `body`, quatro `radial-gradient` extras
  distribuidos ao longo da altura da pagina mais duas
  `repeating-linear-gradient` de grade bem sutil, pra sustentar o
  efeito de vidro em qualquer ponto do scroll, nao so no topo.
- Glass estendido pra `.nav-card`, `.value-card`, `.callout` (inclui
  `.callout.preview`), `.gate`/`.gate-head`, `.diagram-wrap` e
  `.table-wrap` (novo tratamento de card pras tabelas de
  `arquitetura.html` e `fronteiras.html`, antes sem nenhuma borda).
- Estilo novo `.code-block`/`.copy-btn` pro utilitario de clipboard.
- Estilo novo `.quickstart-steps`/`.quickstart-step` pro checklist
  visual do Quick Starter.
- Dois bugs reais encontrados e corrigidos durante a verificacao
  visual, nao pedidos pelo usuario mas bloqueando a leitura da pagina:
  - `<code>` inline dentro do hero escuro, em `arquitetura.html`,
    `fronteiras.html` e `instalacao.html`, herdava a regra generica
    `background: var(--surface-2)` pensada pro corpo claro da pagina,
    ilegivel sobre o fundo blueprint escuro do hero. Corrigido com
    regra dedicada `.hero code`.
  - `.value-grid` deixava um bloco solido da cor de fundo do grid
    aparecendo quando o numero de `.value-card` nao preenche a ultima
    linha, visivel em `index.html` com seis cards em layout de quatro
    colunas. Corrigido dando border proprio a cada `.value-card`, sem
    depender do fundo do container aparecer no espaco entre cards.

**`docs/index.html`:**
- Paragrafo do Pitch replicado no hero, mesmo texto ja aprovado em
  `comece-aqui.html`, entre o `lede` e o `cta-row`.

**`docs/comece-aqui.html` e `.md`:**
- Secao "Primeira Rota, o Quick Starter" reformulada com checklist
  visual de tres cartoes com icone e numero (abrir o editor, abrir a
  conversa, teste de fogo), dois blocos de comando com botao de copiar,
  e um callout final ligando de volta ao callout do VicPilot ja
  existente, via ancora `#vicpilot`.
- Callout do VicPilot, tanto o existente quanto o novo, ganhou frase
  adicional reforcando que a extensao nao e uma IA nova nem tem
  processamento de linguagem proprio.
- `comece-aqui.md` recebeu a mesma frase de reforco de honestidade, pra
  manter `.md` e `.html` em paridade de conteudo.

Verificacao real, nao so alegada. Chromium headless via Playwright,
sete paginas de `docs/`, zero erro de console em todas, screenshot
full-page de cada uma conferido visualmente, incluindo antes e depois
dos dois bugs encontrados.

Escopo desta rodada, `docs/` apenas, por pedido explicito do usuario,
"FOCO 100% EM docs/". `installer-ui/` nao foi tocado, mudancas
relatadas na secao "Terceira extensao de escopo" acima sobre
`installer-ui/` e `instalar_gui.py` sao da outra frente concorrente,
nao desta rodada.

## Quinta extensao de escopo, exemplo de arquitetura deixa de ser so microsservicos

Rodada seguinte, sessao nova, mesma SPEC-051. Pedido do usuario, a etapa
Calado do Navio (etapa 2 do instalador) so mostrava um exemplo de arvore
de pastas, arquitetura de microsservicos, "fabrica-vendas/", com
"microservice-pagamentos/" e "microservice-carrinho/" como galhos, e o
paragrafo de introducao (`step-lede`) citava "microsservicos" no texto
fixo. Isso passava a impressao de que a fabrica so serve esse tipo de
arquitetura, quando na pratica serve qualquer organizacao de projeto.
Pedido explicito, cobrir pelo menos tres arquiteturas, microsservicos,
projeto de dados com Python/Jupyter e monolitos diversos, ampliado
durante a mesma sessao pra incluir tambem projetos de jogos.

Decisao de design perguntada ao usuario antes de implementar, por
mudar a estrutura visual da tela, tres opcoes levantadas, seletor de
abas trocando a arvore ilustrada, tres blocos estaticos simultaneos, ou
so texto generico sem arvore nenhuma. Usuario escolheu seletor de abas,
opcao recomendada, por reforcar a mensagem de forma interativa sem
aumentar a densidade visual da tela pra quem so quer ver o exemplo mais
proximo do proprio projeto.

**`installer-ui/`, Etapa 2, Calado do Navio:**
- `step-lede` reescrito, deixou de citar "microsservicos" especificamente,
  passou a dizer que a fabrica funciona com qualquer arquitetura e convida
  a olhar o exemplo mais proximo do projeto do usuario logo abaixo.
- Novo array `archExamples` em `app.ts`, quatro entradas, label, root da
  arvore, nota "instale aqui" e lista de galhos, microsservicos (exemplo
  antigo preservado sem alteracao), dados Python/Jupyter (`fabrica-dados/`,
  `notebooks/`, `pipelines/`, `src/`), monolito (`sistema-erp/`, `app/`,
  `config/`, `tests/`) e jogos (`estudio-jogo/`, `assets/`, `scripts/`,
  `builds/`). Novo signal `archExampleIndex` mais `computed` derivado
  `activeArchExample`, puramente ilustrativo, nao le nem grava em lugar
  nenhum, nao interfere no `targetProject` real digitado pelo usuario nem
  no payload que `install()` manda pro backend.
- `app.html`, a arvore fixa que antes tinha os tres `tree-row` escritos a
  mao virou dois `*ngFor`, um pro grupo de abas (`.arch-tabs`/`.arch-tab`,
  toggle button simples com `aria-pressed`, nao tab ARIA completo porque
  nao ha paineis de conteudo separados por teclado alem da propria arvore)
  e outro pros galhos da arvore ativa, elimina duplicacao de markup que a
  versao anterior so tinha porque so existia um exemplo.
- CSS novo `.arch-tabs`/`.arch-tab` em `app.css`, pill discreto, mesma
  paleta ambar/navy e fonte mono ja usada no resto da tela, sem efeito de
  elevacao ou glass novo, consistente com a diretriz de design sobrio ja
  fechada nesta SPEC, nenhuma gamificacao. `.factory-tree` teve o
  `margin-top` reduzido de `1.1rem` pra `0.7rem` pra nao duplicar o
  espacamento que as abas novas ja trazem acima dela.
- Build de producao validado, `ng build --configuration production`, sem
  erro. Confirmado por screenshot real via Chromium headless das quatro
  abas, incluindo a troca de exemplo ao clicar, zero erro de console em
  todas.

## Criterio de Saida

- Escopo de telas levantado, feito.
- Direcoes de design avaliadas, feito.
- Decisao de direcao de design fechada pelo usuario, feito, Opcao A.
- Riscos tecnicos conhecidos levantados, feito.
- Execucao do redesenho nos arquivos fisicos, feito, `installer-ui/` e
  `docs/assets/site.css` mais paginas HTML de `docs/` atualizadas,
  registro detalhado acima.

Status `concluido`. Direcao de design Opcao A, carta nautica funcional,
sobria, sem gamificacao, aplicada em `installer-ui/` e em `docs/`, com
tecnicas modernas de CSS, gradiente, glass pontual, elevacao,
micro-interacao, mais icones SVG inline substituindo glifos antigos.
`instalar_gui.py` fora do escopo real por nao ter nada de visual pra
mudar. Rodada seguinte, mesma sessao, extensao pra roteiro e UX
narrativa, Pitch aprovado, fluxo do instalador quebrado em quatro
etapas de progressive disclosure, molduras narrativas de uma linha em
`docs/comece-aqui`, acronimo `Versed Intelligence Copilot` registrado
como tagline sem virar nome formal, tudo detalhado na secao "Extensao
de escopo" acima, nenhuma logica de instalacao ou binding com o backend
Python alterado em nenhuma das duas rodadas.
