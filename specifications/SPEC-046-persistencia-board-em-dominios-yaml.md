---
id: SPEC-046
titulo: Campo board escolhido na entrevista nunca persistia dentro da squad instanciada
severidade: alto
status: corrigido
descoberto_em: 2026-08-22
fase: 7
arquivos_afetados:
  - scripts/squad_config_constants.py (corrigido, BOARDS_VALIDOS novo, {{BOARD}} em CHAVES_INJETADAS)
  - scripts/contract.json (corrigido, {{BOARD}} em required_vars)
  - skills/squad-setup/SKILL.md (corrigido, {{BOARD}} no dicionario de variaveis)
  - scripts/intake_parser.py (corrigido, board grava em squad_config.json, nao so em squad_run.json)
  - scripts/squad_config_validator.py (corrigido, validacao de valor de BOARD)
  - scripts/pipeline_common.py (corrigido, dedup do enum de board via BOARDS_VALIDOS)
  - scripts/squad_pipeline.py (corrigido, dedup do enum de board via BOARDS_VALIDOS)
  - template/.squad/management/DOMINIOS.yaml (corrigido, metadata.board novo)
  - template/ROADMAP.md (corrigido, exemplo de board deixa de ser gh hardcoded)
  - template/.claude/skills/vic-pm/SKILL.md (corrigido, Anti-Impulso e Fluxo de trabalho)
  - tests/test_board_persistencia.py (novo)
  - tests/test_intake_parser.py, tests/test_squad_builder.py, tests/test_squad_cards_generator.py, tests/test_squad_qa_setup.py, tests/test_squad_reviewer_setup.py, tests/test_vic_biz_brd_parser.py, tests/test_vic_biz_processo_parser.py, tests/test_vic_biz_render_bpmn_mermaid.py, tests/test_pipeline_e2e.py (corrigidos, get_config_data ganha {{BOARD}})
---

## Objetivo

Corrigir o bug de referencia do discovery de Fase 7, registrado em
[DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md](historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md)
antes desta SPEC existir. O campo `board`, github, jira ou none, e
escolhido durante a entrevista, mas nunca sobrevivia a instanciacao.
`squad_run.json` carregava o valor uma vez, `squad_pipeline.py` o
consumia para disparar `board_sync.py` no fim da montagem, e o valor
desaparecia. Nenhum arquivo dentro da squad ja montada guardava essa
escolha. Uma persona rodando depois, `vic-pm`, nao tinha como descobrir
se aquela squad usa GitHub ou Jira sem doutrina hardcoded no proprio
`SKILL.md`.

## Achado, verificado por mim mesmo

`scripts/pipeline_common.py`, funcao `carregar_run_file`, comentario
original ja documentava o problema, "`squad_builder.py` e
`squad_cards_generator.py` nunca usam o campo board, so
`squad_pipeline.py` usa de verdade". `template/.squad/management/DOMINIOS.yaml`,
bloco `metadata`, tinha `tipo_projeto` e `github_repo_slug`, nenhum
campo de board, confirmado lendo o arquivo real antes da correcao.
`scripts/contract.json`, `required_vars`, 20 chaves, nenhuma `{{BOARD}}`.
`template/.claude/skills/vic-pm/SKILL.md` mandava rodar `gh issue list`
em duas regras diferentes, Anti-Impulso e passo 1 do Fluxo de trabalho,
sem condicional nenhuma, mesmo squad com board Jira ou nenhum board.

Confirmado que `{{TIPO_PROJETO}}` e `{{GITHUB_REPO_SLUG}}`, ao contrario
do que a description de `vic-dev/SKILL.md` fazia temer durante o
discovery, ja sao `required_vars` reais desde antes desta SPEC e ja
sobrevivem corretamente em `metadata` para qualquer squad instanciada
pelo caminho canonico, `squad_instantiator.py` contra `template/`. O
problema achado para esses dois campos durante o discovery de Fase 7 nao
era lacuna estrutural nova, era `projects/loja-virtual` ter sido
instanciada por um caminho antigo que nunca escrevia esse bloco, ver
[SPEC-045](SPEC-045-loja-virtual-artefato-regenerado.md).

## Correcao aplicada

`{{BOARD}}` passa a ser a 21a chave de `contract.json`, entra em
`CHAVES_INJETADAS` junto das outras cinco chaves que a entrevista
preenche, e `intake_parser.py` grava `defaults["{{BOARD}}"] = dados["board"]`
antes de escrever `squad_config.json`, alem de continuar gravando o
mesmo valor em `squad_run.json` como sempre fez.
`template/.squad/management/DOMINIOS.yaml` ganha `metadata.board:
"{{BOARD}}"`, substituido pelo `squad_instantiator.py` na instanciacao
normal, mesmo mecanismo que ja preenche `tipo_projeto` e
`github_repo_slug`. `squad_config_validator.py` ganha checagem de valor
para `{{BOARD}}`, mesmo padrao que ja existia para `{{TIPO_PROJETO}}`.
`BOARDS_VALIDOS = ["github", "jira", "none"]` centraliza em
`squad_config_constants.py` o enum que `intake_parser.py`,
`pipeline_common.py` e `squad_pipeline.py` cada um reimplementava com a
propria copia da lista antes desta correcao.

