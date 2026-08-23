---
id: SPEC-035
titulo: Extensao de schema, DOMINIOS.yaml e LEDGER.jsonl ganham dimensao de servico
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-035-schema-dominios-ledger-servico.md (este arquivo)
  - template/.squad/management/DOMINIOS.yaml (schema a estender, quando fechado)
  - template/.squad/management/LEDGER.jsonl (schema a estender, quando fechado)
  - template/.squad/management/tools/staging_guard.py (dono real da regra de prefixo mais longo vence, ver correcao de rumo abaixo)
  - template/.squad/management/tools/squad_validator.py (checagem estrutural, le DOMINIOS.yaml, ver SPEC-040)
---

## Objetivo

Especificar a extensao de schema que faz `DOMINIOS.yaml` e `LEDGER.jsonl`
reconhecerem que um caminho pode pertencer a um spoke especifico, nao so
a raiz do proprio repositorio. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) pro modelo de
pasta e de [SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md) pro nome
do campo, `servico`.

## Extensao proposta, DOMINIOS.yaml

Hoje cada entrada de dominio tem `caminho` e `dono`, opcionalmente
`codonos`. Proposta, `caminho` passa a aceitar prefixo de servico quando o
dominio pertence a um spoke, por exemplo

```yaml
dominios:
  - caminho: servico-pagamento/src/
    dono: vic-dev
  - caminho: servico-pagamento/tests/
    dono: vic-qa
    codonos: [vic-dev]
  - caminho: .squad/management/
    dono: vic-arch
```

A regra de prefixo mais longo vence continua identica, agora comparando a
string inteira incluindo o prefixo de servico quando presente. Squad num
repositorio so continua sem prefixo, nenhuma entrada existente precisa
mudar, retrocompativel por construcao.

Correcao de rumo, achada em auditoria contra o codigo real, a primeira
versao desta SPEC atribuia essa regra a funcao `checar_dominios` de
`squad_validator.py`. Errado, `checar_dominios` so faz checagem
estrutural, dono existe no roster, caminho existe no disco, `codonos`
validos, nunca compara prefixo. A regra de prefixo mais longo vence de
verdade mora em `template/.squad/management/tools/staging_guard.py`,
funcoes `carregar_regras`, que ordena por tamanho de prefixo, e
`donos_do_caminho`, que aplica a ordenacao pra decidir dono. Qualquer
extensao desta SPEC pra reconhecer servico precisa mexer em
`staging_guard.py`, nao em `squad_validator.py`, que continua so com
checagem estrutural, agora tambem estendida pra reconhecer o campo novo,
ver [SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md).

Nao decidido ainda, se `servico` vira campo estruturado separado,
`servico: servico-pagamento` mais `caminho: src/`, ou se continua
embutido na propria string de `caminho`. A tabela de vocabulario, ver
SPEC-033, nao define isso, fica pra esta SPEC decidir.

## Extensao proposta, LEDGER.jsonl

Campo `caminhos`, ja existente, array de string, aceita o mesmo prefixo de
servico nas entradas, sem mudanca estrutural no formato da linha JSON.
Nenhum campo novo necessario se a decisao acima for manter o prefixo
embutido na string.

## Decisao em aberto dentro desta SPEC

- Campo `servico` estruturado versus prefixo embutido na string de
  caminho, ainda nao escolhido, afeta diretamente a complexidade de
  `checar_dominios` em `squad_validator.py`.
- Se `metadata.github_repo_slug`, ja existente em `DOMINIOS.yaml`, vira
  lista de slugs, um por spoke registrado, ou se cada spoke ganha o
  proprio bloco de metadata.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `DOMINIOS.yaml`,
  `LEDGER.jsonl` nem em `squad_validator.py`.
- Nao decide quem escreve essas entradas nem quando, isso e SPEC-038.

## Criterio de Saida

- Decisao entre campo estruturado e prefixo embutido fechada.
- Decisao se `metadata.github_repo_slug` vira lista de slugs ou cada
  spoke ganha bloco proprio de metadata, fechada.
- Exemplo completo de `DOMINIOS.yaml` de squad hub e spokes escrito e
  revisado pelo usuario.
- Exemplo completo de linha de `LEDGER.jsonl` tocando um spoke escrito e
  revisado pelo usuario.
- Teste descrito, nao implementado, cobrindo a regra de prefixo mais
  longo vence com servico envolvido, contra `staging_guard.py`, nao
  contra `squad_validator.py`.
