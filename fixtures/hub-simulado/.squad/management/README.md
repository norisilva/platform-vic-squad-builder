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

## Checagens de tools/squad_validator.py

`tools/squad_validator.py` e um auditor completamente separado da skill
`squad-validation` (`skills/squad-validation/scripts/validar-squad.py`).
Os dois nunca compartilham tabela nem dict de checagens. Este validador
roda dentro de toda squad ja instanciada, acionado a cada commit pelo
hook de pre-commit, audita as onze checagens abaixo. A skill
`squad-validation` roda so quando alguem a invoca manualmente de fora,
com o proprio script de oito checagens mecanicas mais o gabarito manual
de seis invariantes, I1 a I6, dois numeros distintos, nao um so,
documentados em `skills/squad-validation/SKILL.md`, nunca aqui.

| Chave em `CHECAGENS` | O que verifica | Linha reportada |
|---|---|---|
| `pontos` | Todo caminho citado entre crases num arquivo vivo existe no disco | Real, numero da linha citando o caminho |
| `ledger` | Delegada a `ledger_validator.py`, bytes, schema, sequencia e HEAD de `LEDGER.jsonl` | Real na maioria das falhas, numero da linha real do JSON invalido, do campo ausente, do tipo errado. So fixa em 1 pra BOM no inicio do arquivo e pras checagens de sequencia contra HEAD, que nao apontam pra uma linha unica |
| `dominios` | Estrutura de `DOMINIOS.yaml`, caminho e dono validos, `metadata.topologia` quando presente precisa ser `hub` ou `unico` | Fixa em 1 |
| `personas` | Quatro sub-checagens, persona do roster sem skill correspondente, skill em disco sem persona no roster, skill sem `SKILL.md`, persona delegada sem agente executor em `.claude/agents/` | Fixa em 1 |
| `identidade` | Artefatos `TD_`, `ADR-` e `BARRAGEM_` carregam linha `Autor:` e `ID:` | Fixa em 1 |
| `corrupcao` | Prefixo numerico de corrupcao, tipo `12: texto`, dentro de arquivo vivo | Real, numero da linha corrompida |
| `bom` | Arquivo vivo comeca com BOM UTF-8 | Fixa em 1 |
| `ascii` | Caractere fora de ASCII dentro de arquivo vivo | Real, numero da linha com o caractere |
| `spokes-orfaos` | SPEC-040. Squad hub, spoke encontrado no disco sem entrada correspondente em `DOMINIOS.yaml` | Fixa em 1 |
| `spokes-gitignore` | SPEC-040. Squad hub, spoke no disco sem linha correspondente em `.gitignore`, comparacao por token inteiro apos strip, nunca substring | Fixa em 1 |
| `spokes-git` | SPEC-040. Squad hub, pasta de dominio no lugar do spoke sem `.git` proprio | Fixa em 1 |

Correcao de rumo, achada em code review externo desta mesma tabela. A
primeira versao afirmava que `ledger` reporta linha fixa em 1 sempre,
falso, reproduzido contra ledger sintetico com JSON invalido na linha
2, saida real citou `LEDGER.jsonl:2`, confirmado lendo
`ledger_validator.py`, so BOM e as checagens de sequencia contra HEAD
usam linha fixa, o resto usa o numero real da linha que a funcao
`_falha` recebe. A primeira versao tambem fundia "oito invariantes I1 a
I6" num numero so, quando `skills/squad-validation/SKILL.md` linha 4 e
5 deixa explicito que sao dois numeros distintos, oito checagens
mecanicas do script mais seis invariantes do gabarito manual, I1 a I6 e
faixa de seis itens, nao oito. E a linha `personas` so descrevia duas
das quatro sub-checagens reais de `checar_personas`, faltavam skill sem
`SKILL.md` e persona delegada sem agente executor, as duas confirmadas
lendo o codigo real.

As tres ultimas checagens comecam com retorno antecipado se
`contexto.topologia` nao for `"hub"`, nunca rodam nem geram falha em
squad de repositorio unico, incluindo `projects/loja-virtual`.

## Registro de barragem

Toda barragem entra como um arquivo `BARRAGEM_<issue>_<data>.md` nesta pasta, com os
quatro campos exigidos pela secao 7 do documento normativo. Gate, item do checklist,
evidencia e destino. A barragem tambem gera linha tipo barragem no `LEDGER.jsonl`.

## Fronteira de negocio

O Tech Lead nao edita `ROADMAP.md`, nao abre nem fecha Issue, e nao toca
`.squad/planning/`. Essa fronteira e de negocio e nao tem excecao. O direito de
intervencao tecnica nas demais pastas esta condicionado pela secao correspondente de
`.claude/skills/vic-arch/SKILL.md`, e toda intervencao gera linha tipo intervencao no
ledger e declaracao no corpo do commit.
