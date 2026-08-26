---
id: SPEC-054
titulo: Busca inteligente client side na documentacao HTML estatica de docs/
severidade: planejamento
status: planejado
descoberto_em: 2026-08-26
fase: 11
arquivos_afetados:
  - specifications/SPEC-054-busca-client-side-documentacao-html.md, este arquivo
  - Nenhum arquivo de codigo, HTML, CSS, JS ou Python criado ainda, esta SPEC nao autoriza implementacao
---

## Objetivo

Registrar o desenho de uma busca de texto client side para as sete
paginas HTML estaticas de `docs/`. Motivacao direta, as personas do
produto agora direcionam o usuario humano pra documentacao HTML sempre
que ha duvida, mas a documentacao hoje nao tem nenhuma caixa de busca, o
usuario so tem os quatro nav-cards de `index.html` e a barra de topo
compartilhada pra navegar, sem forma de pesquisar termo dentro do
conteudo. Escopo desta rodada e exclusivamente o desenho da arquitetura,
motor de busca escolhido, geracao de indice e componente de UI, sem
nenhuma linha de codigo de implementacao, por pedido explicito do
usuario.

## Discovery tecnico, como docs/ e gerado hoje

Levantamento feito por leitura direta do diretorio, nenhum dado
suposto.

- `docs/` tem sete paginas HTML, `index.html`, `comece-aqui.html`,
  `instalacao.html`, `arquitetura.html`, `fronteiras.html`,
  `catracas.html` e `guia-do-usuario.html`, mais dois arquivos Markdown
  que sao fonte paralela mantida a mao, `comece-aqui.md` e
  `INSTALACAO.md`. Nao existe gerador estatico nenhum, sem Jekyll, sem
  Hugo, sem MkDocs, sem Sphinx, sem nenhum framework de site estatico.
  Cada HTML e escrito e editado a mao, direto, confirmado em
  [SPEC-051](SPEC-051-redesenho-visual-docs-instalador-vic.md).
- As sete paginas compartilham `docs/assets/site.css` via `<link>` e
  `docs/assets/site.js` via `<script defer>`, mesmo esqueleto de
  `.topnav` no topo com marca e links de navegacao identicos em todas.
  `docs/assets/` nao tem nenhum arquivo de configuracao de build, sem
  `package.json`, sem bundler, sem transpilador, os dois arquivos ali
  sao consumidos exatamente como estao escritos no disco.
- `docs/assets/site.js`, unico script hoje, e utilitario de
  progressive enhancement pra botao de copiar em bloco `pre`, injetado
  via `navigator.clipboard.writeText`, sem nenhuma dependencia externa,
  se o navegador nao suportar a API o bloco continua legivel a mao.
  Esse utilitario e o precedente direto de estilo pra qualquer script
  novo que esta SPEC propuser, mesmo principio de nao quebrar a pagina
  base se o recurso novo falhar.
- Cobertura de `id` em heading e baixa e inconsistente hoje.
  Levantamento real por arquivo, `arquitetura.html` tem nove headings e
  zero id, `catracas.html` tem cinco headings e zero id,
  `guia-do-usuario.html` tem vinte e sete headings e quinze id,
  `comece-aqui.html` tem nove headings e tres id, `fronteiras.html` tem
  cinco headings e tres id, `index.html` tem catorze headings e tres
  id, `instalacao.html` tem sete headings e quatro id. Isso importa
  porque deep link de resultado de busca pra uma secao especifica so
  funciona em heading que tem `id` estavel.
- `docs/README.md` documenta dois modos de consumo da documentacao
  HTML, abrir o arquivo direto num navegador, uso normal e principal, e
  ocasionalmente pedir pro Claude publicar a pagina de novo via
  Artifact, uso secundario ja existente hoje independente desta SPEC.
  O modo principal implica que o usuario tipicamente abre o arquivo
  local via `file://`, clique duplo no Explorer por exemplo, nao
  necessariamente atras de um servidor HTTP. Nenhum workflow de GitHub
  Pages ou de servidor estatico dedicado pra `docs/` foi encontrado no
  repositorio.
