---
name: squad-jira-sync
description: Skill de automacao para sincronizar e criar tickets e cards de fundacao no Jira.
---

# squad-jira-sync

> **Nota Arquitetural:** O caminho canonico para instanciar projetos e a execucao do `scripts/squad_pipeline.py`. Esta skill e apenas documentacao fina para uso avulso ou debugging manual.

Sua missao e acionar o script de sincronizacao de board, submetendo os arquivos JSON gerados previamente pelos extratores para o Jira, caso seja estritamente necessario rodar isso fora do pipeline.

## Protocolo

1. **Execucao Segura:** Execute o script `board_sync.py` uma unica vez contra o manifesto unificado, `cards_manifest.json`, gerado por `squad_cards_generator.py` dentro do proprio alvo. Ele ja traz os 9 cards, review, qa e o deck fundacional de negocio, arquitetura e PM, mesclados. Nunca sincronize `cards_reviewer.json` ou `cards_qa.json` isolados, BUG-005, o deck fundacional nunca chegava ao board de verdade por esse caminho.
   - `python .squad/management/tools/board_sync.py --provider jira --input .squad/management/tools/cards_manifest.json`
2. Atualmente, o modo `jira` do script imprime comandos seguros no formato `jira issue create ...`. 
3. Entregue os comandos printados pelo script ao usuario ou execute-os (se o `jira-cli` estiver configurado e o usuario autorizar).

## Limites
- Nao interpole strings com descricoes complexas no seu proprio terminal para montar o curl. Use sempre a saida segura do script `board_sync.py`.
