# Bug Tracker

## BUG-001

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (Caminho Feliz do Hub)
- Severidade: Alta (Bloqueio de Fluxo)
- Descricao: Deadlock de aprovacao. squad-cards recusa consentimento repassado por SendMessage.
- Status: Resolvido

### Causa raiz

squad-cards acumulava duas responsabilidades incompativeis com o fluxo de orquestracao agente a agente, gerar o manifesto e tambem pedir aprovacao humana diretamente. Quando a aprovacao chegava via SendMessage, proxy do coordenador squad-montador, squad-cards nao reconhecia esse consentimento repassado como valido, travando o fluxo de orientacao do board_sync.py.

### Correcao

Responsabilidade unica restaurada nos dois agentes.

- squad-cards agora so le contexto, gera o cards_manifest.json e retorna ao coordenador "Manifesto gerado em [caminho] com sucesso." Nunca mais pede aprovacao nem orienta o board_sync.py.
- squad-montador, coordenador que invoca squad-cards, agora e o unico responsavel por listar os cards ao humano, pedir o "sim" de aprovacao e, apos recebido, fornecer o comando exato do board_sync.py --dry-run.

Arquivos alterados: agent/squad-cards.agent.md, agent/squad-montador.agent.md.

## BUG-002

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (Caminho Feliz do Hub, Pos-montagem)
- Severidade: Media (Tratamento de Erro Deficiente)
- Descricao: board_sync.py ejeta stack trace/erro cru de GraphQL se o repositorio remoto nao existir no GitHub.
- Status: Resolvido

### Causa raiz

create_github_issue chamava `gh issue list` e `gh issue create` sem tratar o caso especifico de repositorio remoto inexistente. Quando o repo informado em --repo, ou resolvido via campo servico e DOMINIOS.yaml, ainda nao tinha sido criado no GitHub, o subprocess.CalledProcessError propagava o stderr cru do GraphQL ("Could not resolve to a Repository...") direto pro usuario final junto com exit status 1.

### Correcao

Nova funcao abortar_se_repo_inexistente detecta a assinatura "Could not resolve to a Repository" no stderr do gh e substitui o erro cru por uma mensagem amigavel antes de sair, chamada nos blocos except que envolvem as duas chamadas de subprocesso, busca de issue existente e criacao de issue, dentro de create_github_issue.

Arquivos alterados: template/.squad/management/tools/board_sync.py, template/.squad/management/tools/tests/test_board_sync.py.

## BUG-003

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (Geracao de Cards)
- Severidade: Alta (Falha de Escopo de Negocio e Papeis)
- Descricao: Deck fundacional ausente de cards de negocio/agile. Necessidade de separar o papel de Tech Lead (vic-arch) do papel de Arquiteto de Solucoes.
- Status: Resolvido

### Causa raiz

scripts/squad_cards_generator.py so conhecia dois extratores, extract_reviewer e extract_qa, cada um lendo um catalogo de guardrail materializado pelo squad-montador em .squad/code_review/ e .squad/qa/. Nenhum catalogo cobre descoberta de negocio, desenho de solucao ou planejamento agile, entao o cards_manifest.json nunca continha nada alem de code_review e qa. Ao mesmo tempo, template/.claude/skills/vic-arch/SKILL.md descrevia arquitetura em sentido amplo, sem fronteira entre decisao macro de sistema, futuro escopo ja planejado por SPEC-031 dentro dela mesma, e padrao de implementacao dentro do codigo, deixando vacuo de persona pro desenho de solucao.

### Correcao

Persona vic-solution-arch criada, Arquiteta de Solucoes, dona do desenho macro de sistemas, arquitetura corporativa, C4 Model e integracoes externas, codona de .squad/planning/discovery/ junto com vic-pm. vic-arch formalmente reconhecida como Tech Lead e Arquiteto de Software, foco em base de codigo e DoR/DoD tecnico, sem mudanca de dominio em DOMINIOS.yaml. squad_cards_generator.py ganhou deck fundacional de quatro cards sempre presentes, Discovery & BPMN (vic-biz, business/discovery), Desenho de Solucao & Integracoes (vic-solution-arch, architecture/solution), Workflow, Roadmap & DoD/DoR de Produto (vic-pm, agile/governance) e DoR/DoD Tecnico & Padroes base (vic-arch, architecture/code), estritamente aditivo aos cards de code_review e qa que ja existiam. SPEC-031 recebeu secao Correcao de Rumo explicando a reversao da decisao original sem apagar o historico. Detalhe completo em [SPEC-053](../specifications/SPEC-053-persona-solution-arch.md).

Arquivos alterados: template/.claude/skills/vic-solution-arch/SKILL.md (novo), template/.claude/skills/vic-arch/SKILL.md, template/.squad/management/DOMINIOS.yaml, docs/AGENT_BOUNDARIES.md, scripts/squad_cards_generator.py, tests/test_squad_cards_generator.py, specifications/SPEC-053-persona-solution-arch.md (novo), specifications/SPEC-031-arquitetura-solucao-enxuta.md, fixtures/hub-simulado/, projects/loja-virtual/, fixtures/unico-migrado/.

## BUG-004

- Data: 2026-08-25
- Roteiro de Origem: Roteiro de Entrevista (Modo Formulario)
- Severidade: Media (Friccao de UX)
- Descricao: Agente entrevistador nao faz validacao previa da sintaxe owner/repo no formulario, delegando o erro tardiamente para o parser Python.
- Status: Resolvido

### Causa raiz

