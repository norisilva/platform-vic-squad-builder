---
id: SPEC-025
titulo: squad_builder.py precisa herdar o resolvedor de hooks corrigido de squad_pipeline.py
severidade: alto
status: corrigido
descoberto_em: 2026-08-19
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - specifications/SPEC-012-decomposicao-pipeline.md (criterio de saida adicional)
  - scripts/squad_builder.py (novo)
  - scripts/pipeline_common.py (novo, modulo compartilhado)
---

## Objetivo

Amarrar explicitamente, como criterio de aceite obrigatorio de SPEC-012,
que o estagio `install_hook` de `scripts/squad_builder.py`, quando for
escrito, reusa a implementacao existente de `_resolver_hooks_dir_do_alvo`
e `instalar_hooks_git`, ambas hoje em `scripts/squad_pipeline.py` linhas
38 a 120, em vez de reimplementar o estagio do zero.

## Justificativa

`_resolver_hooks_dir_do_alvo`, `scripts/squad_pipeline.py` linhas 38 a
71, nao e implementacao trivial. Ela existe por causa de dois bugs reais
achados na revisao de SPEC-004, documentados na propria secao "Revisao
da correcao" daquele arquivo.

Primeiro bug, `instalar_hooks_git` gravava sempre em
`target_dir/.git/hooks`, assumindo caminho fixo. Empresa que centraliza
hooks via `git config core.hooksPath`, publico declarado deste produto,
tinha o hook gravado num lugar que o git dela nunca olha, sucesso falso
reportado.

Segundo bug, tentativa ingenua de corrigir o primeiro so confiando em
`git rev-parse --git-path hooks` sem checagem adicional. Quando a squad
esta aninhada sem `.git` proprio dentro de um monorepo maior, esse
comando resolve contra o repositorio de fora, escrevendo hook no
repositorio inteiro, nao so na squad, hijack de hook de projetos
vizinhos sem relacao nenhuma com a squad.

`_resolver_hooks_dir_do_alvo` resolve os dois casos ao mesmo tempo,
confirmando via `git rev-parse --show-toplevel` que o alvo E a propria
raiz do repositorio antes de perguntar o caminho real do hook. A
propriedade de seguranca, nunca escrever fora da arvore da squad, tem
teste de regressao dedicado,
`test_install_hook_nao_escreve_no_repo_de_fora_quando_squad_aninhada_sem_git_proprio`,
citado em SPEC-004.

Nem SPEC-010 nem SPEC-012 mencionam essa funcao, `core.hooksPath` ou o
cenario de squad aninhada em lugar nenhum do texto. Quem escrever
`scripts/squad_builder.py` sem ler SPEC-004 primeiro tem risco real de
reimplementar `install_hook` assumindo `.git/hooks` fixo outra vez,
reintroduzindo os dois bugs ja corrigidos e testados.

## Contrato Adicional

- `scripts/squad_builder.py`, no estagio `install_hook`, chama a mesma
  logica de `_resolver_hooks_dir_do_alvo` e `instalar_hooks_git`, seja
  por importacao direta de `squad_pipeline.py` ou por extracao para um
  modulo compartilhado, por exemplo `scripts/_hooks_installer.py`. Nao
  reescrever a resolucao de diretorio do zero.
- Toda a suite de testes de hook hoje em `tests/test_pipeline_e2e.py`
  relacionada a `install_hook`, incluindo os dois testes de
  `core.hooksPath` e squad aninhada, precisa ter equivalente cobrindo
  `squad_builder.py` depois da extracao, nao so `squad_pipeline.py`.

## Criterio de Saida

- SPEC-012, quando implementada, cita esta SPEC-025 no proprio texto
  como pre-requisito de implementacao do estagio `install_hook`.
- `scripts/squad_builder.py` nao duplica a resolucao de diretorio de
  hooks, reusa a implementacao existente.
- Teste de regressao equivalente ao de squad aninhada sem `.git` proprio
  passa contra `squad_builder.py`, nao so contra `squad_pipeline.py`.

## Resolucao

Rota do modulo compartilhado, `scripts/pipeline_common.py`, carrega
`_resolver_hooks_dir_do_alvo` e `instalar_hooks_git` como unica copia no
repositorio. `squad_builder.py`, `squad_cards_generator.py` e
`squad_pipeline.py` importam dali, nenhum dos tres tem copia propria da
resolucao de diretorio.

Os dois testes de regressao pedidos no Contrato Adicional existem em
`tests/test_squad_builder.py`,
`test_builder_install_hook_respeita_core_hookspath_configurado` e
`test_builder_install_hook_nao_escreve_no_repo_de_fora_quando_squad_aninhada_sem_git_proprio`,
espelhando os dois equivalentes de `test_pipeline_e2e.py` linha por
linha, rodando contra `squad_builder.py` diretamente. Os dois passam.
Verificado tambem manualmente, `git config core.hooksPath` customizado
contra um alvo construido so com `squad_builder.py`, hook aparece no
caminho customizado, nao em `.git/hooks`. Detalhe completo da
implementacao em [SPEC-012](SPEC-012-decomposicao-pipeline.md).
