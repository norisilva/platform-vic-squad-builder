---
id: SPEC-021
titulo: Ledger simplificado do ecossistema da Fabrica
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 4
arquivos_afetados:
  - ECOSYSTEM_LEDGER.md (novo, raiz do repositorio)
  - scripts/ecosystem_ledger_validator.py (novo)
  - tests/test_ecosystem_ledger_validator.py (novo)
---

## Objetivo

Criar um ledger simplificado do proprio ecossistema da Fabrica, registrando cada entrega significativa (novo agente, novo script, nova spec implementada) com data, responsavel e link para a SPEC. Aplica a propria doutrina de governanca ao projeto que a define.

## Nao Confundir com LEDGER.jsonl do Produto

`ECOSYSTEM_LEDGER.md`, raiz do repositorio `squad-consultor`, e coisa
diferente de `LEDGER.jsonl`, arquivo por squad instanciada em
`.squad/management/`, documentado em `template/.squad/README.md` linha
97 em diante. O de produto registra transito de handoff entre personas
dentro de UMA squad especifica ja rodando. Este aqui registra entregas
do proprio ecossistema Fabrica, entre versoes do produto squad-consultor,
nunca dentro de squad alvo nenhuma. `.agents/rules/fabrica-vs-produto.md`
ja avisa que confundir as duas camadas e erro grave, o nome parecido dos
dois arquivos e risco real de confusao textual, mesmo os conceitos sendo
claros. `agent/*.agent.md` da Fabrica nunca escreve `ECOSYSTEM_LEDGER.md`
como parte do fluxo de montagem de squad, esse arquivo e mantido por
quem opera o repositorio `squad-consultor` em si, fora do escopo de
qualquer agente.

## Formato do Ledger

`ECOSYSTEM_LEDGER.md` na raiz do repositorio:

```
# Ecosystem Ledger

Formato: [data] | [tipo] | [entidade] | [spec_ref] | [descricao]

2026-08-18 | SPEC_CORRIGIDA | SPEC-001 | - | Tokenizer de comentarios corrigido
2026-08-18 | AGENTE_CRIADO  | squad-montador | SPEC-010 | Decomposicao do operador, Fase 1
```

## Validador

`ecosystem_ledger_validator.py`:
- Verifica que cada linha tem os campos obrigatorios.
- Verifica que toda SPEC referenciada como `SPEC_CORRIGIDA` existe como arquivo em `specifications/`.
- Exit code 0 para valido, 1 para invalido.

## Criterio de Saida

- `ECOSYSTEM_LEDGER.md` criado com historico retroativo das SPECs ja corrigidas.
- `ecosystem_ledger_validator.py` valida o ledger com testes de unidade cobrindo linha valida, campo ausente e referencia de SPEC invalida.

## Resolucao

`ECOSYSTEM_LEDGER.md` criado com historico retroativo completo das
SPECs corrigidas ate esta sessao, 001 a 006 e 025 como `SPEC_CORRIGIDA`,
007 como `RISCO_ACEITO`, tipo novo, extensao sensata do vocabulario do
exemplo original, e uma linha por agente/script/skill entregue nas
Fases 1 e 3, `AGENTE_CRIADO`, `AGENTE_RENOMEADO`, `SCRIPT_CRIADO`,
`SKILL_CRIADA`, todos tipos novos seguindo o mesmo padrao do exemplo,
`AGENTE_CRIADO | squad-montador | SPEC-010`. Regra registrada no topo do
proprio arquivo, entrega que cria entidade nomeada ganha o tipo mais
especifico, nunca uma linha `SPEC_CORRIGIDA` redundante alem da linha
especifica.

`scripts/ecosystem_ledger_validator.py` so trata como linha de ledger o
que comeca com data ISO seguida de `|`, todo o resto do arquivo, incluindo
o paragrafo inteiro desta SPEC que reaproveitei no topo do
`ECOSYSTEM_LEDGER.md`, e prosa livre ignorada. Valida os 5 campos, e
verifica toda referencia a `SPEC-NNN`, tanto na coluna entidade quanto
na coluna spec_ref, contra os arquivos reais de `specifications/`.

`tests/test_ecosystem_ledger_validator.py`, 10 testes, incluindo o
ledger real do repositorio validado de ponta a ponta, linha malformada,
referencia a SPEC inexistente em cada uma das duas colunas, data fora do
formato ISO, e os tres testes de contrato via CLI.