- `docs/arquitetura.html` carrega Mermaid via CDN externo, jsdelivr,
  risco ja registrado em SPEC-051 como decisao em aberto, vendorizar ou
  nao. Citado aqui so como referencia cruzada, essa SPEC nao decide
  esse ponto, mas a decisao de motor de busca desta SPEC segue a
  direcao oposta por escolha deliberada, ver secao de decisao abaixo.
- Todo script Python do repositorio, `scripts/*.py`, usa exclusivamente
  biblioteca padrao, `json`, `re`, `argparse`, `pathlib`, `hashlib`,
  `shutil`, `subprocess`, `os`, `sys`, `tempfile`, `datetime`,
  `importlib.util`, `stat`. Nenhum import de pacote externo, nenhum
  `requirements.txt` na raiz do projeto real, so em `evals/`, que e
  harness isolado de avaliacao, fora do produto. Convencao confirmada
  tambem em prosa de `scripts/specs_readme_gerador.py`, que se descreve
  como "parser burro de proposito... sem dependencia externa de
  biblioteca YAML". Qualquer script Python novo criado a partir desta
  SPEC segue a mesma regra, biblioteca padrao apenas.
- `specifications/README.md` e regenerado por
  `scripts/specs_readme_gerador.py` a partir do frontmatter de cada
  `SPEC-NNN.md`, rodado a mao depois de qualquer mudanca de status, sem
  gatilho automatico. E o precedente direto de "indice gerado por
  script Python rodado a mao" que esta SPEC usa como modelo pro indice
  de busca.
- O proprio repositorio `squad-consultor` nao tem `.github/workflows`
  na raiz, os workflows de CI encontrados pertencem ao template que a
  Fabrica instancia dentro de projeto alvo, hub e spoke, nunca ao
  proprio repositorio da Fabrica. Ou seja, hoje nao existe CI nenhum
  que valide `docs/` contra drift de qualquer tipo.

## Decisao arquitetural, motor de busca

**Escolhido, Fuse.js na versao 6.6.2, arquivo unico vendorizado
`dist/fuse.min.js`.**

Motivo, em ordem de peso.

1. Corpus pequeno e conhecido, sete paginas, pouco mais de mil linhas
   de HTML somadas. Busca de texto completo com indice invertido tipo
   Lunr ou FlexSearch e desenhada pra corpus grande, o ganho de
   performance delas nao se paga nesse volume, e ambas trazem
   complexidade de configuracao maior sem beneficio real aqui. Fuse.js
   faz correspondencia aproximada direto contra os campos indexados,
   suficiente e mais simples pra essa escala.
2. Conteudo e portugues do Brasil com acentuacao padrao, por decisao
   ja fechada em [SPEC-049](SPEC-049-excecao-acentuacao-doc-usuario-vic.md).
   Lunr.js usa stemmer Porter em ingles por padrao, suporte a
   portugues exige plugin adicional, `lunr-languages`, mais um arquivo
   pra vendorizar e manter em sincronia de versao. Fuse.js nao faz
   stemming nenhum, so correspondencia aproximada de string, o que o
   torna neutro em relacao a idioma, sem exigir plugin de idioma
   nenhum.
3. Achado relevante, a regra global do usuario em CLAUDE.md pede pra
   nunca usar acento ao escrever em portugues em nenhum contexto de
   trabalho. Isso significa que a pessoa que mais vai usar essa busca
   no dia a dia tende a digitar consulta sem nenhum acento, contra
   conteudo que tem acento por causa da excecao de SPEC-049. A decisao
   de normalizacao cobre esse caso, ver secao seguinte, e Fuse.js por
   nao fazer nenhum pre processamento linguistico proprio, se encaixa
   bem numa normalizacao customizada de remocao de diacritico aplicada
   tanto no indice quanto na consulta digitada.