`template/ROADMAP.md` e `template/.claude/skills/vic-pm/SKILL.md`
deixam de hardcodar `gh issue list` como unico caminho, passam a
consultar `metadata.board` e ramificar.

## Correcao de rumo durante a propria implementacao, achada pelo dono do repositorio

A primeira versao da correcao em `vic-pm/SKILL.md` tratava o ramo Jira
como equivalente ao ramo GitHub, "Board jira, consulte o board na
organizacao", ramificando so no texto sem checar a mecanica real por
tras. `docs/guia-do-usuario.html`, FAQ "E se eu uso Jira em vez de
GitHub Issues", documenta uma assimetria de confianca deliberada,
verificada contra `template/.squad/management/tools/board_sync.py`
linha a linha nesta correcao. Board github, `board_sync.py --provider
github` chama `gh` CLI direto dentro do proprio processo, autenticacao
da maquina, sem credencial nova. Board jira, `generate_jira_script`
nunca chama a API do Jira, so escreve `jira_sync.sh` em disco, e o
proprio humano roda esse script no ambiente dele com `JIRA_API_TOKEN`,
`JIRA_URL` e `JIRA_USER` exportados. A sessao de IA nunca tem
credencial nem API do Jira, por desenho, nem para leitura nem para
escrita. `skills/squad-jira-sync/SKILL.md`, a skill irma da camada
antiga, confirma o mesmo limite, "Entregue os comandos printados pelo
script ao usuario ou execute-os (se o jira-cli estiver configurado e o
usuario autorizar)", nunca presume acesso direto.

Corrigido, `vic-pm/SKILL.md` agora distingue os dois ramos
explicitamente. Board github, a persona roda `gh issue list` e pode
usar `github-issue-sync` sob a propria autoridade para criar Issue, os
dois caminhos usam a mesma autenticacao `gh` da maquina. Board jira, a
persona nunca consulta nem grava sozinha, sempre pergunta ao humano o
estado atual e sempre instrui o humano a rodar `board_sync.py
--provider jira` e depois `jira_sync.sh` por conta propria.
`template/ROADMAP.md` recebeu a mesma correcao.

## Decisao nao tomada nesta SPEC

Persistir o resultado real do `squad_qa_setup.py`, quais guardrails de
QA foram pedidos, instalados ou ignorados, dentro da squad instanciada
e o mesmo padrao estrutural, achado durante o mesmo discovery de Fase 7
investigando `vic-qa/SKILL.md`. `qa_report.json` hoje so existe na raiz
da Fabrica durante a montagem, nunca copiado para dentro de
`.squad/qa/` do alvo. Fica fora do escopo desta SPEC por ser um fluxo
de dados diferente, catalogo de QA versus escolha de board, decisao de
onde gravar, `.squad/qa/setup-report/` ou linha de ledger, fica para
quando alguem priorizar esse item especifico. Registrado aqui para nao
se perder.

## Coordenacao com Fase 6, hub e spokes

[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md), ainda
`planejado`, ja reserva `metadata.github_project_number` no mesmo bloco
`metadata` de `DOMINIOS.yaml` para o caminho multi repositorio, e cita
explicitamente que board Jira "ja e deliberadamente indireto, gera
`jira_sync.sh` que o humano roda com o proprio token, nunca chama API
direto", mesma leitura da assimetria de confianca que esta SPEC
confirmou e aplicou a `vic-pm/SKILL.md`. `metadata.board`, campo desta
SPEC, e `metadata.github_project_number`, campo daquela, sao aditivos e
nao colidem. Quem implementar SPEC-039 deve escrever
`github_project_number` no mesmo bloco `metadata` que ja carrega
`board` a partir desta correcao.

## Criterio de Saida

- `tests/test_board_persistencia.py`, cinco testes novos, prova a
  cadeia completa, entrevista, `squad_config.json`, instanciacao,
  `DOMINIOS.yaml` real dentro do alvo, mais rejeicao de board ausente
  ou invalido pelo validador.
- Oito arquivos de teste com `get_config_data()` duplicado corrigidos
  para incluir `{{BOARD}}`, sem alterar a duplicacao em si, fora do
  escopo desta SPEC.
- `pytest tests/ -q`, 242 testes, toda verde, confirmado por mim mesmo
  apos a correcao completa.
- `vic-pm/SKILL.md` e `template/ROADMAP.md` nao hardcodam mais `gh
  issue list` como unico caminho, e distinguem corretamente a
  assimetria de confianca real entre github e jira.
- Persistencia de resultado do setup de QA registrada como decisao
  nao tomada, nao esquecida.
