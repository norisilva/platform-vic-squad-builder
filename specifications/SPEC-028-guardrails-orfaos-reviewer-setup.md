---
id: SPEC-028
titulo: Guardrails nomenclatura e comentarios fora do RENDERERS do reviewer-setup
severidade: medio
status: corrigido
descoberto_em: 2026-08-19
corrigido_em: 2026-08-19
fase: 2
arquivos_afetados:
  - scripts/squad_reviewer_setup.py
  - tests/test_squad_reviewer_setup.py
---

## Objetivo

Mapear `nomenclatura` e `comentarios` no dict `RENDERERS` de
`scripts/squad_reviewer_setup.py`, pra essas duas skills, ja completas
no template, ficarem alcancaveis pela orquestracao automatica do
reviewer-setup, mesmo padrao dos outros seis guardrails ja mapeados.

## Sintoma

Descoberto durante uma auditoria ceptica de SPEC-011 a SPEC-027, sem
acesso ao historico das sessoes anteriores, pedida especificamente pra
conferir se o bug de caminho de saida que
[SPEC-014](SPEC-014-contrato-reviewer-setup.md) corrigiu, "Correcao
Posterior", tinha deixado algum caso irmao sem ser pego.

`template/.claude/skills/guardrails-backend-nomenclatura/` e
`template/.claude/skills/guardrails-backend-comentarios/` existem
completas, `SKILL.md` com secao Artefatos, renderer real em
`scripts/render_*.py`, templates prontos. As duas ja aparecem em
`CATALOGO_GUARDRAILS.yaml` sob `java_backend`, persona `brad-reviewer`,
prioridade `P1`. Nenhuma das duas aparecia em `RENDERERS` de
`scripts/squad_reviewer_setup.py`, so seis entradas, `spotbugs`,
`checkstyle`, `pmd`, `archunit-geral`, `archunit-java`,
`archunit-springboot`.

Consequencia pratica, `guardrails_selecionados` incluindo `nomenclatura`
ou `comentarios` caia em `guardrails_ignorados` com a mensagem "id
desconhecido, nao mapeado a nenhuma skill guardrails-backend-*",
tratado como se a skill nao existisse, quando na verdade existe e esta
pronta.

Nao e o mesmo bug que SPEC-014 corrigiu, la o caminho de saida gravado
estava errado, aqui nenhum caminho errado e gravado, o guardrail so
nunca era alcancado. Mesma familia de risco, scaffolding pronto que a
orquestracao automatica nao cobre.

## Causa raiz

`RENDERERS` e um mapa fechado por decisao deliberada, ver comentario em
`scripts/squad_reviewer_setup.py` linha 28 a 34 e o texto de
[SPEC-014](SPEC-014-contrato-reviewer-setup.md), "seis ids validos" foi
a lista fechada na hora que o contrato foi desenhado. As duas skills de
nomenclatura e comentarios foram construidas por
`guardrails-backend-nomenclatura` e `guardrails-backend-comentarios`
depois disso, mas nenhuma SPEC de 014 a 027 atualizou o mapa fechado do
orquestrador pra incluir as novas entradas do catalogo.

## Plano de correcao

1. Adicionar `nomenclatura` a `RENDERERS`, `out_rel` igual a
   `.squad/code_review/guardrails/nomenclatura`, mesmo caminho que
   `guardrails-backend-nomenclatura/SKILL.md` documenta na secao
   Artefatos.
2. Adicionar `comentarios` a `RENDERERS`, `out_rel` igual a
   `.squad/code_review/guardrails/comentarios/checar_comentarios.py`,
   mesmo caminho que `guardrails-backend-comentarios/SKILL.md` documenta.
3. `comentarios` encaixa no modo `out_file` ja existente sem mudanca de
   dispatch, `render_comentarios.py` so aceita `--context` e `--out`.
4. `nomenclatura` nao encaixa em nenhum dos tres modos existentes,
   `render_nomenclatura.py` exige `--module-root` e `--out-dir` na mesma
   chamada, escreve `NomenclaturaTest.java` dentro do modulo e
   `checkstyle-naming.xml` em `--out-dir` na mesma execucao. Modo novo,
   `module_root_e_out_dir`, passa os dois argumentos juntos, `--module-root`
   igual a `squad_root` e `--out-dir` igual a `squad_root / out_rel`, mesma
   limitacao de modulo unico que `archunit-*` ja tem, documentada no
   docstring do arquivo.
5. Dois testes novos em `tests/test_squad_reviewer_setup.py`, um por
   guardrail, confirmando instalacao real contra squad construida por
   `squad_builder.py`, sem mock, e o caminho exato em disco.

## Criterio de Saida

- `RENDERERS` de `scripts/squad_reviewer_setup.py` com oito entradas,
  as seis anteriores mais `nomenclatura` e `comentarios`.
- `guardrails_selecionados` incluindo `nomenclatura` ou `comentarios`
  instala de verdade, nao cai em `guardrails_ignorados`.
- Caminho de saida de cada uma bate com a secao Artefatos do SKILL.md
  correspondente.
- Suite de testes verde, incluindo os dois testes novos.

## Resolucao

`scripts/squad_reviewer_setup.py`, `RENDERERS` ganhou as duas entradas,
`nomenclatura` com `modo: module_root_e_out_dir` novo e `comentarios`
com `modo: out_file` ja existente. Comentario acima do dict atualizado
explicando o modo novo. `run_reviewer_setup` ganhou o branch
`module_root_e_out_dir`, monta o comando com `--context`, `--module-root`
e `--out-dir` juntos.

Dois testes novos, `test_reviewer_setup_nomenclatura_escreve_no_modulo_e_em_out_dir`
e `test_reviewer_setup_comentarios_escreve_no_caminho_documentado`,
ambos rodando `squad_reviewer_setup.py` de verdade contra squad
construida por `squad_builder.py`, confirmando `guardrails_instalados`
e o arquivo real em disco no caminho que o SKILL.md correspondente
documenta. Os dois passaram de primeira, sem retrabalho, confirmando que
as skills ja estavam prontas e so faltava o mapeamento.

`nomenclatura` mantem a mesma limitacao de modulo unico que
`archunit-*` ja tinha, squad multi-modulo precisa rodar o renderer
manualmente uma vez por modulo, mesma nota que o docstring do arquivo
ja registra pra archunit, mesmo principio, sem escopo novo criado por
esta SPEC.

Suite completa, 200 testes, verde, `pytest tests/ -q`. Eram 197 antes
desta SPEC, mais tres testes novos, os dois de nomenclatura e
comentarios aqui, e um terceiro de selecao mista em
`tests/test_squad_qa_setup.py`, achado separado da mesma auditoria,
documentado em `ECOSYSTEM_LEDGER.md`.
