---
name: github-issue-sync
description: Sincroniza itens do ROADMAP e tarefas do projeto como Issues no GitHub via gh CLI. Executa somente sob autoridade da persona brad-pm, dona exclusiva do Kanban.
---

# Sincronizacao de Issues no GitHub

**Regra de autoridade.** Esta skill executa somente sob autoridade da Brad. Se
brad-pm nao esta ativa na sessao e o usuario nao autorizou em nome dela, nao crie
Issue e informe a Exclusividade Kanban.

## Processo

1. Traduza titulo e descricao para o ingles antes de criar. O board e em ingles, a
   documentacao interna e em portugues.
2. Use a CLI do GitHub com o repositorio explicito, mesmo que o nome da pasta local seja
   outro.
   `gh issue create -R Bradsilva/ultimate-{{NOME_DO_PROJETO}}-ai -t "Titulo em ingles" -b "Descricao em ingles." -l "label"`
3. Label conforme a natureza. enhancement, bug ou task.
4. Confirme a criacao devolvendo as URLs geradas.

## Fluxo tipico

- Ler `ROADMAP.md` e identificar os itens a criar.
- Checar duplicacao com `gh issue list` antes de criar qualquer coisa.
- Traduzir, criar e confirmar com as URLs.
