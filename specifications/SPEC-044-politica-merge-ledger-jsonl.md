---
id: SPEC-044
titulo: Documentacao afirma politica de merge union do ledger que nao existe no codigo
severidade: medio
status: corrigido
descoberto_em: 2026-08-21
fase: 6
arquivos_afetados:
  - docs/guia-do-usuario.html (corrigido)
  - template/.squad/management/PROTOCOLO_WORKTREES.md (corrigido)
  - template/.squad/README.md (corrigido)
  - projects/loja-virtual/.squad/management/PROTOCOLO_WORKTREES.md (corrigido)
  - projects/loja-virtual/.squad/README.md (corrigido)
---

## Objetivo

Corrigir uma afirmacao factualmente errada, presente em seis pontos de
cinco arquivos, de que existe uma "politica de merge union" configurada
em `.gitattributes` protegendo o merge paralelo de `LEDGER.jsonl`.
Achado durante a revisao ceptica das SPECs 032 a 043, Fase 6, numa
segunda camada de auditoria independente, e verificado por mim mesmo
antes de escrever esta SPEC.

Mesma classe de achado que motivou
[SPEC-004](SPEC-004-hooks-inativos-fronteira-dominio.md) originalmente,
documentacao operacional afirmando mecanismo que nunca existiu.
Diferente dos outros dois itens do backlog de `specifications/README.md`,
que esperam dado externo antes de fechar, este achado tem escopo inteiro
dentro do proprio repositorio, verificavel e corrigivel na hora.

## Achado, verificado por mim mesmo

Nenhum arquivo `.gitattributes` existe na raiz deste repositorio nem em
`template/`, confirmado por busca recursiva. `git config --get-regexp
"^merge\."` volta vazio, nenhum merge driver customizado configurado em
lugar nenhum. A afirmacao de politica de merge union em `.gitattributes`
aparece, palavra por palavra ou em variacao proxima, em

- `docs/guia-do-usuario.html`, duas ocorrencias, secao Cerimonias e FAQ.
- `template/.squad/management/PROTOCOLO_WORKTREES.md`, secao Execucao.
- `template/.squad/README.md`, secao Extensoes e criterio de adocao.
- `projects/loja-virtual/.squad/management/PROTOCOLO_WORKTREES.md`, copia
  do template.
- `projects/loja-virtual/.squad/README.md`, copia do template.

## Causa raiz tecnica real

`LEDGER.jsonl` e um arquivo de texto com um objeto JSON por linha,
append-only. O merge padrao do git, linha a linha, ja combina duas
branches sem conflito na maioria dos casos, nao por nenhuma politica
configurada, mas porque cada lado normalmente so adiciona linha nova no
fim do arquivo, nunca edita linha existente, e esse padrao de edicao
especifico e o que faz o merge de texto trivial funcionar bem, sem exigir
merge driver customizado nenhum.

O que pode dar errado nesse cenario, duas pessoas trabalhando em paralelo
escolherem o mesmo proximo identificador, `SQ-NNN`, gerando duas linhas
com id igual depois do merge. Isso e real e e pego, mas nao pelo
`squad_validator.py` que a documentacao citava vagamente como "o
validador", e sim por `template/.squad/management/tools/ledger_validator.py`,
que tem checagem explicita de id duplicado, confirmada lendo o codigo,
mensagem de erro `"id duplicado, {identificador} ja usado na linha..."`.

## Correcao aplicada

Nos cinco arquivos, a frase que atribuia o comportamento a uma "politica
de merge union em `.gitattributes`" foi reescrita pra descrever a causa
raiz real, formato JSONL append-only mais comportamento padrao do merge
de texto do git, sem inventar mecanismo configurado que nao existe, e a
deteccao de id duplicado foi atribuida ao script real,
`ledger_validator.py`, nao a "o validador" generico.

## Decisao nao tomada nesta SPEC

Ficou fora do escopo desta correcao criar um `.gitattributes` de verdade
com merge driver customizado pro ledger, virando a politica real em vez
de comportamento emergente do formato. Isso continua como melhoria
possivel, nao um bug, o comportamento atual, sem `.gitattributes`, ja
funciona pra append simples, so nao tinha documentacao fiel a ele. Se o
dono do repositorio quiser essa politica explicita no futuro,
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) ja registra essa
mesma decisao como pergunta em aberto pro cenario de hub e spokes.

## Criterio de Saida

- Seis ocorrencias nos cinco arquivos corrigidas, feito.
- Nenhum arquivo do produto afirma mais politica de merge configurada que
  nao existe.
- `ledger_validator.py` citado pelo nome certo onde a documentacao
  menciona deteccao de id duplicado.
