# Handoff, analise de bugs do squad-agentic-builder

Prompt pronto pra colar numa sessao nova de Claude Code, mesmo repositorio.
Escrito em 2026-08-20 ao final de uma sessao longa de revisao de codigo.
Cole o bloco "Prompt" abaixo inteiro como primeira mensagem da sessao nova,
ou peca pra ela ler este arquivo primeiro.

Reconstruido em 2026-08-23 depois que o arquivo original, nunca
commitado, sumiu do disco sem rastro de git e sem explicacao. Conteudo
abaixo e identico ao que foi escrito originalmente, recuperado do
contexto desta propria sessao de IA.

## Prompt

Voce esta continuando um trabalho de revisao de bugs no repositorio
squad-agentic-builder. Antes de qualquer coisa, leia este arquivo inteiro,
`BUG_ANALYSIS_HANDOFF.md`, na raiz do repositorio. Ele lista o que ja foi
corrigido numa sessao anterior e o que ainda esta pendente, levantado por
duas rodadas de `/code-review`, dez agentes na primeira rodada e seis na
segunda, sem passar pela fase de verificacao adversarial em nenhuma das
duas. Trate cada item da lista de pendentes como hipotese a confirmar, nao
como fato, leia o codigo de verdade antes de mexer.

Ordem de trabalho sugerida. Primeiro rode `pytest tests/ -q` pra confirmar
o estado atual, deve dar 223 testes verdes. Depois pegue os itens da
Prioridade 1 abaixo, um de cada vez, confirme lendo o arquivo, corrija,
rode a suite de novo. So depois va pra Prioridade 2 e 3. Prioridade 4 e
estilo, mecanico, pode rodar em lote. Prioridade 5 e escopo maior, decisao
separada, nao comece sem confirmar com o usuario.

Aviso importante antes de comecar a editar. Este mesmo repositorio ja
sofreu edicao concorrente destrutiva nesta maquina, uma sessao do Gemini
apagou o projeto de exemplo inteiro `projects/loja-virtual/` e quatro
skills da Fabrica sem avisar, tudo silenciosamente enquanto uma sessao
Claude Code rodava em paralelo. Antes de comecar, rode `git status --short`
e confira se a contagem bate com o que este arquivo descreve. Se tiver
muito mais coisa mudada do que o esperado, ou timestamp de arquivo muito
recente sem voce ter tocado nele, pare e pergunte ao usuario antes de
seguir, nao presuma que e seguro continuar.

**Aviso adicional, 2026-08-23.** Este proprio arquivo, `REVISAO_SESSAO_HUB_SPOKES_HANDOFF.md`
e `REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md` sumiram do disco sem
nenhum rastro de git, nunca tinham sido commitados. Reconstruidos a partir
do contexto de uma sessao de IA que ainda tinha o conteudo em memoria.
Causa raiz nunca identificada. Se isso acontecer de novo, pare e avise o
dono do repositorio antes de qualquer outra acao, nao presuma que e
seguro continuar editando.

## Fatos do repositorio

Branch, `chore/vic-rename`. Commit de checkpoint mais recente, `2effd3c`,
"Checkpoint do rename de produto para squad-agentic-builder e da
refatoracao do template". Todo o trabalho descrito abaixo esta em cima
desse commit, ainda sem commit novo. Suite de teste, `pytest tests/ -q`,
223 testes nesta sessao. Validadores auxiliares uteis,
`python scripts/ecosystem_ledger_validator.py ECOSYSTEM_LEDGER.md --specs-dir specifications`
e `python scripts/phase_gate_validator.py`. Nao commite nada sem o usuario
pedir, ele so autoriza commit explicitamente.

