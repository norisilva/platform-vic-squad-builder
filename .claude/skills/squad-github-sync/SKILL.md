---
name: squad-github-sync
description: Skill de automacao para sincronizar e criar issues e cards de fundacao no GitHub Issues usando o GitHub CLI (gh).
---

# squad-github-sync

> **Nota Arquitetural:** O caminho canonico para instanciar projetos e a execucao do `scripts/squad_pipeline.py`. Esta skill e apenas documentacao fina para uso avulso ou debugging manual.

Sua missao e acionar o script de sincronizacao de board, submetendo os arquivos JSON gerados previamente pelos extratores, caso seja estritamente necessario rodar isso fora do pipeline.

## Protocolo

1. **Pre-requisitos:** Garanta que o comando `gh` esta disponivel e autenticado. Rode `gh auth status`.
   - Se falhar, informe o usuario educadamente sobre como fazer o login (`gh auth login`) e pare.
2. **Execucao Segura:** Execute o script `board_sync.py` uma unica vez contra o manifesto unificado, `cards_manifest.json`, gerado por `squad_cards_generator.py` dentro do proprio alvo. Ele ja traz os 9 cards, review, qa e o deck fundacional de negocio, arquitetura e PM, mesclados. Nunca sincronize `cards_reviewer.json` ou `cards_qa.json` isolados, BUG-005, o deck fundacional nunca chegava ao board de verdade por esse caminho.
   - `python .squad/management/tools/board_sync.py --provider github --input .squad/management/tools/cards_manifest.json`
3. O script cuida da idempotencia (nao duplicar) e usa `subprocess` para evitar vulnerabilidades de injecao de shell. Nao rode `gh issue create` manualmente.
4. Repasse a saida do console para o usuario.

## Limites
- Nao interpole strings com descricoes complexas no seu proprio terminal. Use sempre o script `board_sync.py` que le do JSON do disco.