4. Achado decisivo sobre versao, Fuse.js a partir da serie 7.x
   reestruturou a distribuicao pra ESM e CJS apenas, `fuse.mjs` e
   `fuse.cjs`, e nao publica mais um build UMD classico que exponha
   `window.Fuse` direto via `<script src>` sem `type="module"`.
   Carregar um `<script type="module">` teria o mesmo tipo de restricao
   de seguranca que `fetch` sofre quando a pagina e aberta via
   `file://` em navegador baseado em Chromium, o que quebraria a busca
   justamente no modo de consumo principal de `docs/`, abrir o arquivo
   local direto sem servidor. A serie 6.x, confirmada em
   `fuse.js@6.6.2`, ainda publica `dist/fuse.min.js`, UMD classico,
   vinte e tres virgula cinco kB, zero dependencia de runtime, global
   `Fuse` disponivel via `<script>` comum, mesmo padrao de carregamento
   ja usado por `docs/assets/site.js` hoje. Por isso a versao pinada e
   6.6.2, nao a mais recente da 7.x, escolha deliberada pra manter
   compatibilidade com o modo `file://`.
5. Licenca MIT, biblioteca sem dependencia de runtime, arquivo unico
   facil de baixar manualmente uma vez e commitar, sem exigir `npm`,
   sem exigir bundler, coerente com `docs/` nao ter nenhum passo de
   build hoje.

Rejeitados e o motivo curto de cada um, registrado pra nao repetir a
mesma avaliacao numa sessao futura.

- **Lunr.js**, indice invertido solido, mas stemmer padrao em ingles
  penaliza corpus PT-BR, exigiria plugin extra de idioma so pra
  paridade minima com o que Fuse.js entrega nativo.
- **FlexSearch**, mais rapido e mais econômico de memoria em corpus
  grande, mas API de configuracao mais rica do que o problema exige
  aqui, overhead de decisao de tokenizer e de charset sem beneficio
  proporcional pra sete paginas.
- **Indice JSON buscado via `fetch` em tempo de execucao, sem
  biblioteca**, decisao de nao usar essa forma de carregar o indice
  esta detalhada na secao seguinte, mesma restricao de `file://` que
  motivou a escolha de versao do Fuse.js.

## Geracao do indice, como e quando

**Formato de entrega do indice, arquivo JavaScript classico, nao JSON
buscado via `fetch`.** O indice sera emitido como
`docs/assets/search-index.js`, um script classico que so atribui os
dados a uma variavel global, por exemplo
`window.VIC_DOCS_SEARCH_INDEX = [...]`, carregado via
`<script src="assets/search-index.js" defer>` nas sete paginas, na
mesma posicao onde `site.js` ja e carregado hoje. Motivo, carregar
esse mesmo conteudo via `fetch('search-index.json')` falha em
navegador baseado em Chromium quando a pagina esta aberta via
`file://`, por causa da mesma restricao de CORS que barra requisicao
de rede a partir de origem `file://`, que e exatamente o modo de
consumo principal de `docs/` documentado em `docs/README.md`. Um
`<script src>` classico carrega como qualquer outro recurso estatico
de pagina, sem essa restricao, e por isso e o formato resiliente pro
caso real de uso.

**Gerador, script Python novo, `scripts/gerar_indice_busca_docs.py`,
biblioteca padrao apenas.** Segue a mesma convencao ja usada por
`scripts/specs_readme_gerador.py`, script determinístico, rodado a mao,
sem instalar pacote nenhum. Usa `html.parser.HTMLParser`, da biblioteca
padrao, nunca `BeautifulSoup` ou `lxml`, coerente com o levantamento
desta SPEC de que nenhum script do projeto real tem dependencia
externa. Responsabilidades do gerador.

1. Ler cada `docs/*.html`, extrair titulo da pagina, `<title>`, e cada
   secao delimitada por heading, `h2` e `h3`, junto do texto do
   paragrafo seguinte ate o proximo heading, como corpo indexavel
   daquela secao.
2. Pra heading que ja tem `id`, usar o `id` existente como ancora do
   resultado de busca, nunca gerar um novo e sobrescrever. Pra heading
   sem `id`, hoje a maioria em `arquitetura.html` e `catracas.html`
   conforme o levantamento desta SPEC, o gerador calcula um slug
   deterministico a partir do texto do heading e escreve esse `id` de
   volta no HTML fonte, backfill, pra que o link de busca aponte pra
   uma ancora real e estavel, nunca so pro topo da pagina inteira.
