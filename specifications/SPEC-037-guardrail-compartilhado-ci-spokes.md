---
id: SPEC-037
titulo: Distribuicao de guardrail compartilhado pra CI de cada spoke
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-037-guardrail-compartilhado-ci-spokes.md (este arquivo)
  - template/.squad/code_review/guardrails/ (destino canonico proposto, sem mudanca ainda)
  - template/.claude/skills/guardrails-backend-*/scripts/render_*.py (out-dir a repensar, quando fechado)
  - template/.squad/management/tools/guardrails_extractor.py (get_tipo_projeto assume stack unica, risco achado em SPEC-039)
---

## Objetivo

Especificar como a configuracao de guardrail compartilhada, que o usuario
confirmou querer unica pro produto inteiro, chega de fato na esteira de
CI de cada spoke, respeitando a restricao do proprio produto, so git e
python, sem pacote externo. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) e de
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md).

## Risco adicional, achado durante SPEC-039

`guardrails_extractor.py`, funcao `get_tipo_projeto`, le um unico campo
`tipo_projeto` de `DOMINIOS.yaml` na raiz da squad, presumindo uma stack
so pra squad inteira. Numa squad hub e spokes, cada spoke pode ser uma
stack diferente. A config de guardrail compartilhada que esta SPEC
distribui precisa considerar isso, "compartilhada" pode significar regra
generica que vale pra qualquer stack, nomenclatura e comentario por
exemplo, mas nao pode significar um catalogo de guardrail especifico de
Java aplicado sem ajuste a um spoke TypeScript. Registrado aqui, ainda
sem solucao, cross referenciado em
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md), que achou o
mesmo problema pelo lado da geracao de cards.

## Pergunta em aberto real, ainda nao levantada antes desta SPEC

Qual plataforma de CI os spokes usam, GitHub Actions ou outra, e se varia
por spoke. Nenhuma pesquisa foi conduzida ainda porque pesquisar em cima
de pressuposto nao validado seria desperdicio. Esta pergunta precisa ser
respondida pelo usuario antes de qualquer uma das opcoes abaixo ser
escolhida.

## Opcoes tecnicas levantadas, nenhuma escolhida

1. **CI do spoke faz checkout do hub tambem.** A esteira do spoke ganha
   um passo a mais, clonar ou fazer checkout raso do repositorio hub,
   ler a config de la. Exige que a CI do spoke tenha permissao de acesso
   ao repositorio hub, questao de credencial entre repositorios.
2. **Hub publica a config como artefato buscavel por URL.** A CI do
   spoke faz um `curl` ou equivalente contra uma URL raw do hub. Mais
   simples que checkout completo, mas exige o hub ser publico ou a CI
   ter token de leitura configurado.
3. **Sincronizacao automatizada, copia com checagem de desvio.** Um
   processo, disparado por humano ou por CI do proprio hub, copia a
   config renderizada pra dentro de cada spoke registrado, e um comando
   separado verifica se algum spoke ficou com copia desatualizada em
   relacao ao hub, alimenta a fase de escrita da extensao de VS Code, ver
   SPEC-042.

## Por que nenhuma foi escolhida ainda

As tres tem trade off real de permissao, credencial e complexidade
operacional que dependem da resposta da pergunta de CI acima. Escolher
sem essa resposta e Especular sem dado concreto, pratica que este
repositorio ja rejeitou explicitamente em decisao anterior registrada em
`specifications/README.md`, backlog de advisor externo.

## Limites

- Esta SPEC nao autoriza nenhuma edicao nos renderers de
  `guardrails-backend-*`.
- Nao escolhe entre as tres opcoes sem a pergunta de CI respondida
  primeiro.

## Criterio de Saida

- Pergunta de plataforma de CI respondida pelo usuario.
- Uma das tres opcoes escolhida, ou uma quarta opcao registrada se
  nenhuma servir.
- Mecanismo de checagem de desvio especificado em detalhe, campo a campo,
  se a opcao 3 for a escolhida.
- Risco de `tipo_projeto` unico por squad tratado, escolha explicita entre
  guardrail generico sem stack, guardrail por spoke com stack propria, ou
  combinacao dos dois.
