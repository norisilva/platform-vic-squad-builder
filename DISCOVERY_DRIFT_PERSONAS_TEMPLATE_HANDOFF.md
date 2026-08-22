# Handoff, discovery faseado de drift entre skills/agentes do template e o codigo real

Segunda versao, 2026-08-22, sobrescrita apos fechar a Fase A mais a
"Tarefa adicional". Primeira versao no historico do git deste arquivo,
nao apagada, so substituida como o metodo pede. Esta sessao roda em
paralelo a outra sessao que continua o trabalho da Fase 6, hub e
spokes, em `specifications/`. As duas mexem no mesmo repositorio ao
mesmo tempo, ver "Coordenacao com sessao paralela" no fim deste
arquivo antes de commitar qualquer coisa.

## O que esta fase encontrou e corrigiu

### Tarefa adicional, loja-virtual, fechada

[SPEC-045](specifications/SPEC-045-loja-virtual-artefato-regenerado.md).
`projects/loja-virtual` era squad instanciada uma vez, ha mais de um
ano, mantida a mao desde entao, causa raiz confirmada de boa parte do
drift achado na Fase A abaixo. Decidido, continua existindo como pasta
versionada no git, SPEC-034 e SPEC-041 da Fase 6 ja a citam como
fixture viva, mas passa a ser artefato gerado. Fonte unica nova,
`fixtures/loja-virtual/squad_config.source.json`. Regenerar depois de
mudanca legitima em `template/` e um comando so,

```bash
python scripts/squad_builder.py --config fixtures/loja-virtual/squad_config.source.json --target projects/loja-virtual
```

Guarda de desvio permanente em `tests/test_loja_virtual_atualizada.py`,
roda em todo `pytest tests/ -q`, compara byte a byte contra um build
fresco do template atual, falha alto se alguem voltar a editar a mao
ou esquecer de regenerar. Regeneracao real ja aplicada nesta sessao, 26
arquivos atualizados, 24 arquivos novos que o template ganhou desde a
instanciacao original, incluindo a persona `vic-biz` inteira, Fase 5,
que loja-virtual nunca tinha. Nenhum conteudo real perdido,
`LEDGER.jsonl` tinha uma linha so e `src/`/`tests/` so `.gitkeep` antes
de comecar.

### SPEC-046, o bug de referencia, board nunca persistia

[SPEC-046](specifications/SPEC-046-persistencia-board-em-dominios-yaml.md).
Board github, jira ou none, escolhido na entrevista, nunca sobrevivia a
instanciacao, `squad_run.json` carregava uma vez e descartava.
Corrigido, `{{BOARD}}` e a 21a chave obrigatoria de `squad_config.json`,
`metadata.board` agora existe de verdade em `DOMINIOS.yaml` de qualquer
squad instanciada pelo caminho canonico. `vic-pm/SKILL.md` parou de
hardcodar `gh issue list` como unico caminho.

Correcao de rumo achada pelo dono do repositorio durante a propria
implementacao, minha primeira versao do texto de `vic-pm/SKILL.md`
tratava github e jira como equivalentes, "consulte o board". Nao sao.
`docs/guia-do-usuario.html` ja documentava a assimetria real, confirmada
lendo `board_sync.py` linha a linha, github chama `gh` CLI direto com a
autenticacao da maquina, jira nunca chama API nenhuma, so gera
`jira_sync.sh` que o humano roda por conta propria com a credencial
exportada no proprio ambiente, nunca dentro da sessao de IA. Corrigido
para refletir isso com precisao, tanto em `vic-pm/SKILL.md` quanto em
`template/ROADMAP.md`.

Decisao deliberadamente nao tomada nesta SPEC, o mesmo padrao
estrutural existe para o resultado do `squad_qa_setup.py`, qual
guardrail de QA foi pedido, instalado ou ignorado tambem nunca persiste
dentro da squad instanciada, achado investigando `vic-qa/SKILL.md`.
Registrado como decisao em aberto dentro de SPEC-046, nao esquecido.

### Fase A, seis personas nucleo, fechada

Todas as seis investigadas, quatro perguntas de drift aplicadas a cada
uma, achados corrigidos ou registrados.

- **vic-pm**, o bug de referencia, corrigido acima. Achado adicional
  durante a correcao, um segundo `gh issue list` hardcoded no passo 1
  do Fluxo de trabalho, alem do da regra Anti-Impulso ja conhecida,
  tambem corrigido. Novo passo explicito adicionado, checar `brd.json`
  de `vic-biz` antes de lapidar feature do zero, fechando do lado
  consumidor um contrato que so `vic-biz/SKILL.md` prometia antes.
- **vic-arch**, sem achado proprio. Confirmou, por comparacao direta,
  que `metadata.tipo_projeto`/`github_repo_slug` sempre sobrevivem pelo
  caminho canonico, a lacuna aparente era `loja-virtual` estar
  desatualizada, nao falta de mecanismo, resolvido por SPEC-045.