3. Produzir, alem do texto original de exibicao, uma versao normalizada
   sem diacritico do titulo, do heading e do corpo de cada secao,
   usada so pra correspondencia, nunca pra exibicao. Normalizacao
   simples, decomposicao Unicode e remocao de marca diacritica,
   biblioteca padrao `unicodedata`, sem pacote externo. O mesmo
   algoritmo de normalizacao e replicado em JavaScript puro do lado do
   componente de busca, pra normalizar a consulta digitada do mesmo
   jeito antes de mandar pro Fuse.js, resolvendo o achado da secao
   anterior sobre consulta sem acento contra conteudo com acento.
4. Escrever `docs/assets/search-index.js` com o array de secoes
   indexadas, campos pagina, titulo da pagina, id da secao, texto do
   heading, trecho de corpo, mais os campos normalizados de
   correspondencia.
5. Rodar em modo `--dry-run` por padrao pra qualquer mudanca que
   reescreva `id` de heading no HTML fonte, imprime o diff proposto sem
   gravar, exige uma flag explicita, por exemplo `--write`, pra
   realmente alterar `docs/*.html`. Mesma cautela ja registrada na
   memoria persistente sobre gerador de fixture ser destrutivo em cima
   de checkout existente, esse gerador toca `docs/*.html` direto, exige
   confirmacao visivel do diff antes de gravar, nunca roda silencioso
   contra o working tree.

**Quando roda.** A mao, invocado pelo desenvolvedor sempre que o
conteudo de `docs/*.html` muda, exatamente como
`scripts/specs_readme_gerador.py` roda a mao apos mudanca de status de
SPEC. Levantamento confirmou que o proprio repositorio `squad-consultor`
nao tem `.github/workflows` na raiz, entao nao existe hoje nenhum
pipeline de CI capaz de reforcar essa regra automaticamente. Adicionar
uma checagem de CI que falhe se `search-index.js` estiver
desatualizado em relacao a `docs/*.html`, no mesmo espirito de
`boundaries_lint.py` e `phase_gate_validator.py`, fica registrado como
melhoria futura na secao de decisoes em aberto, fora do escopo
autorizado por esta SPEC.

## Desenho do componente de UI

Componente reaproveita a linguagem visual ja fechada em
[SPEC-051](SPEC-051-redesenho-visual-docs-instalador-vic.md), Opcao A,
carta nautica funcional, sobria, sem gamificacao. Nenhum elemento novo
de estilo e proposto, so composicao dos padroes visuais que `docs/`
ja tem, glass, elevacao, tipografia IBM Plex.

**Gatilho.** Botao novo dentro de `.topnav`, mesmo cabecalho
compartilhado por todas as sete paginas, posicionado apos o link de
GitHub. Icone de lupa em SVG inline, mesmo estilo line-art
`stroke="currentColor"` ja usado nos demais icones de `docs/`, com
rotulo curto "Buscar" e dica de atalho de teclado visivel ao lado,
por exemplo um pill discreto mostrando "/" ou "Ctrl K". Ativa tanto por
clique quanto pelo atalho de teclado global, tecla "/" ou combinacao
"Ctrl K", equivalente "Cmd K" em Mac, desde que o foco nao esteja
dentro de outro campo de texto da pagina.

**Modal de resultado.** Overlay centralizado sobre backdrop
semitransparente com leve `backdrop-filter: blur`, reaproveitando o
mesmo tratamento de vidro ja usado no `.title-block` do hero, unico
lugar de glass hoje conforme SPEC-051, agora estendido pra esse
segundo contexto, modal sobre fundo escurecido, que tem contraste
suficiente pro efeito ler bem sem prejudicar legibilidade, mesma
condicao que justificou o glass original.

- Campo de texto no topo do modal, foco automatico ao abrir, sem
  botao de submissao separado, resultado atualiza a cada tecla.
