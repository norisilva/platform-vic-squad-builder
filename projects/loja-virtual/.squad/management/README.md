# Operacao das Gates -- Posto do Tech Lead

Esta pasta e o posto de operacao das Quality Gates e a casa do estado vivo da squad.
Ela nao contem regra de processo, contem registro e estado. A regra vigente esta em
`.squad/management/general-rules/QUALITY_GATES.md` e so muda la, com versao incrementada. O modelo de
operacao da squad esta documentado para humanos em `.squad/README.md`.

## O que mora aqui

| Arquivo | Papel |
|---|---|
| `DOMINIOS.yaml` | Fonte unica de propriedade de caminho |
| `LEDGER.jsonl` | Registro vivo de transito entre personas |
| `tools/squad_validator.py` | Validador deterministico do estado |
| `tools/ledger_validator.py` | Blindagem dedicada do ledger, bytes, schema, sequencia e append-only |
| `tools/ledger_expurgo.py` | Expurgo deterministico, move linha fechada antiga para o arquivo morto |
| `LEDGER_ARQUIVO.jsonl` | Arquivo morto do expurgo, nasce na primeira execucao, linhas congeladas |
| `tools/tests/` | Testes do ferramental de gestao |
| `tools/staging_guard.py` | Guarda de staging por dominio, hook de commit-msg |
| `general-rules/PROCESS.md` | Ciclo de vida estrategico e tatico de uma Feature |
| `general-rules/QUALITY_GATES.md` | Matriz de definicao de pronto (DoR/DoD) da Squad |
| `PROTOCOLO_WORKTREES.md` | Abertura, uso e limpeza de worktree em sessao paralela |
| `HANDOFFS.md` | Anexo historico de itens do Ledger |
| `ADR-001-ORGANIZACAO-DOCS.md` | Decisao sobre organizacao da documentacao |
| `ADR-002-ADVISORS-EXTERNOS.md` | Decisao sobre a camada de advisors externos |
| `ADR-003-PERSONAS-DELEGADAS-E-BLINDAGEM-DO-LEDGER.md` | Personas delegadas e blindagem do ledger |
| `ADR-004-EXPURGO-DO-LEDGER-E-FRONTEIRA-GLOBAL.md` | Expurgo do ledger e fronteira com a camada global |
| `BARRAGEM_<issue>_<data>.md` | Registros de barragem, um arquivo por ocorrencia |

## Registro de barragem

Toda barragem entra como um arquivo `BARRAGEM_<issue>_<data>.md` nesta pasta, com os
quatro campos exigidos pela secao 7 do documento normativo. Gate, item do checklist,
evidencia e destino. A barragem tambem gera linha tipo barragem no `LEDGER.jsonl`.

## Fronteira de negocio

O Tech Lead nao edita `ROADMAP.md`, nao abre nem fecha Issue, e nao toca
`.squad/planning/`. Essa fronteira e de negocio e nao tem excecao. O direito de
intervencao tecnica nas demais pastas esta condicionado pela secao correspondente de
`.claude/skills/brad-arch/SKILL.md`, e toda intervencao gera linha tipo intervencao no
ledger e declaracao no corpo do commit.