- **vic-dev**, `description` do frontmatter hardcodava `"em src"`
  literal em vez de generico, unica das seis personas com esse
  problema, corrigido. Achado maior, um segundo mecanismo de
  instanciacao, `skills/squad-setup/scripts/scaffold-squad.py`, gera
  `DOMINIOS.yaml` sem bloco `metadata` nenhum. Confirmado que esse
  script esta orfao, zero referencia em qualquer `.py` ou `.md` do
  repositorio, e que `projects/loja-virtual` provavelmente nasceu dessa
  mistura, ver SPEC-045. Script fica fora de escopo, nao removido, nao
  chamado por nada hoje, candidato a discovery proprio se for reativado.
- **vic-reviewer**, corrigido, "Ver tambem" nao avisava que
  `guardrails-setup` cobre so `java_backend` hoje. Tres achados
  registrados sem correcao de codigo nesta rodada, todos doutrina do
  agente isolado maior que o metodo real cobre, `METODO.md` nunca
  define "auditor proprio" que `agente-vic-reviewer.md` promete
  executar, nem regra de destino de handoff por veredito aprovado ou
  reprovado, ao contrario do agente irmao `agente-vic-reviewer-guardrails.md`
  que enumera os quatro ramos com precisao. Candidatos a Fase B, que
  investiga os agentes isolados diretamente.
- **vic-qa**, achado de persistencia de resultado do setup de QA
  registrado em SPEC-046 acima. Achado de texto isolado corrigido,
  `guardrails-qa-k6/SKILL.md` afirmava que `contexto_infra.ambiente_alvo`
  determina o alvo do teste k6, o renderer real ignora esse campo, so
  `base_url` importa.
- **vic-biz**, dois achados corrigidos. `vic-pm/SKILL.md` nao
  implementava o lado consumidor do handoff `brd.json`, corrigido junto
  com o achado de vic-pm acima. `brd_parser.py` e `processo_parser.py`
  prometiam "mesma disciplina" de limpeza de arquivo temporario que
  `intake_parser.py`, mas nenhum dos dois script fazia `unlink` de
  verdade, so o texto prometia. Corrigido com TDD real, quatro testes
  novos, `.tmp` e o unico sufixo apagado automaticamente, nunca um
  arquivo com nome real que o humano escolheu.

`pytest tests/ -q`, 249 testes, toda verde, confirmado por mim mesmo
depois de cada correcao, numero inclui os testes desta sessao mais o
que a sessao paralela de Fase 6 ja tinha adicionado antes.

## O que a Fase A NAO encontrou

Nenhum achado nesta rodada em `vic-arch/SKILL.md` isoladamente, a
suspeita inicial de lacuna estrutural em `metadata.tipo_projeto` se
resolveu como sintoma de `loja-virtual` desatualizada, nao bug de
mecanismo, confirmado e fechado por SPEC-045.

## Proxima fase, Fase B

Comeca a Fase B, os tres agentes isolados que as personas delegadas
acionam, ainda nao investigados nesta sessao.

- `template/.claude/agents/agente-vic-reviewer.md`, ja tem dois
  achados conhecidos herdados da Fase A acima, "auditor proprio"
  indefinido e regra de handoff por veredito ausente em `METODO.md`,
  comece por ali.
- `template/.claude/agents/agente-vic-reviewer-guardrails.md`
- `template/.claude/agents/agente-vic-qa.md`

Mesmo metodo da rodada anterior, ler o arquivo inteiro, aplicar as
quatro perguntas de drift, corrigir na hora se for achado pequeno e
localizado, abrir SPEC nova se for estrutural, rodar a suite inteira
depois de cada correcao, registrar achado por achado. Fase C, as doze
skills de ferramenta e guardrail, continua depois da Fase B, um item
ja resolvido antecipadamente durante a Fase A, `guardrails-qa-k6`
acima, nao precisa ser reaberto quando a Fase C comecar.

## Coordenacao com sessao paralela

Confirmado nesta sessao, `specifications/README.md` foi editado pela
sessao paralela entre minha primeira leitura e a minha escrita, releitura
do arquivo antes de editar pegou a mudanca deles a tempo, sem conflito.
Registraram nota propria no resumo da Fase 6 avisando que o numero total
de `pytest tests/ -q` naquele momento misturava trabalho das duas
sessoes, mesma disciplina que este arquivo tambem segue. `metadata.board`,
campo novo desta fase, e `metadata.github_project_number`, campo que
SPEC-039 da Fase 6 reserva no mesmo bloco `metadata.yaml`, sao aditivos,
registrado como nota de coordenacao dentro da propria SPEC-046. Nenhuma
SPEC de Fase 6 foi editada por esta sessao.
