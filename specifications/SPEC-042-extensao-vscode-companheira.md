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

## Decisao em aberto, mesmo invariante de escritor unico do ledger

Achado em auditoria ceptica de segunda camada. O comando de paleta da
fase de escrita, acima, nao pode escrever `LEDGER.jsonl` diretamente, so
a skill lancadora tem essa autoridade, conforme fechado em
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md). Duas saidas possiveis,
nenhuma escolhida ainda.

- O comando de paleta prepara o conteudo, resolve o caminho do hub,
  monta o texto da linha, mas so entrega isso como rascunho pro humano
  colar ou pra sessao de IA confirmar, nunca grava sozinho.
- O comando de paleta invoca a skill lancadora de verdade, via algum
  mecanismo de integracao entre a extensao e a sessao de Claude Code ou
  Copilot aberta, delegando a escrita real pra ela, nunca escrevendo por
  conta propria.

## Decisoes em Aberto

- Nome da extensao, ainda nao escolhido.
- Publicacao interna da empresa versus VSIX privado versus marketplace
  publico, nao decidido, depende de quem mais vai usar isso alem do
  proprio usuario.
- Se a extensao tambem precisa cobrir o caso de squad num repositorio so,
  o caso especial declarado conforme a politica fechada em
  [SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md), ou se e
  exclusiva do modelo hub e spokes, que e o padrao.
- Estrutura tecnica da extensao, linguagem TypeScript e API padrao de
  extensao do VS Code assumidas como caminho obvio, nao confirmadas com o
  usuario ainda.

## Limites

- Esta SPEC nao autoriza criar nenhum arquivo de codigo de extensao.
- A fase de escrita nao comeca antes de SPEC-035 e SPEC-036 fecharem.
- Nenhum escopo de publicacao, marketplace ou distribuicao decidido
  ainda.

## Criterio de Saida

- Decisoes em Aberto acima resolvidas com o usuario, incluindo a decisao
  de escritor unico do ledger, nao so as quatro originais.
- Fase minima com especificacao de tela e campo fechada, pronta pra virar
  SPEC de implementacao propria.
- Fase de escrita reavaliada depois que SPEC-035 e SPEC-036 fecharem, pra
  confirmar que o desenho ainda bate com o schema final, e confirmado que
  nenhuma versao final da extensao escreve `LEDGER.jsonl` por conta
  propria.
