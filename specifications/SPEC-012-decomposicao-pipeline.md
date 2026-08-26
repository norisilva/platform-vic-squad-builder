---
id: SPEC-012
titulo: Decomposicao da pipeline em scripts independentes
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - scripts/squad_builder.py (novo)
  - scripts/squad_cards_generator.py (novo)
  - scripts/pipeline_common.py (novo)
  - scripts/squad_pipeline.py (wrapper de retrocompatibilidade)
  - tests/test_squad_builder.py (novo)
  - tests/test_squad_cards_generator.py (novo)
---

## Objetivo

Dividir o `squad_pipeline.py` atual, que mistura estagios de naturezas distintas, em dois scripts independentes com responsabilidade unica, mantendo o script original como wrapper para retrocompatibilidade.

## Justificativa

O `squad_pipeline.py` atual encadeia em sequencia: validate, instantiate, install_hook, verify (construcao estrutural) e depois extract_reviewer, extract_qa, cards (geracao de cards). Os dois grupos pertencem a agentes distintos (squad-montador e squad-cards) e nao devem ser acoplados num unico ponto de entrada.

## Decomposicao Proposta

### scripts/squad_builder.py

Responsabilidade: construcao fisica da squad.

Estagios: validate -> instantiate -> install_hook -> verify

Entrada: `squad_run.json`

Saida: squad instanciada no disco + `pipeline_report.json` com status de cada estagio.

Interface de linha de comando:
```
python scripts/squad_builder.py --run-file squad_run.json
```

### scripts/squad_cards_generator.py

Responsabilidade: extracao de guardrails e geracao de cards.

Estagios: extract_reviewer -> extract_qa -> cards

Entrada: `squad_run.json` (para localizar o alvo) + catalogos ja no disco.

Saida: `cards_manifest.json` com lista de cards por persona.

Interface de linha de comando:
```
python scripts/squad_cards_generator.py --run-file squad_run.json
```

### scripts/squad_pipeline.py (wrapper)

Continua existindo. Chama `squad_builder.py` e em seguida `squad_cards_generator.py` em sequencia. Nenhum codigo externo que dependa do pipeline antigo quebra. Os agentes novos chamam os scripts individuais diretamente.

## Criterio de Saida

- `squad_builder.py` e `squad_cards_generator.py` existem como entrypoints autonomos com exit codes estritos.
- `squad_pipeline.py` continua funcionando como wrapper e todos os testes E2E existentes continuam verdes.
- Os novos agentes `squad-montador` e `squad-cards` referenciam os scripts corretos.
- O estagio `install_hook` de `squad_builder.py` cumpre o criterio adicional de [SPEC-025](SPEC-025-heranca-resolvedor-hooks.md), reusa `_resolver_hooks_dir_do_alvo` em vez de reimplementar a resolucao de diretorio de hooks do zero.

## Resolucao

Implementado por extracao, nao reescrita. Todo o codigo que ja existia
em `squad_pipeline.py`, resolucao de hooks, execucao de estagio com
relatorio, leitura de `squad_run.json`, parsing de `DOMINIOS.yaml`,
moveu para `scripts/pipeline_common.py` sem alterar uma linha de logica,
so o lugar onde o codigo mora. `squad_builder.py` e
`squad_cards_generator.py` importam dali, cumprindo SPEC-025 por
construcao, nao ha segunda implementacao do resolvedor de hooks em lugar
nenhum do repositorio.

`squad_builder.py` roda validate, instantiate, install_hook, verify, e
so isso. Aceita `--run-file` ou `--config`/`--target` diretos, mesmos
exit codes que `squad_pipeline.py` sempre usou para cada estagio, 2 para
validate, 3 para instantiate, 4 para verify, escreve
`pipeline_report.json` no alvo exatamente como antes.

`squad_cards_generator.py` roda extract_reviewer, extract_qa, cards.
Pre-condicao checada explicitamente, `.squad/code_review/CATALOGO_GUARDRAILS.yaml`
precisa existir no alvo, senao sai com codigo 2 e mensagem apontando
para rodar o `squad-montador` primeiro, EAFP contra squad nunca montada
em vez de estourar exception de arquivo ausente dentro do
`guardrails_extractor.py`. Produz `cards_manifest.json` exclusivamente
dentro do proprio alvo, em `.squad/management/tools/cards_manifest.json`,
ao lado de `cards_reviewer.json` e `cards_qa.json`, BUG-008, nunca mais
uma segunda copia solta na raiz da Fabrica ou no diretorio de quem
invocou o script. Cada card ganha
o campo `dominio`, `code_review` ou `qa`, que a lista mesclada de
`titulo`/`persona`/`prioridade`/`descricao` sozinha nao carregava, util
para quem for separar por persona no board depois.

`squad_pipeline.py` virou wrapper de fato, importa `run_builder` e
`run_cards_generator` das duas funcoes, ambas populam a mesma lista
`report_data` em memoria, e continua dono do estagio de sync, verify_final,
lockfile e cleanup, que nenhum dos dois scripts novos cobre. O relatorio
final gravado no alvo continua tendo todos os estagios que sempre teve,
so a ordem interna de `cards` mudou, agora aparece logo apos
`extract_qa` em vez de perto do fim, nenhum teste dependia de posicao,
so de presenca, entao a mudanca e segura.

Suite completa rodada antes e depois da extracao, 127 testes verdes nos
dois casos, mais 11 testes novos em `tests/test_squad_builder.py` e
`tests/test_squad_cards_generator.py`, cobrindo golden run via
`--config`/`--target` e via `--run-file`, falha de validate, squad nao
instanciada, e os dois testes de regressao de hook exigidos por
SPEC-025, `core.hooksPath` customizado e squad aninhada sem `.git`
proprio, repetidos aqui contra `squad_builder.py` diretamente, nao so
contra `squad_pipeline.py`. Suite total, 138 testes verdes.

Verificado manualmente tambem, `python scripts/squad_builder.py
--run-file squad_run.json`, o comando exato do protocolo de
`agent/squad-montador.agent.md`, agora roda e termina com `[PIPELINE
OK]`, o achado critico da revisao anterior de SPEC-010 esta corrigido.
