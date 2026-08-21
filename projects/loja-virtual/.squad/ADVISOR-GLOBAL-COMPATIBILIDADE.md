# Compatibilidade do consultor global entre Claude Code e Copilot

**Autor:** humano, com assistente Claude Code
**ID:** COMPAT-001
**Data:** 2026-08-15
**Status:** prototipo local em Claude Code, migracao para Copilot planejada

Este documento descreve o kit do consultor de squads agenticas, gerado na
maquina pessoal, e o plano exato de migracao para o servico corporativo.
Nenhuma regra viva da squad depende dos caminhos citados aqui. Este arquivo
e descritivo, documenta ferramenta pessoal, e por isso pode citar
diretorios de perfil sem violar o invariante I6. Regra viva continua
proibida de citar caminho de usuario.

---

## 1. Qual assistente gerou

Claude Code, na maquina pessoal, em 2026-08-15. Escolha deliberada, um
assistente so no dia um, teste local, migracao documentada. O Copilot
corporativo recebera o mesmo conteudo por copia e regeneracao de wrapper,
nunca por reescrita.

## 2. Inventario do kit

Camada pessoal, fora do repositorio.

| Artefato | Local no Claude Code | Papel |
|---|---|---|
| squad-consultor.agent.md | diretorio de agents do perfil | agente consultor invocavel |
| squad-setup/ | diretorio de skills do perfil | setup inicial, templates dos sete entregaveis, catalogo de desvios |
| squad-preselecao/ | diretorio de skills do perfil | preselecao de especialistas globais por entrevista |
| squad-validation/ | diretorio de skills do perfil | auditoria contra invariantes |
| squad-troubleshoot/ | diretorio de skills do perfil | diagnostico de falha operacional |

As skills se referenciam entre si somente pelo nome, com uma fonte unica
por conteudo. O kit e distribuido e movido como conjunto, copiar uma skill
isolada deixa ponteiro de nome sem alvo. O kit e desacoplado de qualquer
projeto especifico e funciona contra qualquer repositorio alvo.

Camada de repositorio, versionada.

| Artefato | Papel |
|---|---|
| .squad/ADVISOR-GLOBAL-COMPATIBILIDADE.md | este documento |
| .human/squad/consultant/doutrina-consultor-squad-agentica.md | doutrina fonte |
| .human/squad/consultant/prompt/migracao-copilot.md | nota de migracao do autor |

## 3. Funcionalidades disponiveis em ambos

Conteudo canonico, cem por cento portavel.

- Formato SKILL.md com frontmatter name e description. Os dois assistentes
  adotaram o formato de Agent Skills, diretorio por skill com SKILL.md na
  raiz e subpastas livres como referencias/ e scripts/.
- Corpo das skills em markdown ASCII puro, sem caminho de usuario, com
  paths relativos a raiz do repositorio alvo.
- Script Python stdlib puro em scripts/ dentro da skill. PyYAML e usado
  quando existe, com parser proprio de fallback. Roda em qualquer maquina
  com Python 3.
- Formato .agent.md com frontmatter. O Copilot adotou o formato, conforme
  nota do autor em .human/squad/consultant/prompt/migracao-copilot.md.
- Catalogo de desvios, gabarito de invariantes, arvores de decisao e
  templates. Texto puro, identico nos dois lados.
- Registro de advisors por capability e binding. O modelo da doutrina nao
  depende de assistente.

## 4. Diferencas, Claude-only e Copilot-only