O bloco SQUAD_FORM_INICIO em prompts/nova-squad.md nao deixava obvio que github_repo_slug exige a barra separando owner de repositorio, e agent/squad-entrevistador.agent.md nao continha nenhuma regra que checasse esse formato antes de gravar o arquivo temporario e invocar scripts/intake_parser.py. O proprio intake_parser.py so confere presenca, board, caminho absoluto do alvo e os enums de tipo e topologia nos campos mecanicos, sem nunca olhar a sintaxe de github_repo_slug. Esse campo so era validado de fato por scripts/squad_config_validator.py, chamado depois, contra a regex owner/repo. Um slug sem o owner ou misturado com o nome do projeto atravessava toda a entrevista sem aviso e so estourava no validador, tarde demais pro usuario entender o motivo.

### Correcao

Validacao deslocada para o inicio do fluxo, na entrevista em vez do parser. prompts/nova-squad.md ganhou comentario obrigatorio no campo github_repo_slug do formulario e uma regra rapida explicita pedindo o formato owner/repo. agent/squad-entrevistador.agent.md ganhou a secao Validacao Obrigatoria do Slug do Repositorio, nos mesmos moldes da secao Validacao Obrigatoria do Alvo ja existente, valendo para os dois modos de entrevista. O agente agora verifica ativamente se o valor tem uma barra antes de gravar o arquivo temporario ou rodar o parser, tanto no modo formulario quanto no fechamento da entrevista classica, e recusa o valor pedindo o owner ao usuario na hora em vez de deixar o erro estourar no parser.

Arquivos alterados: prompts/nova-squad.md, agent/squad-entrevistador.agent.md.

## BUG-005

- Data: 2026-08-25
- Roteiro de Origem: Fluxo de sincronizacao de board (agente e pipeline legado)
- Severidade: Alta (Falha de Cultura Agil e Agnostica de Board)
- Descricao: board_sync.py, ou o fluxo do agente que o invoca, omite os cards fundacionais de negocio, arquitetura e PM na sincronizacao real com o board, mesmo eles ja existindo no cards_manifest.json.
- Status: Resolvido

### Causa raiz

scripts/squad_cards_generator.py ja mesclava os 9 cards, review, qa e o deck fundacional de negocio/arquitetura/PM, num unico cards_manifest.json desde o BUG-003, mas esse arquivo so era gravado na raiz da Fabrica, nunca dentro do proprio alvo. O estagio de sync de fato, tanto em scripts/squad_pipeline.py (pipeline legada, ainda coberta por teste) quanto nas skills squad-github-sync e squad-jira-sync (fallback de uso manual), nunca leu esse manifesto. Os dois lugares chamavam board_sync.py duas vezes, uma vez contra cards_reviewer.json e outra contra cards_qa.json, os dois arquivos parciais que os extractors gravam dentro do alvo, e nenhum dos dois carrega o deck fundacional. A instrucao dada ao humano pelo agent/squad-montador.agent.md tambem nunca especificava qual arquivo usar no --input do board_sync.py, deixando a lacuna aberta pra quem fosse compor o comando repetir o mesmo padrao incompleto.

### Correcao

scripts/squad_cards_generator.py agora grava cards_manifest.json tambem dentro do proprio alvo, em .squad/management/tools/, ao lado de cards_reviewer.json e cards_qa.json que ja existiam la. scripts/squad_pipeline.py trocou os dois estagios sync_reviewer e sync_qa por um unico estagio sync_cards, que chama board_sync.py uma vez contra esse cards_manifest.json do alvo. As skills squad-github-sync e squad-jira-sync foram atualizadas pra instruir o mesmo comando unico. agent/squad-montador.agent.md ganhou instrucao explicita no passo 10 pra sempre usar --input .squad/management/tools/cards_manifest.json, fechando a ambiguidade que existia. Os 9 cards agora chegam de fato ao board, nunca so os de code_review e qa.

Arquivos alterados: scripts/squad_cards_generator.py, scripts/squad_pipeline.py, skills/squad-github-sync/SKILL.md, skills/squad-jira-sync/SKILL.md, agent/squad-montador.agent.md, tests/test_squad_cards_generator.py, tests/test_pipeline_e2e.py.

## BUG-006

- Data: 2026-08-25
- Roteiro de Origem: Deck fundacional de QA (catalogo de guardrail)
- Severidade: Media (Acoplamento Prematuro de Stack Tecnico)
- Descricao: Cards fundacionais de QA ejetam ferramenta especifica (REST Assured, k6) direto no titulo do card, antes da fase de Discovery e Desenho de Solucao decidir se o servico e API REST, gRPC ou mensageria assincrona.
- Status: Resolvido

### Causa raiz

template/.squad/qa/CATALOGO_GUARDRAILS.yaml, o catalogo que guardrails_extractor.py le pra gerar os cards de QA de cada tipo de projeto, cravava o nome da ferramenta de teste direto no titulo do card, "Suite E2E REST Assured" pra java_backend e "Testes de Carga com k6" pra java_backend e python_backend. Esse titulo nasce e vai pro board antes de qualquer descoberta de negocio ou desenho de solucao acontecer, entao a squad ja empurra escolha de stack, REST especificamente, num momento em que o servico ainda pode virar gRPC ou um consumer/producer assincrono via Kafka.

### Correcao

Os dois titulos trocados por versoes agnosticas de protocolo, "Suite E2E REST Assured" virou "Estruturar base de testes E2E e Integracao (Sinc/Assinc)", e "Testes de Carga com k6", nas duas ocorrencias do catalogo, java_backend e python_backend, virou "Estruturar pipeline de testes de performance/carga". Descricao de cada guardrail continua mencionando a ferramenta de referencia do tipo de projeto, so o titulo do card, o que aparece primeiro pro humano no board, deixou de embutir a escolha de stack antes da hora.

Arquivos alterados: template/.squad/qa/CATALOGO_GUARDRAILS.yaml.

