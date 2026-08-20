# Formulario BRD

Preenchido pela persona brad-biz durante a entrevista de descoberta de
negocio, nunca pelo humano diretamente. Copie o bloco abaixo, preencha
cada linha, mantenha os marcadores INICIO/FIM exatos, e rode
`python {{DIR_SKILLS}}brad-biz/scripts/brd_parser.py <arquivo> --out-dir .squad/planning/discovery`.

Stakeholder e metrica repetem o bloco quantas vezes precisar, minimo um
de cada. Listas separadas por ponto e virgula, um item por trecho.

```
BRD_FORM_INICIO
titulo: 
problema: 
objetivos_negocio: 
escopo_incluido: 
escopo_excluido: 
restricoes: 
STAKEHOLDER_INICIO
nome: 
papel: 
poder_decisao: 
STAKEHOLDER_FIM
STAKEHOLDER_INICIO
nome: 
papel: 
poder_decisao: 
STAKEHOLDER_FIM
METRICA_INICIO
nome: 
meta: 
METRICA_FIM
BRD_FORM_FIM
```

## Guia de preenchimento

- `titulo`, nome curto da iniciativa, vira o nome da subpasta de saida, evite caracteres especiais, o parser normaliza mesmo assim.
- `problema`, o problema real hoje, nunca a solucao ja decidida. Se a resposta comecar com "precisamos de um sistema que", volte a pergunta, isso e solucao, nao problema.
- `objetivos_negocio`, metas mensuraveis, cada item precisa de numero ou criterio verificavel, "melhorar a experiencia" nao passa, "reduzir tempo de atendimento em 30 por cento" passa.
- `escopo_incluido`, obrigatorio ao menos um item.
- `escopo_excluido` e `restricoes`, podem ficar vazios, mas nunca omita a linha, deixe em branco depois dos dois pontos se de fato nao houver nada.
- `poder_decisao`, um destes tres valores exatos, alto, medio ou baixo.
- Bloco STAKEHOLDER, minimo um, repita quantos precisar, cada um com nome, papel e poder_decisao.
- Bloco METRICA, minimo um, repita quantos precisar, cada um com nome e meta.

Formulario com qualquer campo obrigatorio vazio ou lista obrigatoria sem
item produz linhas `PENDENTE: campo (motivo)` no lugar de gerar
`brd.json`. Corrija so os campos apontados e rode de novo.