| Item | Claude Code | Copilot | Efeito na migracao |
|---|---|---|---|
| Diretorio de agents pessoais | agents/ sob o perfil do Claude | agents/ sob o perfil do Copilot | copiar arquivo, reconferir na doc vigente |
| Diretorio de skills pessoais | skills/ sob o perfil do Claude | skills/ sob o perfil do Copilot | copiar diretorios, reconferir na doc vigente |
| Identificadores de tools no frontmatter do agente | lista separada por virgula, Read, Grep, Glob, Bash | array YAML, search/codebase, read/terminalLastCommand | regenerar a linha tools |
| Invocacao explicita | disable-model-invocation no frontmatter | atributo infer do schema de agente | mapear disable-model-invocation true para infer desligado, reconferir semantica na doc vigente |
| Descricao no frontmatter | multilinha aceita | linha unica exigida pelo linter | descricao ja em linha unica, sem acao |
| Escrita de arquivo pelo agente | Write no frontmatter, ampliacao registrada em 2026-08-15 | identificador de edicao do schema vigente | regenerar a linha tools junto com o restante |
| Board de tarefas do ambiente | GitHub Issues via gh CLI | Jira | kit e neutro, provider vive somente na skill de ferramenta de board da squad alvo, secao 6 do squad-setup |
| Auto-load de regras do repo | CLAUDE.md | copilot-instructions.md | fora do escopo do kit, e regra de squad, nao do consultor |

Fato observado em 2026-08-15 no proprio VS Code desta maquina. O linter do
Copilot e aplicado a todo arquivo com sufixo .agent.md e o schema vigente
suporta somente os atributos argument-hint, description, handoffs, infer,
model, name, target e tools, com tools obrigatoriamente em array. As chaves
user-invocable, disable-model-invocation e agents geram aviso de atributo
nao suportado. Elas permanecem no arquivo porque o Claude Code as le e o
Copilot apenas as ignora com aviso, e a traducao para o schema Copilot
acontece no passo 3 da migracao. Nenhuma funcionalidade Copilot-only e
usada.

## 5. Plano exato de migracao para o Copilot

Executar na primeira sessao corporativa, nesta ordem.

1. Reconferir na documentacao vigente do Copilot os diretorios de
   descoberta de agents e skills pessoais. Caminho de descoberta muda
   rapido e nunca e assumido de memoria, secao 7 da doutrina.
2. Copiar os tres diretorios de skill inteiros para o diretorio de skills
   pessoais do Copilot. Conteudo identico, zero edicao.
3. Copiar squad-consultor.agent.md para o diretorio de agents do Copilot e
   ajustar o frontmatter ao schema vigente, tools vira o array com
   search/codebase e read/terminalLastCommand, disable-model-invocation e
   user-invocable viram o atributo infer conforme a semantica documentada
   na epoca, e as chaves fora do schema sao removidas. Corpo permanece
   identico.
4. Se o Copilot da epoca nao suportar agents pessoais, rebaixar o wrapper,
   o corpo do agente vira uma skill squad-consultor com o mesmo conteudo.
   A doutrina nao muda, muda so o envelope.
5. Registro de advisors do repositorio fica exatamente como esta. O
   ADVISORS.yaml e o unico arquivo que muda entre ambientes e ele muda por
   preenchimento de binding, nunca por causa do consultor.
6. Rodar o teste da primeira sessao descrito em
   .human/squad/consultant/prompt/migracao-copilot.md, carregar as skills,
   rodar o agente contra a documentacao de uma squad existente e confirmar
   que detecta os mesmos desvios detectados em Claude.
7. Ao instanciar ou revisar squads no corporativo, gerar a skill de
   ferramenta de board na variante Jira, conforme a secao de board do
   squad-setup. O kit e neutro de provider, GitHub Issues e Jira sao
   variantes da mesma skill de ferramenta e o nome do provider nunca
   aparece em regra de persona.
8. Registrar a migracao como linha de decisao no ledger da squad que a
   executou.

Wrappers sao regenerados, nunca editados a mao alem do delta de tools
descrito no passo 3.

## 6. Rodada V1 de 2026-08-15, o que mudou

Incremento sobre o kit original, sem agente novo. O squad-consultor foi
estendido para cobrir o escopo V1 de montagem.

- Entrevista de cinco blocos na etapa de Levantamento, produto e metodo,
  codigo, infra e dados, time, ambiente de IA, com a regra de so perguntar
  o que muda artefato gerado.
- Contrato de execucao por trilha na secao Limites. Montagem gera
  entregaveis no repositorio alvo sob confirmacao, revisao e diagnostico
  sao estritamente leitura, nada fora do repositorio alvo em trilha
  nenhuma.