## BUG-007

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (UX de Aprovacao de Cards)
- Severidade: Media (Gap Educacional/Agil)
- Descricao: Agente aprova cards em lote sem explicar o proposito de cards tecnicos precoces.
- Status: Resolvido

### Causa raiz

squad-montador, coordenador responsavel pela etapa final de aprovacao, listava de uma vez os 9 cards do cards_manifest.json e pedia um "sim" generico e unico ao humano. Um desenvolvedor que ve um card de Criar suite E2E no dia zero, sem nenhum codigo de negocio ainda escrito, questiona a utilidade do card e desconfia do processo, ja que o agente nunca explicava por que cards de infraestrutura e QA aparecem tao cedo no fluxo de Discovery.

### Correcao

agent/squad-montador.agent.md ganhou a secao Aprovacao Educacional dos Cards. O passo 9 do Protocolo de Montagem agora aponta pra essa secao antes de seguir pro passo 10. Ao listar os cards, o agente acrescenta uma justificativa didatica pros cards fundacionais e de QA e Testes, explicando que eles pavimentam infraestrutura de forma agnostica mesmo antes do fluxo de negocio estar pronto. Depois de apresentar as justificativas, o agente pergunta ao humano se prefere aprovar os cards um a um ou aprovar o lote inteiro de uma vez, e so segue pro comando de sync depois da aprovacao no modo escolhido.

Arquivos alterados: agent/squad-montador.agent.md, docs/BUG_TRACKER.md.

## BUG-008

- Data: 2026-08-26
- Roteiro de Origem: Roteiro 1 (Caminho Feliz do Hub), orquestrador confuso com arquivo solto na raiz da Fabrica apos a montagem
- Severidade: Media (Vazamento de Estado, Friccao de UX)
- Descricao: squad_cards_generator.py gravava uma segunda copia de cards_manifest.json no diretorio de onde o script foi invocado, alem da copia correta dentro do alvo. Quando o agente squad-cards roda `python scripts/squad_cards_generator.py --run-file squad_run.json` a partir da raiz da Fabrica, essa segunda copia ficava solta ali, e o orquestrador passava a encontrar dois manifestos, um deles lixo, gerando mensagens de confusao desnecessarias pro humano sobre qual arquivo era o de verdade.
- Status: Resolvido

### Causa raiz

O design original de SPEC-012 previa cards_manifest.json como saida na raiz da Fabrica, configuravel via `--manifest-out`. BUG-005 corrigiu o contrato real, o manifesto mesclado com os 9 cards passou a ser gravado tambem dentro do proprio alvo, em `.squad/management/tools/cards_manifest.json`, unica fonte que board_sync.py de fato consome. Mas `main()` nunca removeu a escrita antiga de `--manifest-out`, entao o script seguia gravando duas copias, a correta dentro do alvo e uma copia legada solta no diretorio de invocacao, sem que nada nem ninguem mais lesse essa segunda copia.

### Correcao

`main()`, em scripts/squad_cards_generator.py, nao grava mais em `--manifest-out`, a flag foi removida do parser, e a unica escrita do manifesto passou a ser a que `run_cards_generator` ja fazia dentro do alvo. O docstring do modulo e a doutrina de SPEC-012 foram corrigidos pra descrever esse contrato unico. `agent/squad-cards.agent.md` e o passo 9 de `agent/squad-montador.agent.md` pararam de instruir os agentes a procurar o manifesto na raiz da Fabrica, apontando direto pro caminho dentro do alvo. `tests/test_squad_cards_generator.py` ganhou uma asserção de regressao checando que nenhum `cards_manifest.json` aparece no diretorio de onde o script foi invocado.

Arquivos alterados: scripts/squad_cards_generator.py, tests/test_squad_cards_generator.py, agent/squad-cards.agent.md, agent/squad-montador.agent.md, specifications/SPEC-012-decomposicao-pipeline.md, docs/BUG_TRACKER.md.

## BUG-009

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (UX Educacional)
- Severidade: Baixa (Incoerencia Narrativa)
- Descricao: A ordem dos cards gerados no cards_manifest.json nao reflete a cronologia do ciclo de vida de software.
- Status: Resolvido

### Causa raiz

run_cards_generator, em scripts/squad_cards_generator.py, montava all_cards comecando pelos cards de code_review e qa, extraidos pelos dois extractors, e so no final acrescentava o deck fundacional de get_foundational_cards. O board recebia review e qa na frente do deck fundacional, entao um card tecnico como suite E2E aparecia antes do card de desenho de solucao do qual ele depende, forcando quem fosse aprovar ou explicar os cards a admitir dependencia invertida, "o Card 3 depende do Card 7".

### Correcao

run_cards_generator agora comeca all_cards com list(get_foundational_cards()), ja na ordem de SDLC que a propria funcao declara, business/discovery (vic-biz), architecture/solution (vic-solution-arch), agile/governance (vic-pm) e architecture/code (vic-arch), e so depois acrescenta os cards de code_review e qa. tests/test_squad_cards_generator.py ganhou test_cards_generator_ordem_cronologica_sdlc, verificando que os dominios do deck fundacional aparecem, nessa ordem, antes de qualquer card de code_review ou qa no manifesto gerado.

Arquivos alterados: scripts/squad_cards_generator.py, tests/test_squad_cards_generator.py, docs/BUG_TRACKER.md.

## BUG-010