- Lista de resultado abaixo, agrupada por pagina de origem, cada item
  mostra o titulo da pagina como rotulo pequeno, o texto do heading da
  secao encontrada, e um trecho curto do corpo com o termo buscado
  destacado.
- Navegacao por teclado, seta pra cima e pra baixo move o item
  destacado, Enter navega pro item destacado, Esc fecha o modal e
  devolve o foco pro botao gatilho, clique fora do modal, no backdrop,
  tambem fecha.
- Clique ou Enter num resultado navega pra `pagina.html#id-da-secao`,
  usando o `id` real gravado no HTML pelo gerador, nunca so pro topo da
  pagina.
- Estado vazio, consulta sem nenhum resultado mostra mensagem curta,
  sem sugestao inventada, sem resultado aproximado forcado.
- Progressive enhancement, o botao gatilho so aparece depois que
  `search-index.js` e `fuse.min.js` carregarem com sucesso e o
  componente conseguir inicializar. Se qualquer um dos dois falhar por
  qualquer motivo, o botao simplesmente nao aparece, a pagina continua
  inteira e navegavel pelos links de `.topnav` e pelos nav-cards, mesmo
  principio ja usado pelo utilitario de copiar de `site.js`, nenhuma
  funcionalidade existente fica refem da busca nova.

**Arquivos novos previstos pra a rodada de implementacao**, so
registro de intencao, nenhum criado nesta SPEC, `docs/assets/fuse.min.js`
vendorizado, `docs/assets/search-index.js` gerado, `docs/assets/search.js`
com a logica de abrir o modal, normalizar consulta e chamar o Fuse.js,
`docs/assets/site.css` recebe classes novas pro modal, sem arquivo de
CSS separado, mesma convencao de arquivo unico compartilhado que
`docs/` ja segue hoje.

## Riscos e restricoes tecnicas conhecidas

- Cobertura de `id` em heading hoje e baixa, `arquitetura.html` e
  `catracas.html` tem zero, o gerador precisa fazer backfill
  deterministico pra que deep link funcione em todo resultado, nao so
  numa minoria de paginas. Risco de o slug gerado colidir entre duas
  secoes com heading de texto muito parecido dentro da mesma pagina,
  gerador precisa desempatar com sufixo numerico se detectar duplicata.
- `docs/arquitetura.html` ja depende de CDN externo, jsdelivr, pro
  Mermaid, decisao separada e ainda em aberto desde SPEC-051. Essa
  SPEC nao usa CDN nenhum pro motor de busca, decisao deliberada de
  manter tudo vendorizado, pra nao empilhar mais uma dependencia de
  rede em cima da que ja existe.
- Publicacao ocasional de uma pagina de `docs/` como Claude Artifact,
  documentada em `docs/README.md`, ja e um modo de consumo secundario
  que hoje nao carrega `site.css` nem `site.js` automaticamente, porque
  Artifact publica um arquivo por vez, sem os arquivos irmaos da pasta
  `assets/`. Essa limitacao e preexistente e nao criada por esta SPEC,
  a busca client side herda a mesma limitacao que os recursos atuais
  de `docs/` ja tem nesse modo secundario, sem piorar nem resolver
  esse ponto.
- Sem CI no proprio repositorio `squad-consultor` hoje, nada barra
  automaticamente um commit que altera `docs/*.html` sem rodar o
  gerador de indice depois, ficando o indice desatualizado ate alguem
  notar. Mitigacao dentro do controle desta SPEC e nomear o script de
  forma obvia e documentar o passo no fluxo de edicao de `docs/`,
  reforco automatizado fica pra decisao em aberto abaixo.

## Escopo autorizado por esta SPEC

