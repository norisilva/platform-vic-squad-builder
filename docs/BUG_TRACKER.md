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