- Write adicionado ao frontmatter do agente para a geracao de entregaveis,
  decisao humana de 2026-08-15 registrada aqui.
- Skill nova squad-preselecao, descobre o diretorio de agentes globais em
  vez de assumir, casa name e description com a entrevista, exclui
  contradicoes e produz entradas de advisors com justificativa.
- squad-setup ganhou os entregaveis 4, 6 e 7, documento de handoffs,
  instructions do projeto em tres formas e guardioes com regra de reuso do
  global, em referencias/templates-entregaveis.md, mais o mapa dos sete
  entregaveis e os dois modos de roster, personas locais ou papeis de
  fronteira.
- Fronteira de conteudo declarada, catalogo de desvios com fonte unica em
  squad-setup, gabarito e mecanica em squad-validation, tabela duplicada
  removida.
- Board de tarefas restrito aos dois providers suportados, GitHub Issues e
  Jira, por decisao humana.
- Validador portavel passou a tratar ausencia de diretorio de skills como
  aviso, valido no modo de papeis de fronteira sem personas locais.

Campos de frontmatter em uso. No agente, name, description, tools com
Read, Grep, Glob, Bash e Write, agents, user-invocable e
disable-model-invocation, os tres ultimos fora do schema Copilot e
mantidos por decisao registrada. Nas skills, name e description.

Caminho real e como foi descoberto. Os arquivos vivem nos diretorios
agents e skills da pasta de perfil do Claude Code do usuario desta
maquina. A descoberta foi confirmada por tres vias, a documentacao vigente
do Claude Code, o proprio harness que passou a listar squad-consultor como
agente invocavel e as quatro skills como invocaveis na sessao seguinte a
criacao, e o linter do VS Code que aplica o schema Copilot ao sufixo
.agent.md, confirmando que o formato e processado pelos dois lados.

De-para para o Copilot, tabela da secao 4 e passos da secao 5. Nada desta
rodada criou dependencia nova de assistente, o unico delta continua sendo
o frontmatter do agente.

## 7. Mapa de checagens operacionais

Resumo do mapeamento feito na preparacao. A forma completa vive nas skills
do consultor, gabarito em squad-validation e catalogo em squad-setup.

Invariantes, cada um com sua checagem mecanica no script validar-squad.py.

| Invariante | Checagem operacional | Checagem no script |
|---|---|---|
| I1 consulta nao e handoff | advisor nunca e dono de caminho nem origem ou destino no ledger | advisors |
| I2 invocacao explicita | wrapper de agente com invocacao de modelo desligada | invocacao |
| I3 determinismo no commit | validador existe, roda em hook e CI, regra citada tem checagem | estrutura, mais gabarito manual |
| I4 isolamento de contexto | binding_kind prefere agent, skill gera aviso | advisors |
| I5 um mecanismo de transito | nenhum segundo jsonl, nenhuma pasta de fila sob a area da squad | transito-unico |
| I6 nada em pasta de usuario | varredura de padrao de perfil de usuario em regra viva | caminho-usuario |

Desvios do catalogo da secao 5 da doutrina, sinal resumido.

| Desvio | Sinal mecanizavel | Cobertura |
|---|---|---|
| Persona global dona de catraca | advisor como dono, codono ou ator de handoff | script, advisors |
| Acoplamento por caminho | padrao de perfil de usuario em regra viva | script, caminho-usuario |
| Inferencia de invocacao | wrapper sem disable-model-invocation | script, invocacao |
| Segundo mecanismo de transito | jsonl extra ou pasta de fila | script, transito-unico |
| Regra so em prosa | invariante sem checagem correspondente | gabarito manual |
| Excesso de personas | roster maior que fronteiras reais | gabarito manual do consultor |
| Especialista no contexto direto | binding_kind skill onde agent era possivel | script, advisors |
| Nome externo espalhado | nome de binding fora do registro de advisors | script, advisors |
| Fixture hostil armada | entrada marcada como fixture com binding preenchido | script, advisors |
| Governanca sem produto | massa de regra cresce sem ciclo completo no ledger | gabarito manual do consultor |