Somente o desenho registrado neste arquivo, motor de busca escolhido e
motivo, formato e algoritmo de geracao do indice, comportamento do
gerador Python incluindo backfill de `id`, desenho do componente de UI,
riscos conhecidos e criterio de saida. Nenhum arquivo de codigo,
`docs/assets/fuse.min.js`, `docs/assets/search-index.js`,
`docs/assets/search.js`, `scripts/gerar_indice_busca_docs.py`, ou
qualquer alteracao em `docs/*.html` ou `docs/assets/site.css`, foi
criado ou modificado por esta SPEC. Implementacao fica pra SPEC
subsequente, mesma disciplina ja seguida entre
[SPEC-042](SPEC-042-extensao-vscode-companheira.md) e
[SPEC-052](SPEC-052-implementacao-vicpilot-v1.md).

## Decisoes em aberto

- Se o backfill automatico de `id` em heading deve rodar sempre em
  modo `--dry-run` por padrao, exigindo `--write` explicito toda vez,
  ou se depois de validado uma vez o time pode promover `--write` a
  padrao. Recomendacao registrada aqui, manter `--dry-run` como padrao
  permanente, custo de digitar uma flag a mais e baixo frente ao risco
  de reescrever HTML commitado sem revisao visivel do diff.
- Se vale a pena adicionar checagem de CI pro proprio repositorio
  `squad-consultor`, hoje inexistente, que falhe caso
  `search-index.js` fique desatualizado em relacao ao conteudo real de
  `docs/*.html`. Nao decidido nesta SPEC, registrado pra decisao
  futura, depende de o usuario querer abrir mao da politica atual de
  "Fabrica nao tem CI proprio, so os spokes fabricados tem".
- Granularidade de indexacao pra secao muito curta ou puramente
  visual, por exemplo um `.gate-head` de `catracas.html` que hoje e so
  icone mais titulo curto sem paragrafo de corpo. Gerador precisa de
  regra clara pro que conta como "corpo indexavel" quando a secao nao
  tem paragrafo nenhum logo abaixo do heading, decisao fina de
  implementacao, nao fechada nesta rodada de arquitetura.

## Criterio de saida

Testes que a rodada de implementacao subsequente precisa satisfazer
antes de fechar como corrigido, registrados aqui como contrato de
saida vindo desta SPEC de arquitetura.

- Abrir cada uma das sete paginas de `docs/*.html` direto via
  `file://`, sem nenhum servidor HTTP rodando, em pelo menos Chrome ou
  Edge e em Firefox, confirmar que o botao de busca aparece e funciona
  em ambos, sem erro de console.
- Com o navegador em modo offline de verdade, rede desligada nas
  ferramentas de desenvolvedor, repetir a busca em pelo menos duas
  paginas diferentes e confirmar resultado correto, provando ausencia
  de qualquer chamada de rede pro motor de busca ou pro indice.
- Digitar consulta sem nenhum acento, por exemplo "instalacao" ou
  "execucao", e confirmar que o resultado encontra secao cujo texto
  real tem acentuacao padrao, por exemplo "Instalacao" ou "execucao"
  do jeito que a excecao de SPEC-049 grafa esses termos.
- Clicar num resultado e confirmar navegacao pra `id` real da secao,
  nao so pro topo da pagina, em pelo menos uma pagina que hoje nao tem
  nenhum `id` de heading, `arquitetura.html` ou `catracas.html`, pra
  provar que o backfill do gerador funcionou.
- Testar navegacao via teclado completa, abrir com atalho, mover com
  seta, confirmar com Enter, fechar com Esc, sem precisar de mouse em
  nenhum passo.
- Editar um heading existente ou adicionar um novo em qualquer
  `docs/*.html`, rodar o gerador de novo, confirmar por diff que
  `search-index.js` reflete a mudanca e que a busca encontra o
  conteudo novo, provando que o indice nao e mantido a mao em paralelo
  ao HTML.
- Rodar o gerador duas vezes seguidas sem nenhuma mudanca no HTML
  entre as duas execucoes, confirmar que a segunda rodada nao
  reescreve `id` nenhum ja existente e produz `search-index.js`
  identico ao da primeira rodada, prova de idempotencia.
- Confirmar zero erro de console nas sete paginas com o componente de
  busca ativo, mesma disciplina de verificacao ja usada em todas as
  rodadas de SPEC-051.

Status `planejado`. Aguardando revisao do usuario antes de autorizar
SPEC de implementacao.
