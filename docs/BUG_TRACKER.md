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
