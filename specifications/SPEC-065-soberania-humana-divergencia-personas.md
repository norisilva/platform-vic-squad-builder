---
id: SPEC-065
titulo: aviso destacado de soberania humana quando personas divergem, doc de usuario e UI do instalador
severidade: medio
status: corrigido
descoberto_em: 2026-08-28
corrigido_em: 2026-08-28
fase: 10
arquivos_afetados:
  - specifications/SPEC-065-soberania-humana-divergencia-personas.md (este arquivo)
  - specifications/README.md (linha de indice desta spec e de SPEC-064)
  - docs/guia-do-usuario.html (callout novo na secao Cerimonias)
  - docs/assets/search-index.js (indice regenerado)
  - installer-ui/src/app/app.html (bloco destacado no painel pos-instalacao)
  - installer-ui/src/app/app.css (estilo novo do bloco)
  - installer-ui/dist/ (bundle recompilado)
relacionadas:
  - SPEC-064-fonte-de-evidencia-gate-1.md, corrigiu a mecanica de qual persona produz qual prova no Gate 1, esta spec cobre o caso mais amplo, a decisao final entre personas que ainda assim divergem
---

## Objetivo

Tornar explicito e visualmente destacado, tanto na documentacao de usuario
quanto na UI do instalador, que quando duas personas da squad divergem em
julgamento tecnico a decisao final e sempre humana, nunca da IA. Pedido
direto do dono do produto depois de revisar SPEC-064, curadoria tecnica e
soberania do orquestrador humano, isso e inegociavel e nunca se transfere
pra IA, mesmo o modelo ja sendo humano no loop por doutrina.

## Justificativa

SPEC-064 resolveu a mecanica de qual persona produz qual tipo de prova no
Gate 1, mas isso so evita um tipo especifico de barragem indevida. Nada
impede que duas personas cheguem a avaliacoes tecnicas conflitantes mesmo
depois da mecanica corrigida, ou que uma area externa e uma persona
divirjam. Hoje nenhum artefato diz explicitamente, no momento em que isso
acontece, que a palavra final e do humano, nao da IA. A frase "humano no
loop" ja aparece solta em `docs/arquitetura.html` e
`docs/guia-do-usuario.html`, mas nunca como aviso destacado, proprio, ligado
ao momento exato de divergencia entre personas, nem em lugar nenhum da UI do
instalador, que e o primeiro contato do operador com a squad.

## Mecanismo

Dois lugares, texto apenas, nenhuma mudanca de mecanica ou de artefato de
decisao.

**Doc de usuario.** `docs/guia-do-usuario.html`, secao "03 -- Governanca",
depois da grade de cerimonias, ganha um `callout` novo, mesmo componente
visual ja usado nas demais paginas, `border-left` de destaque e icone de
atencao, avisando que divergencia entre personas se resolve por julgamento
humano, nunca por votacao entre IAs.

**UI do instalador.** `installer-ui/src/app/app.html`, painel pos-instalacao
"Primeira Rota", ganha um bloco novo `.sovereign-note`, mesma mensagem
resumida, logo depois do checklist de primeiros passos e antes do botao de
pular. Aparece pro operador antes mesmo da primeira sessao real com a squad.
Estilo novo em `installer-ui/src/app/app.css`, reusando as variaveis de cor
`--accent` e `--surface-2` ja usadas no resto do design system da UI, nao
inventa paleta nova.

## Limites

- So texto doutrinario, apoiado no que ja e verdade do modelo hoje. Nenhum
  campo novo no ledger, nenhuma regra de bloqueio automatico, nenhuma
  persona nova.
- Nao cobre desenho de mecanismo de escalonamento ou de registro formal de
  decisao humana em caso de divergencia, isso fica pra uma spec futura se o
  dono do produto pedir.

## Criterio de Saida

- `docs/guia-do-usuario.html` com o callout novo na secao Cerimonias.
- `docs/assets/search-index.js` regenerado.
- `installer-ui/src/app/app.html` e `app.css` com o bloco `.sovereign-note`
  no painel pos-instalacao.
- `installer-ui/dist/` recompilado via `npm run build`.
- `pytest tests/ -q` verde.

## Resolucao

Implementado em 2026-08-28, no mesmo dia do registro. Callout adicionado a
`docs/guia-do-usuario.html` reusando o componente `.callout` ja existente no
site, indice de busca regenerado por
`python scripts/gerar_indice_busca_docs.py`. Bloco `.sovereign-note` novo em
`installer-ui/src/app/app.html`, estilo dedicado em `app.css` reusando
`--accent`, `--accent-ink`, `--surface-2` e `--line-strong` do design system
existente, bundle recompilado por `npm run build` dentro de
`installer-ui/`. Suite completa `pytest tests/ -q` seguiu verde, nenhum
teste referencia texto de doc HTML ou de `app.html`, mudanca e estritamente
de conteudo visivel ao humano.
