# Formulario de Processo, Estagio 2

Preenchido pela persona vic-biz depois que o `brd.json` do Estagio 1 ja
existe pro mesmo slug. Copie o bloco abaixo, preencha cada linha,
mantenha os marcadores INICIO/FIM exatos, e rode
`python .claude/skills/vic-biz/scripts/processo_parser.py <arquivo> --slug <mesmo-slug-do-brd> --out-dir .squad/planning/discovery`.

Ator e passo repetem o bloco quantas vezes precisar, minimo um ator e
minimo dois passos, um `inicio` e um `fim`. Regra e opcional, repita
quantas vezes precisar ou omita por completo.

```
PROCESSO_FORM_INICIO
tipo_fluxo: 
ATOR_INICIO
nome: 
raia: 
ATOR_FIM
ATOR_INICIO
nome: 
raia: 
ATOR_FIM
PASSO_INICIO
id: 
tipo: 
ator: 
descricao: 
proximo: 
PASSO_FIM
PASSO_INICIO
id: 
tipo: 
ator: 
descricao: 
proximo_se_sim: 
proximo_se_nao: 
PASSO_FIM
REGRA_INICIO
condicao: 
acao: 
REGRA_FIM
PROCESSO_FORM_FIM
```

## Guia de preenchimento

- `tipo_fluxo`, campo obrigatorio, um destes dois valores exatos, `as-is` ou `to-be`. `as-is` quando o fluxo mapeado e o processo atual, tal como observado hoje, com os problemas e gargalos reais. `to-be` quando o fluxo mapeado e o processo futuro, ja desenhado com a solucao proposta. Nunca deixe implicito, essa classificacao existe pra eliminar ambiguidade de escopo logo na origem, antes que vaze pras etapas seguintes.
- `nome` do ator, nome legivel que vira o rotulo visivel da raia no fluxograma.
- `raia`, identificador curto da raia, so letra, numero, hifen e underscore, sem espaco, vira o id do subgraph no Mermaid.
- `id` do passo, curto, sem espaco, unico dentro do formulario inteiro.
- `tipo`, um destes quatro valores exatos, `inicio`, `acao`, `decisao` ou `fim`. Minimo um passo `inicio` e um `fim`.
- `ator` do passo precisa casar com uma `raia` de algum bloco ATOR ja declarado, nao com o `nome`.
- `descricao`, texto livre, vira o rotulo do no no fluxograma, o parser escapa caractere que quebraria a sintaxe Mermaid, voce nao precisa escapar nada na mao.
- Passo `tipo: inicio` ou `tipo: acao` preenche `proximo` com o `id` do proximo passo. Passo `tipo: fim` nao preenche `proximo`, e o fim do caminho.
- Passo `tipo: decisao` preenche `proximo_se_sim` e `proximo_se_nao`, os dois obrigatorios, cada um com o `id` de outro passo. Decisao sem um dos dois fica pendente, o parser nunca assume caminho implicito.
- Bloco REGRA, campos `condicao` e `acao`, uma linha de tabela de decisao (BRE) por bloco. Totalmente opcional, omita se o processo nao tiver regra de negocio explicita alem do fluxo.

Formulario sem `brd.json` valido ja existente pro `--slug` informado
nunca roda, o parser exige o Estagio 1 completo primeiro. Formulario
com passo orfao, referencia a `id` inexistente, raia inexistente, ou
`id` duplicado produz linhas `PENDENTE: motivo` no lugar de gerar
`processo.json`. Corrija so os campos apontados e rode de novo.
