---
id: SPEC-067
titulo: instalador visual ganha botao pra criar no disco a estrutura de pastas ilustrada na etapa Calado do Navio, nomes editaveis
severidade: medio
status: corrigido
descoberto_em: 2026-08-29
corrigido_em: 2026-08-29
fase: 10
arquivos_afetados:
  - specifications/SPEC-067-criar-estrutura-proposta-etapa2.md (este arquivo)
  - instalar_gui.py (funcao nova criar_estrutura, rota POST /api/create-structure)
  - installer-ui/src/app/app.ts (editableBranches, criar estrutura)
  - installer-ui/src/app/app.html (inputs editaveis na arvore, botao novo)
  - installer-ui/src/app/app.css (estilo minimo do input inline na arvore)
  - installer-ui/dist/ (bundle recompilado)
  - tests/test_instalar_ambiente.py (casos novos de criar_estrutura)
  - specifications/README.md (linha de indice desta spec)
relacionadas:
  - SPEC-066-instalador-preparo-ambiente-github.md, mesma area do instalador visual, painel diferente
---

## Objetivo

A etapa "Calado do Navio" mostra uma arvore ilustrativa, raiz mais
pastas filhas, so pra comunicar que a fabrica serve qualquer
arquitetura, sem criar nada de verdade. Pedido do dono do produto, dar
um botao "crie pra mim a estrutura proposta" que materializa essa
arvore no disco, dentro do Caminho da Fabrica ja escolhido, deixando o
operador renomear as pastas antes de criar, mantendo o esqueleto,
raiz mais o mesmo numero de pastas filhas do exemplo escolhido.

## Desenho

`editableBranches`, signal novo em `app.ts`, comeca como copia do
array `branches` do exemplo ativo. Trocar de aba de arquitetura
reseta pra copia do exemplo novo. Cada pasta filha da arvore vira um
`<input>` inline, `updateBranchName(i, valor)` atualiza so aquela
posicao, sem adicionar nem remover entrada, o esqueleto do exemplo
fica fixo, so o nome muda.

Botao novo abaixo da arvore, desabilitado quando falta o Caminho da
Fabrica, `createProposedStructure()` chama `POST /api/create-structure`
com `{ destino, pastas }`. `instalar_gui.py` ganha `criar_estrutura`,
mesmo contrato de `print`/`raise RuntimeError` das outras funcoes,
cria o `destino` com `mkdir(parents=True, exist_ok=True)` e depois cada
nome de `pastas` dentro dele, sanitizado contra caminho absoluto e
contra `..`, nunca escreve fora do `destino`.

## Limites

- Nao mexe na logica de instalacao dos agentes, `instalar()` ja cria
  os proprios diretorios que precisa via `mkdir(parents=True)`, esse
  botao e so conveniencia de scaffolding do projeto do operador.
- Pastas ja existentes nao dao erro, `exist_ok=True`, criar em cima de
  uma estrutura parcial e seguro.
- Sem suporte a arvore de mais de um nivel de profundidade nem a
  adicionar ou remover pasta filha, so renomear as que o exemplo ja
  ilustra.

## Resolucao

Implementado em 2026-08-29. `criar_estrutura` em `instalar_gui.py`,
`resolve()` a raiz e cada pasta filha e confere que a pasta resolvida
continua dentro da raiz antes de criar, rejeita `..` e caminho
absoluto, ignora nome vazio em vez de erro, silencioso o bastante pra
nao travar se o operador limpou um campo sem querer. `editableBranches`
em `app.ts`, input inline na arvore, `aria-hidden` removido do
container porque a arvore deixou de ser so decorativa. Orcamento de CSS
do componente ajustado de 12kB pra 14kB em `angular.json`, o estilo
minimo do input novo passou do teto antigo.

Seis testes novos em `tests/test_instalar_ambiente.py`, cobrindo
destino vazio, criacao normal, idempotencia sobre pasta ja existente,
`..`, caminho absoluto e nome vazio ignorado.

Achado 2, reportado ao vivo pelo dono do produto testando a propria
tela, qualquer tecla digitada no campo tirava o foco. O `*ngFor` sem
`trackBy` compara os itens do array por valor, cada tecla troca a
string daquele indice, o Angular entende que o item antigo saiu e um
novo entrou, destroi o `<input>` e cria outro no lugar, perdendo foco e
cursor a cada letra. Corrigido com `trackBy: trackByIndex`, o Angular
passa a reconhecer a posicao, nao o valor, como identidade do item, e
reusa o mesmo `<input>` do inicio ao fim da digitacao.

## Criterio de Saida

- Botao cria a raiz e as pastas filhas com os nomes editados no disco.
- Sanitizacao contra `..` e caminho absoluto coberta por teste.
- `pytest tests/ -q` verde.