specifications/*.md com status `corrigido` sao registro historico, nao
edite retroativamente, so specifications ainda `planejado` podem ser
ajustadas. ECOSYSTEM_LEDGER.md e append only, nunca edite linha antiga, so
adicione linha nova.

## Ja corrigido nesta sessao, nao repita

1. `scripts/squad_instantiator.py`, `erros_permissao` usado antes de
   existir na funcao, `UnboundLocalError` em qualquer `PermissionError`
   durante a copia. Corrigido, declarado antes do loop.
2. `scripts/squad_instantiator.py`, scan final de token orfao engolia
   erro de leitura em silencio. Corrigido, agora lista arquivo nao
   verificado em vez de aprovar sem checar.
3. `scripts/squad_qa_setup.py`, `RENDERERS` usava a chave curta `k6` mas
   o catalogo real, `template/.squad/qa/CATALOGO_GUARDRAILS_QA.yaml`, usa
   o id canonico `k6_load_test`, guardrail nunca instalava via fluxo
   normal. Corrigido, chave trocada, `skill_dir` separado do id, quatro
   pontos de teste em `tests/test_squad_qa_setup.py` atualizados.
4. `template/.claude/skills/github-issue-sync/SKILL.md`, exemplo
   hardcodava `Bradsilva/ultimate-{{NOME_DO_PROJETO}}-ai` em vez de usar
   `{{GITHUB_REPO_SLUG}}`. Corrigido no template e na copia instanciada
   de `projects/loja-virtual/` com o slug real, `acme/loja-virtual`.
5. `projects/loja-virtual/.squad/management/tools/squad_validator.py`,
   `SKILLS_DE_FERRAMENTA` perdeu `github-issue-sync` durante a exclusao
   do Gemini. Restaurado.
6. `projects/loja-virtual/src/` e `tests/`, pastas vazias que o git nunca
   versiona, sumiram na exclusao e no restore. Recriadas.
7. `projects/loja-virtual/.claude/skills/vic-arch/SKILL.md`, `vic-dev`,
   `vic-pm` e `.squad/README.md` citavam `.squad/DOMINIOS.yaml`, caminho
   que nao existe, real e `.squad/management/DOMINIOS.yaml`. Drift antigo,
   corrigido nos quatro lugares.

## Pendente, Prioridade 1, correcao ou crash reproduzivel

- `template/.claude/skills/vic-biz/scripts/render_bpmn_mermaid.py`, `_no_mermaid`
  insere `passo["id"]` cru na sintaxe Mermaid sem escapar. `RE_ID_VALIDO`
  em `processo_parser.py` so proibe espaco, entao um id tipo `a[1]` passa
  na validacao e quebra a sintaxe do no gerado. Mesma falta de escape em
  `_arestas_mermaid`, id com `|` quebra a aresta.
- Mesmo arquivo, `raia` com valor literal `end` colide com a palavra
  reservada do Mermaid que fecha bloco `subgraph`, `RE_RAIA_VALIDA` no
  parser permite esse valor.
- `template/.claude/skills/vic-biz/scripts/processo_parser.py`, grava
  `processo.json` e `processo.md` antes de importar `render_bpmn_mermaid`,
  import ou chamada sem tratamento, falha ali deixa artefato parcial no
  disco, contradiz o proprio docstring do modulo.
- `render_bpmn_mermaid.py`, `json.loads(texto)` sem try/except, script e
  documentado pra rodar standalone, `processo.json` corrompido ou
  incompleto gera traceback cru em vez de `[ERRO]`.
- `template/.claude/skills/vic-biz/scripts/brd_parser.py`, guarda de
  colisao de slug so trata `json.JSONDecodeError`, `brd.json` existente
  mas nao sendo objeto, por exemplo uma lista, quebra com
  `AttributeError` cru.
- `template/.squad/management/tools/board_sync.py`, `generate_jira_script`
  monta heredoc de shell terminado por delimitador literal tipo `EOF_B{i}`,
  card com titulo ou descricao contendo uma linha igual ao delimitador
  fecha o heredoc cedo e o resto vira comando de shell executavel de
  verdade. Comentario do proprio codigo diz que evita injecao, nao evita.
- `projects/loja-virtual/.squad/management/tools/staging_guard.py`,
  achado de forma independente tres vezes em duas rodadas de revisao,
  falta a funcao `caminhos_relativos_a_squad` que `template/` tem desde
  SPEC-004. loja-virtual nao tem `.git` proprio, entao `git diff --cached`
  devolve caminho com prefixo `projects/loja-virtual/`, nunca bate com
  `DOMINIOS.yaml`, bloqueia todo commit nesse projeto.
- `scripts/phase_gate_validator.py`, `status_da_spec` so olha
  `specifications/` direto, nunca `specifications/historico/`.
  `scripts/specs_expurgo.py` ja pode arquivar SPECs antigas hoje,
  `JANELA_SPECS=10` com 29 specs ativas, qualquer SPEC corrigida numerada
  ate 19 ja e elegivel. No dia que rodar o expurgo, os gates que dependem
  dela quebram.
- `scripts/ecosystem_ledger_validator.py`, `_specs_existentes` tem o
  mesmo ponto cego de `historico/`, referencia a SPEC arquivada vira
  falso `nao existe`.
- Mesmo arquivo, `parse_ledger` faz `linha.split("|")` ingenuo, descricao
  com pipe literal quebra a contagem de campos esperada.
- `scripts/specs_readme_gerador.py`, `FASE_NOMES` nao tem entrada pra
  fase 5, mas SPEC-029 ja usa `fase: 5` e o README ja tem o titulo certo
  escrito a mao. Rodar o gerador agora sobrescreveria com um titulo
  generico.
- `scripts/specs_lookup.py` parece nunca ser chamado por ninguem, apesar
  do proprio docstring dizer que `phase_gate_validator.py` e
  `ecosystem_ledger_validator.py` deveriam usa-lo em vez da logica
  duplicada e mais fraca que tem hoje.
- `evals/runner/verifiers.py`, V7 chama `python` no lugar de
  `sys.executable` pra rodar `squad_validator.py`. Todo cenario em
  `evals/scenarios/*.yaml` marca V7 como `xfail`, isso pode explicar por
  que, o verificador pode nunca ter rodado de verdade em ambiente sem
  `python` solto no PATH.
- `evals/runner/hooks.py`, o guard de perimetro do PreToolUse so olha
  Write/Edit, nunca comando Bash que escreve arquivo via redirecionamento
  de shell, furo real no que V5_perimetro deveria pegar.
- Mesmo arquivo, checagem de pasta fundacao e case sensitive, Windows e
  case insensitive no sistema de arquivo, `Template\x.md` passa direto.
- Mesmo arquivo, checagem de `.tmp` e substring, nao extensao, um nome
  tipo `squad_config.tmp_final.json` passa como se fosse temporario.
- Mesmo arquivo, regex de comando proibido sem `re.IGNORECASE`,
  `Git Commit` maiusculo passa pelo bloqueio.

## Pendente, Prioridade 2, robustez, excecao generica escondendo falha

`scripts/squad_builder.py` linha 59 nao passa `exigir_board=False` pra
`carregar_run_file`, inconsistente com `squad_cards_generator.py` que
passa, `squad_run.json` com board fora do enum trava mesmo sem
squad_builder usar esse campo. `scripts/squad_pipeline.py` em torno da
linha 100 exige `github_repo_slug` mesmo quando o board e jira, que nunca
usa esse valor. `template/.squad/management/tools/staging_guard.py` nao
trata `UnicodeDecodeError`/`OSError` no load do DOMINIOS.yaml como os
scripts irmaos tratam, nao reconfigura stdout pra cp1252 do Windows como
os irmaos fazem, `_git()` nao trata `FileNotFoundError` nem usa timeout.
`template/.squad/management/tools/ledger_expurgo.py`, janela TOCTOU real
entre checar e escrever o ledger, escrita concorrente pode ser
descartada em silencio. `template/.squad/management/tools/squad_validator.py`,
`linhas_fora_de_fence` quebra permanentemente se um markdown tiver
numero impar de cercas de codigo, resto do arquivo para de ser checado
sem aviso. `evals/run_matrix.py`, construcao do `JudgeLLM` sem
try/except, excecao ali descarta transcript e custo ja gasto sem gravar
nada. `evals/runner/report.py` linha 47, except generico descarta
`run_result.json` corrompido sem log. `evals/runner/judge.py`, excecao
da API do juiz vira reprovacao dos quatro criterios em vez de resultado
inconclusivo, contamina taxa de aprovacao com ruido de infraestrutura.
`evals/runner/hooks.py`, `custo_real if self.custo_real else estimado`
trata custo real zero igual a "nunca reportado", pode inflar custo
estimado sempre que o custo real de verdade for zero.

## Pendente, Prioridade 3, duplicacao e codigo morto

`PERSONAS_DELEGADAS` em `squad_validator.py` continua hardcoded em vez de
vir de um marcador tipo `delegada: true` por persona em `DOMINIOS.yaml`,
proximo rename de persona exige editar codigo nos dois lugares de novo.
Tres copias quase identicas de carregar YAML com diagnostico,
`staging_guard.py`, `squad_validator.py`, `ledger_validator.py`.
`tipo_projeto` duplicado em `qa_context_validator.py`,
`intake_parser.py` e `squad_config_validator.py`. `CHAVES_INJETADAS` e
`CHAVES_LIVRES` duplicadas entre `intake_parser.py` e
`squad_config_validator.py`. `get_required_keys` em
`squad_config_validator.py` morta, `main()` reimplementa a mesma logica
inline. `guardrail_render_common.py`, `contexto = defaults | carregar_contexto(...)`
deixa um `null` de JSON sobrescrever default sensato em silencio,
contradiz o proprio docstring do modulo, e o mesmo padrao falho foi
reimplementado tres vezes, `render_nomenclatura.py`, `render_spotbugs.py`
e dentro do proprio `executar_cli_classe_java`. `render_nomenclatura.py`
e `render_spotbugs.py` tambem gravam o primeiro artefato antes de
confirmar que o segundo vai dar certo, saida parcial no disco se o
segundo falhar. `brd_parser.py` e `processo_parser.py` compartilham
quatro funcoes auxiliares byte a byte identicas, e escapam pipe de jeito
diferente entre si, entidade HTML num arquivo, barra invertida no outro.
`processo_parser.py`, `_remover_blocos` nunca e chamada. `squad_qa_setup.py`
e `squad_reviewer_setup.py` quase copia colada linha a linha.

## Pendente, Prioridade 4, estilo contra o CLAUDE.md global do usuario

`SQUAD_FOUNDATION_TASKS.md` inteiro, emoji em varias linhas, acento em
portugues em quase todo paragrafo, travessao e parenteses no titulo e em
pelo menos um subtitulo. `ROADMAP.md`, acento em portugues. Comentario em
ingles solto em `evals/runner/verifiers.py`, `board_sync.py` e
`guardrails_extractor.py`, resto do arquivo em portugues. Parenteses em
texto gerado ou impresso pro usuario em varios lugares,
`board_sync.py`, `guardrails_extractor.py`, `specs_expurgo.py`,
`specs_readme_gerador.py`, `boundaries_lint.py`,
`squad_reviewer_setup.py`, `evals/runner/judge.py` nas descricoes de
criterio, `evals/runner/report.py` no texto gerado do relatorio.
`template/.claude/skills/vic-biz/templates/PROCESSO_FORM_TEMPLATE.md`
linha com `(BRE)`. O formato `PENDENTE: campo (motivo)`, usado trinta e
tres vezes entre `brd_parser.py` e `processo_parser.py`, mistura dois
pontos e parenteses, mas esta preso em asserts exatos de teste, tratar
como decisao separada, nao como corrigir e trocar direto.

## Pendente, Prioridade 5, escopo maior, nao comece sem confirmar

`template/.squad/management/tools/squad_validator.py` perdeu seis
invariantes que o antigo `validar-squad.py`, de antes da migracao pra
`template/`, checava, advisors sempre `advisory-readonly` e nunca dono ou
handoff, kill switch de fixture hostil, acoplamento por capability nunca
por nome, `disable-model-invocation: true` obrigatorio em todo agente
isolado, arquivo unico de transito no ledger, nenhum caminho de perfil de
usuario tipo `C:\Users\...` em regra viva. Isso e reconstruir seis
checagens novas, nao um ajuste pontual, confirme com o usuario antes de
comecar.

## O que NAO fazer

Nao edite `specifications/*.md` com status `corrigido`. Nao edite linha
antiga do `ECOSYSTEM_LEDGER.md`. Nao presuma que um achado da lista acima
e verdade sem ler o codigo primeiro, nenhum passou por verificacao
adversarial. Nao comece a Prioridade 5 sem autorizacao explicita. Nao
commite sem o usuario pedir.