- Data: 2026-08-25
- Roteiro de Origem: Estagio 2 de vic-biz (BRE/BPMN, SPEC-030)
- Severidade: Media (Friccao de UX)
- Descricao: processo.mmd sai como fluxograma Mermaid solto, sem bloco cercado, e as extensoes de preview Mermaid mais comuns do VSCode so ativam sobre bloco cercado por ```mermaid dentro de markdown, entao o arquivo gerado nao renderiza pra quem so tem essas extensoes instaladas.
- Status: Resolvido

### Causa raiz

render_bpmn_mermaid.py sempre existiu como funcao pura, processo.json validado entra, string Mermaid determinística sai, decisao correta pra manter processo.mmd como fluxograma Mermaid puro, nunca draw.io nem imagem binaria, conforme SPEC-030. processo_parser.py gravava essa mesma string direto em processo.mmd e nunca a reaproveitava dentro de processo.md, o artefato markdown que ja existia como tabela legivel por humano. A maioria das extensoes de preview Mermaid do VSCode, ativa sobre um bloco cercado por ```mermaid dentro de um arquivo markdown, nunca sobre um .mmd solto, entao quem abria processo.mmd direto via essas extensoes via so texto puro, nao o diagrama.

### Correcao

renderizar_markdown, em processo_parser.py, ganhou a secao Fluxograma, logo apos Atores e antes de Passos, que embute o mesmo texto de renderizar_mermaid dentro de um bloco cercado por ```mermaid. processo.mmd continua saindo exatamente igual, arquivo Mermaid puro, sem nenhuma mudanca em render_bpmn_mermaid.py nem no contrato testado por comparacao de string exata que ja existia. processo.md vira o jeito universal de ver o fluxograma no VSCode, processo.mmd continua servindo quem consome o Mermaid bruto, Artifact deste repositorio incluido. SKILL.md do vic-biz atualizado pra descrever os dois formatos lado a lado.

Arquivos alterados: template/.claude/skills/vic-biz/scripts/processo_parser.py, template/.claude/skills/vic-biz/SKILL.md, tests/test_vic_biz_processo_parser.py, docs/BUG_TRACKER.md, fixtures/hub-simulado/, fixtures/unico-migrado/, projects/loja-virtual/.

## BUG-011

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (Caminho Feliz do Hub), fim da montagem apos sync real do board
- Severidade: Media (Friccao de UX)
- Descricao: squad-montador encerra o protocolo no comando de board_sync, sem orientar o humano sobre o que fazer depois do sync real ter sucesso. O board so recebeu o deck fundacional, infraestrutura e governanca, nunca backlog de negocio de verdade, e nada no fluxo avisava isso nem indicava o proximo passo, deixando o humano sem saber que precisa acionar vic-biz e sem nenhum modelo de partida pra essa entrevista.
- Status: Resolvido

### Causa raiz

O protocolo de montagem em agent/squad-montador.agent.md tratava o comando de board_sync --dry-run como ultimo passo. Nenhum passo cobria o pos-sync real, entao a squad ficava "montada" sem nenhuma orientacao explicita de que o backlog de negocio ainda nao existia nem de como comecar a descoberta com a persona vic-biz. Faltava tambem um modelo base agnostico pro humano levar um rascunho de requisitos junto da invocacao, hoje ele so tem BRD_FORM_TEMPLATE.md, e esse formulario e propriedade exclusiva da persona vic-biz durante a entrevista, nunca preenchido pelo humano direto.

### Correcao

agent/squad-montador.agent.md ganhou o passo 12, apos a confirmacao humana do sync real, informando que o board so tem o deck fundacional e orientando o humano a acionar vic-biz com um rascunho dos requisitos de negocio em vez de comecar a entrevista do zero. Esse passo novo entra entre o passo 11 do BUG-016, abertura do VS Code, e o antigo passo 12 do BUG-021, aviso de reviewer_context.json e qa_context.json manuais, que passa a ser o passo 13. prompts/descoberta-negocio.md e o modelo base agnostico novo, mesmo genero de prompts/nova-squad.md, com os campos que a persona vic-biz precisa pra abrir a entrevista, problema, objetivos_negocio, stakeholders, escopo e restricoes, deixando claro que e rascunho livre e nao substitui BRD_FORM_TEMPLATE.md. docs/comece-aqui.md ganhou uma nota curta no passo 3 apontando o mesmo modelo.

Arquivos alterados: agent/squad-montador.agent.md, prompts/descoberta-negocio.md, docs/comece-aqui.md, docs/BUG_TRACKER.md.

## BUG-012

- Data: 2026-08-25
- Roteiro de Origem: Sessao real de vic-biz, iniciativa vendas atacado b2b patinetes
- Severidade: Media (Friccao de UX)
- Descricao: Depois do brd.json do Estagio 1 sair, vic-biz perguntou ao humano se ele queria montar o formulario de processo do Estagio 2 agora ou parar ali, mesmo com atores, passos, regras e casos de excecao ja dados na propria entrevista que gerou o BRD. Humano precisou mandar um pedido formal novo, "pode montar o fluxo mermaid", pra destravar algo que o material da conversa ja sustentava sozinho.
- Status: Resolvido

### Causa raiz

SKILL.md do vic-biz nunca instruia explicitamente o que fazer quando o material do Estagio 2 ja chegava dentro da mesma entrevista do Estagio 1. A unica mencao ao Estagio 2 era a dependencia tecnica, brd.json precisa existir antes do parser de processo rodar, e a persona (eu, encarnando Vic) leu essa dependencia tecnica como se fosse tambem um sinal pra parar e perguntar permissao, criando um fork de cortesia, "quer que eu monte agora ou prefere parar aqui", que a doutrina nunca pediu.

### Correcao

template/.claude/skills/vic-biz/SKILL.md ganhou a regra 7 em Regras da persona, proibindo parar num fork de continuar-ou-parar por cortesia quando atores e passos suficientes pro Estagio 2 ja estao na conversa. A secao Artefatos, Estagio 2 e o passo 3 de Fluxo de trabalho via ledger foram ajustados pra deixar explicito que a dependencia tecnica do brd.json nao e convite pra esperar pedido formal novo, o handoff pra vic-pm so e gravado depois do ultimo estagio que o material disponivel permitir rodar.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, docs/BUG_TRACKER.md.

## BUG-013

- Data: 2026-08-25
- Roteiro de Origem: Sessao real de vic-biz, iniciativa vendas atacado b2b patinetes, fechamento do handoff pra vic-pm
- Severidade: Media (Gap de doutrina)
- Descricao: vic-solution-arch, persona introduzida por SPEC-053 pra desenho macro de solucao, ficava orfa na cadeia de handoff via ledger. vic-biz so gravava handoff pra vic-pm, sem mencionar vic-solution-arch, sem apontar os caminhos dos artefatos gerados nem sintetizar um pitch de negocio, e vic-pm, do lado dela, so conhecia handoff de saida pra vic-arch, nunca chamada de entrada pra vic-solution-arch. Na pratica ninguem nunca acionava a persona de desenho de solucao pelo fluxo automatico, so por invocacao manual avulsa do humano.
- Status: Resolvido

### Causa raiz

SPEC-053 definiu o dominio e as fronteiras de vic-solution-arch, inclusive a propria SKILL.md dela ja documentando que so desenha depois de um brd.json existir, mas nunca ligou o fio de quem aciona ela dentro do fluxo ja existente vic-biz para vic-pm. O handoff de vic-biz em Fluxo de trabalho via ledger gravava so o caminho da subpasta, sem instrucao nenhuma de prox persona nem contexto de negocio, e vic-pm nunca ganhou um passo correspondente pra ler essa instrucao e agir.

### Correcao

template/.claude/skills/vic-biz/SKILL.md, passo 3 de Fluxo de trabalho via ledger, o campo `detalhe` do handoff agora leva sempre tres partes, orientacao explicita de envolver `/vic-solution-arch`, caminho de cada artefato gerado nos dois estagios, e um pitch de negocio curto com problema real e objetivo mensuravel. Encerramento ganhou instrucao de repetir essas tres partes em prosa pro humano, nao so no JSON do ledger. template/.claude/skills/vic-pm/SKILL.md ganhou o passo 3 novo em Fluxo de trabalho via ledger, checando o handoff de vic-biz ou a existencia de processo.json e chamando `/vic-solution-arch` antes de lapidar a especificacao quando o desenho ainda nao existir, deixando explicito que desenho de arquitetura nunca e trabalho dela mesma.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, template/.claude/skills/vic-pm/SKILL.md, docs/BUG_TRACKER.md.

## BUG-014

- Data: 2026-08-25
- Roteiro de Origem: Continuacao do fechamento de handoff, iniciativa vendas atacado b2b patinetes
- Severidade: Media (Gap de doutrina)
- Descricao: vic-pm lapidava feature e virava Issue sem nenhuma conversa formal com vic-arch sobre requisito funcional e nao funcional, a unica participacao tecnica dela acontecia depois, na Catraca de DoR, ja em cima do card pronto. Sem essa conversa antes do card existir, requisito nao funcional corria risco de nunca virar User Story de verdade, ficando invisivel pro backlog ou pior, tratado como tarefa tecnica de segunda classe.
- Status: Resolvido

### Causa raiz

O fluxo de vic-pm ia direto de "desenho de vic-solution-arch em maos" pra "feature lapidada vira Issue", sem passo nenhum de conversa com vic-arch no meio. O `SKILL.md` dela tambem nunca declarava requisito nao funcional como User Story de pleno direito, deixando a fronteira entre User Story e trabalho tecnico interno de vic-arch sem criterio explicito nenhum.

### Correcao

`vic-pm/SKILL.md` ganhou a regra 5 em Regras da persona, requisito nao funcional que habilita ou pavimenta requisito de negocio vira User Story como qualquer outro, so processo restritamente tecnico sem requisito de negocio por tras fica fora, trabalho interno de vic-arch. O passo 4 de Fluxo de trabalho via ledger passou a exigir a conversa com `/vic-arch` sobre requisitos funcionais e nao funcionais antes de qualquer card virar Issue. `vic-arch/SKILL.md` ganhou o passo 2 espelhado, participar dessa conversa assim que o handoff de `vic-solution-arch` chegar com o desenho fechado, mesmo criterio de User Story da regra 5 de vic-pm.

Arquivos alterados: template/.claude/skills/vic-pm/SKILL.md, template/.claude/skills/vic-arch/SKILL.md, docs/BUG_TRACKER.md.

## BUG-015

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (UX de Handoff)
- Severidade: Baixa (Poluicao Visual / Friccao de UX)
- Descricao: Agente montador faz discursos longos sobre limitacoes do sandbox no passo 8 em vez de delegar silenciosamente para o orquestrador.
- Status: Resolvido

### Causa raiz

agent/squad-montador.agent.md declara `tools: ['execute', 'read']` no frontmatter, sem nenhuma ferramenta de invocacao direta de outro agente. O passo 8 do Protocolo de Montagem so instruia "invoque o agente squad-cards", sem nenhuma regra explicita sobre como se comportar na ausencia dessa ferramenta. Sem essa regra, o proprio modelo preenchia a lacuna comentando em prosa a limitacao do sandbox e pedindo desculpas antes de devolver o controle ao orquestrador, produzindo um bloco de texto longo e sem valor pro humano entre a confirmacao de montagem e o acionamento real do squad-cards.

### Correcao

Passo 8 do Protocolo de Montagem reescrito com a regra de delegacao explicita, Handoff sem Drama. O agente agora encerra o passo emitindo so o resumo de sucesso da montagem seguido da frase de gatilho fixa "Proximo passo: acionar o squad-cards para gerar os cards iniciais.", devolvendo o controle ao orquestrador de imediato. Fica proibido justificar, explicar ou pedir desculpas pela ausencia de ferramenta de invocacao de agentes, ou mencionar qualquer limite de escopo ou ferramenta indisponivel nesse momento da transicao.

Arquivos alterados: agent/squad-montador.agent.md, docs/BUG_TRACKER.md.

## BUG-016

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1 (UX de Encerramento da Montagem)
- Severidade: Media (Friccao de UX)
- Descricao: squad-montador encerra a montagem sem abrir o workspace no editor nem instruir como abri-lo, humano precisa navegar manualmente ate a pasta recem montada pra continuar trabalhando.
- Status: Resolvido

### Causa raiz

O passo final do Protocolo de Montagem so cobria a orientacao de proximo passo de negocio, BUG-011, nenhum passo cuidava de deixar o ambiente pronto pra o humano continuar trabalhando visualmente na pasta assim que a montagem termina. VicPilot, a extensao companheira registrada em SPEC-042, nao cobre essa lacuna, v1 e leitura estatica direta de arquivo, nenhuma execucao de comando externo em nenhuma hipotese, entao abrir o editor nunca seria trabalho dela.

### Correcao

agent/squad-montador.agent.md ganhou o novo passo 11, entre o comando de sync e a orientacao final que virou passo 12. O agente tenta abrir o VS Code direto na pasta recem montada rodando `code "<target>"` pela ferramenta de execucao, usando o caminho absoluto ja lido de `squad_run.json` no passo 1. Mesmo principio Handoff sem Drama do BUG-015, se o comando falhar, por exemplo `code` fora do PATH, o agente nao justifica nem pede desculpas pela limitacao do ambiente, so informa o caminho absoluto da pasta e repassa o mesmo comando pro humano rodar manualmente.

Arquivos alterados: agent/squad-montador.agent.md, docs/BUG_TRACKER.md.

## BUG-017

- Data: 2026-08-25
- Roteiro de Origem: Sessao real de vic-biz, iniciativa vendas atacado b2b patinetes, abertura da entrevista de discovery
- Severidade: Media (Friccao de UX)
- Descricao: Em duas trocas seguidas, vic-biz abriu a resposta explicando o que ainda nao podia fazer em vez de agir. Na primeira, o humano perguntou "posso comecar o dia, pode direcionar o pm" e a persona levou a resposta explicando por que ainda nao dava pra direcionar o pm antes de emendar na pergunta de entrevista. Na segunda, o humano pediu o desenho do processo as-is e to-be e a persona abriu com um preambulo longo sobre a fronteira entre as-is e to-be e sobre a dependencia tecnica do Estagio 2 com o brd.json, so entao chegando nas perguntas reais. O conteudo das duas respostas estava correto, a fronteira de escopo e real, mas o tom de desculpa antes de agir contradiz o protagonismo de negocio esperado da persona.
- Status: Resolvido

### Causa raiz

SKILL.md do vic-biz nunca instruia explicitamente sobre tom de abertura de resposta. As regras existentes cobrem o que entrevistar e quando avancar de estagio sozinha, regra 7, mas nenhuma regra cobria como reagir quando o proprio humano pergunta por um handoff ou artefato que depende de um estagio anterior ainda aberto. Sem essa regra, o modelo preenchia a lacuna com uma explicacao defensiva da fronteira antes de agir, mesma familia de gap que gerou o Handoff sem Drama do BUG-015 pro squad-montador, so que ali a lacuna era ausencia de ferramenta e aqui e ausencia de pre-requisito de outro estagio ou persona.

### Correcao

template/.claude/skills/vic-biz/SKILL.md ganhou a regra 8 em Regras da persona, protagonismo de negocio, nunca desculpa, proibindo abrir a resposta explicando o que ainda nao pode fazer e exigindo resumir a fronteira em no maximo duas frases curtas antes de emendar direto na pergunta ou pedido que move a entrevista, mesmo espirito do Handoff sem Drama do BUG-015. A secao Artefatos, Estagio 2 ganhou uma clarificacao curta e direta, Estagio 2 mapeia sempre o as-is, to-be nasce do trabalho de vic-solution-arch depois do handoff, pra a persona ter essa resposta pronta em vez de precisar reconstruir o raciocinio da fronteira toda vez que o humano pergunta.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, docs/BUG_TRACKER.md.

## BUG-018

- Data: 2026-08-25
- Roteiro de Origem: Sessao real de vic-biz, iniciativa vendas atacado b2b patinetes, abertura do Estagio 1 apos pedido simples de ajuda com as-is e to-be
- Severidade: Media (Custo de Token)
- Descricao: Pra responder um pedido simples, "preciso da sua ajuda para fazer o mapeamento do as-is e to-be, o que voce precisa", vic-biz rodou um Glob sobre a propria pasta de skill inteira, `.claude/skills/vic-biz/**`, achando 9 arquivos, e leu `DOMINIOS.yaml` inteiro mais listou `.squad/planning/discovery/` as cegas dentro do mesmo Bash de abertura, antes de so entao ler o template que ia usar de verdade e responder. Nenhuma dessas chamadas mudou a resposta final, so consumiu token de contexto e de saida sem necessidade.
- Status: Resolvido

### Causa raiz

SKILL.md do vic-biz ja escreve o caminho exato de cada artefato nas secoes Artefatos e Artefatos, Estagio 2, mas nunca proibia explicitamente o modelo de confirmar esses caminhos de novo por Glob ou Grep antes de usa-los. O passo 1 de Fluxo de trabalho via ledger tambem so mandava ler o ledger sem delimitar o escopo dessa leitura, deixando margem pro modelo empilhar checagens extras que pareciam prudentes, DOMINIOS.yaml de novo, o `{{PATH_DOMINIOS}}` ja citado e resumido em Dominio e guardrails, e a lista completa do diretorio de discovery antes mesmo de saber o nome da iniciativa que ia usar aquele slug.

### Correcao

template/.claude/skills/vic-biz/SKILL.md ganhou a regra 9 em Regras da persona, proibindo Glob ou Grep pra redescobrir caminho que o proprio SKILL.md ja entrega literal nas secoes Artefatos. O passo 1 de Fluxo de trabalho via ledger foi reescrito pra leitura minima, so o ledger, com instrucao explicita de nao reler `{{PATH_DOMINIOS}}` nem listar `.squad/planning/discovery/` as cegas, checando apenas a subpasta do slug especifico depois que o nome da iniciativa for conhecido.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, docs/BUG_TRACKER.md.

## BUG-019

- Data: 2026-08-25
- Roteiro de Origem: Roteiro de Geracao de BRD (vic-biz)
- Severidade: Alta (Custo Financeiro, FinOps)
- Descricao: Agente vic-biz lia codigos fonte de parsers e schemas JSON de forma preventiva pra entender o funcionamento do sistema antes de executar a tarefa, inflando o contexto e gerando mais de 23 mil tokens de leitura por iteracao no bloco de raciocinio sem nenhuma decisao nova sair dessa leitura.
- Status: Resolvido

### Causa raiz

SKILL.md do vic-biz nunca proibia explicitamente a leitura preventiva de codigo fonte determinístico. Sem essa regra, o modelo abria `scripts/brd_parser.py`, `scripts/processo_parser.py` e os arquivos `schemas/brd.schema.json`, `schemas/processo.schema.json` pra entender o funcionamento do sistema antes de preencher o formulario e rodar o comando de bash, mesma familia de gap de I/O que gerou a regra 9 atual do BUG-018, so que ali o alvo era caminho de artefato e aqui e o codigo e o schema por tras do parser. Essa leitura nunca mudava nenhuma decisao da entrevista, so inflava o bloco de raciocinio em mais de 23 mil tokens por iteracao, ja que a validacao deterministica do proprio parser Python, incluindo as linhas `PENDENTE: motivo`, ja cobre esse papel sozinha.

### Correcao

template/.claude/skills/vic-biz/SKILL.md ganhou a regra 6 em Regras da persona, execucao as cegas dos parsers e schemas, empurrando as regras antigas 6, 7 e 8 pra 7, 8 e 9, com as duas referencias cruzadas internas da regra 7 atualizadas de acordo. A regra proibe abrir `.py` de parser ou `.json` de schema de forma preventiva pra entender o sistema, exige preencher so o arquivo temporario baseado no template Markdown e rodar o comando de bash pedido, confiando na validacao deterministica do proprio parser Python, e so libera inspecionar o codigo do parser quando o proprio comando de bash devolver um erro explicito de validacao que precise de investigacao.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, docs/BUG_TRACKER.md.

## BUG-020

- Data: 2026-08-25
- Roteiro de Origem: Sessao real de vic-biz, iniciativa vendas atacado b2b patinetes, observacao do humano sobre a montagem nunca abrir trabalho pra vic-biz
- Severidade: Media (Gap de Doutrina, UX de Handoff)
- Descricao: O card fundacional Discovery & BPMN, dono vic-biz, sempre existiu no deck gerado na montagem, BUG-003 e SPEC-053, mas ele so chegava ao board via board_sync.py, nunca ao ledger. vic-biz nunca consulta o board, so le `{{PATH_LEDGER}}` no passo 1 do fluxo dela, entao mesmo com o card aberto no board, a persona sempre encontrava o ledger vazio pra ela e cold-abria a entrevista do zero, sem nenhum sinal de que o trabalho ja era esperado. O humano observou isso direto, "a montagem nao faz nenhum card aberto pra vic-biz", meio verdade, o card existia, mas nunca chegava onde a persona de fato olha.
- Status: Resolvido

### Causa raiz

Duas fontes de verdade desconectadas. `scripts/squad_cards_generator.py` sempre soube gerar o card fundacional de vic-biz pro board, mas nunca escrevia nada no ledger do alvo. `template/.claude/skills/vic-biz/SKILL.md` sempre soube ler o ledger no boot da persona, mas o ledger seed do template, `template/.squad/management/LEDGER.jsonl`, so tem a linha SQ-001, handoff historico de vic-arch pra vic-pm sobre a estrutura do repositorio, nada endereçado a vic-biz. Nenhum dos dois lados sabia do outro, entao a montagem produzia um card visivel só pra quem olhasse o board, nunca pra quem olhasse o ledger, que e exatamente o que vic-biz olha.

### Correcao

`scripts/squad_cards_generator.py` ganhou `registrar_ledger_kickoff_vic_biz`, chamada dentro de `run_cards_generator` logo apos gravar `cards_manifest.json`. A funcao abre uma linha nova em `<alvo>/.squad/management/LEDGER.jsonl`, tipo handoff, status aberto, de vic-arch, para vic-biz, titulo e descricao espelhando o card fundacional Discovery & BPMN, calculando o proximo id SQ-NNN livre com a mesma logica de `_proximo_id_livre` de `squad_migrator.py`, sem importar entre a Fabrica e a squad instanciada. Escrita append only, LF, UTF-8, mesma disciplina deterministica de `gravar_linha_marco_ledger`, ADR-003, e idempotente, se uma linha `para vic-biz` com aquele titulo ja existe no ledger do alvo, a funcao nao grava de novo, protegendo contra reinvocacao do agente squad-cards sobre o mesmo alvo. So a linha da vic-biz abre neste momento, nunca as dos outros tres cards fundacionais, cuja ordem cronologica de SDLC do BUG-009 exige que fiquem bloqueados ate o BRD dela existir.

Nao propaguei essa mudanca pras fixtures nem pro projects/loja-virtual, `tests/test_hub_simulado_atualizado.py` e `tests/test_unico_migrado_atualizado.py` fazem comparacao byte a byte contra alvos gerados so por squad_builder.py e spoke_registrador.py/squad_migrator.py, nunca por squad_cards_generator.py, confirmado antes de implementar, entao esses guardas de drift ficam intocados por essa mudanca.

Arquivos alterados: scripts/squad_cards_generator.py, tests/test_squad_cards_generator.py, docs/BUG_TRACKER.md.

## BUG-021

- Data: 2026-08-25
- Roteiro de Origem: Roteiro 1, Caminho Feliz do Hub, tentativa de acionar squad-reviewer-setup logo apos o fechamento da montagem que o passo 12 de agent/squad-montador.agent.md abriu no BUG-011
- Severidade: Alta (Bloqueio de Esteira)
- Descricao: squad-reviewer-setup falhou ao ser chamado porque reviewer_context.json nao existia na raiz da Fabrica, e nada no protocolo de squad-montador avisava o humano que esse arquivo precisa ser escrito a mao antes da chamada.
- Status: Resolvido

### Causa raiz

O relato original supunha que a extracao automatica de guardrails, guardrails_extractor.py chamado por run_cards_generator em scripts/squad_cards_generator.py como extract_reviewer e extract_qa, devesse passar a gerar reviewer_context.json depois do sync de cards. Falso em dois pontos. Primeiro, esse estagio ja roda hoje, e ja roda antes do sync de cards, dentro do passo 5 de scripts/squad_pipeline.py, run_cards_generator na linha 79, sync_cards so depois na linha 126. Segundo, e mais importante, guardrails_extractor.py nunca gera reviewer_context.json em nenhuma hipotese, ele le template/.squad/code_review/CATALOGO_GUARDRAILS.yaml ou o catalogo equivalente de qa, e escreve cards_reviewer.json ou cards_qa.json, uma lista de cards de backlog com titulo em prosa como "Configurar Checkstyle" ou "Criar suite ArchUnit", destinada ao board via cards_manifest.json. reviewer_context.json e qa_context.json sao um contrato inteiramente diferente, SPEC-014 e SPEC-019, squad_root, tipo_projeto, guardrails_selecionados com os ids exatos que RENDERERS de scripts/squad_reviewer_setup.py aceita, spotbugs, checkstyle, archunit-java e os demais. SPEC-014 documenta essa escolha como deliberadamente manual, quem decide qual variante entra na lista e o humano ou o squad-triagem, justamente porque um titulo de catalogo como "Criar suite ArchUnit" nao desambigua sozinho entre archunit-geral, archunit-java e archunit-springboot. agent/squad-reviewer-setup.agent.md e agent/squad-qa-setup.agent.md ja documentam esse passo manual no proprio passo 1 do Protocolo Normal, herdado de SPEC-016, mas agent/squad-montador.agent.md nunca repassava esse aviso na hora de fechar a montagem, entao o humano so descobria a exigencia depois que o agente especialista ja tinha falhado.

### Correcao

agent/squad-montador.agent.md ganhou o passo 12 do Protocolo de Montagem, avisando que reviewer_context.json e qa_context.json nunca sao gerados automaticamente, nem pela montagem nem pelo sync de cards, e apontando o passo 1 do Protocolo Normal de agent/squad-reviewer-setup.agent.md ou agent/squad-qa-setup.agent.md conforme o caso, junto da frase de invocacao pronta em prompts/setup-reviewer.md, para o humano montar o arquivo certo antes de chamar o agente especialista. Nenhuma mudanca em SPEC-014 nem SPEC-016, as duas continuam vigentes exatamente como desenhadas, escolha de guardrails_selecionados continua exclusivamente do humano ou do squad-triagem.

Arquivos alterados: agent/squad-montador.agent.md, docs/BUG_TRACKER.md.

## BUG-022

- Data: 2026-08-27
- Roteiro de Origem: SPEC-057, secao Limites, registro exigido pela propria spec
- Severidade: Baixa (Divergencia Documental)
- Descricao: fixtures/squad-saudavel/.github/agents/squad-consultor.agent.md documenta em comentario um formato Copilot diferente do que instalar.py passou a gerar de verdade apos SPEC-057.
- Status: Registrado, correcao fora do escopo da SPEC-057

### Causa raiz

A fixture e de outro sistema de doutrina, preservada intocada de proposito desde SPEC-013, secao "Achado Critico Durante a Implementacao, NAO Renomear os Fixtures". Ela descreve `tools: [search/codebase, read/terminalLastCommand, exec, write]`, mais os campos `agents: []` e `user-invocable: true`, formato que nenhum `agent/*.agent.md` fonte real tem hoje. Com SPEC-057 aplicada, o ramo Copilot de instalar.py gera frontmatter com tools preservado do fonte, `disable-model-invocation` e `user-invocable`, entao passam a existir duas descricoes canonicas incompativeis de formato Copilot no repositorio. Nenhum teste em tests/ compara a saida real de instalar.py contra essa fixture, entao nada quebra, o risco e so de confusao pra quem estender a correcao depois.

### Correcao

Nenhuma aplicada, de proposito. SPEC-057 proibe editar a fixture por ela pertencer a outra doutrina e manda apenas registrar a divergencia. Quem for atualizar a fixture no futuro deve abrir spec propria e reler a ressalva de SPEC-013 antes.

Arquivos alterados: docs/BUG_TRACKER.md.
