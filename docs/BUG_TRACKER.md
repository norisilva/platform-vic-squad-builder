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
