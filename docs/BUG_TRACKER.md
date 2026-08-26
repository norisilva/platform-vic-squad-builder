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

## BUG-019

- Data: 2026-08-25
- Roteiro de Origem: Roteiro de Geracao de BRD (vic-biz)
- Severidade: Alta (Custo Financeiro, FinOps)
- Descricao: Agente vic-biz lia codigos fonte de parsers e schemas JSON de forma preventiva pra entender o funcionamento do sistema antes de executar a tarefa, inflando o contexto e gerando mais de 23 mil tokens de leitura por iteracao no bloco de raciocinio sem nenhuma decisao nova sair dessa leitura.
- Status: Resolvido

### Causa raiz

SKILL.md do vic-biz nunca proibia explicitamente a leitura preventiva de codigo fonte determinístico. Sem essa regra, o modelo abria `scripts/brd_parser.py`, `scripts/processo_parser.py` e os arquivos `schemas/brd.schema.json`, `schemas/processo.schema.json` pra entender o funcionamento do sistema antes de preencher o formulario e rodar o comando de bash, mesma familia de gap de I/O que ja motivou regra parecida em bug anterior, so que ali o alvo era caminho de artefato e aqui e o codigo e o schema por tras do parser. Essa leitura nunca mudava nenhuma decisao da entrevista, so inflava o bloco de raciocinio em mais de 23 mil tokens por iteracao, ja que a validacao deterministica do proprio parser Python, incluindo as linhas `PENDENTE: motivo`, ja cobre esse papel sozinha.

### Correcao

template/.claude/skills/vic-biz/SKILL.md ganhou a regra 6 em Regras da persona, execucao as cegas dos parsers e schemas. A regra proibe abrir `.py` de parser ou `.json` de schema de forma preventiva pra entender o sistema, exige preencher so o arquivo temporario baseado no template Markdown e rodar o comando de bash pedido, confiando na validacao deterministica do proprio parser Python, e so libera inspecionar o codigo do parser quando o proprio comando de bash devolver um erro explicito de validacao que precise de investigacao.

Arquivos alterados: template/.claude/skills/vic-biz/SKILL.md, docs/BUG_TRACKER.md.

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
