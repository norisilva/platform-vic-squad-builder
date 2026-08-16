---
name: board-sync
description: Sincroniza roadmap e tarefas da squad com o board de tarefas do time. Executa somente sob autoridade da persona pm, dona exclusiva do board. Unico artefato autorizado a conhecer o provider.
---

# board-sync

Provider atual. GitHub Issues

Operacoes cobertas: criar item, atualizar status, fechar item e sincronizar roadmap. Toda operacao registra o id do board para uso como referencia em ledger e commit.

Comandos exemplo.

    gh issue create -R <org>/<repo> -t "Cadastro de venda" -b "Descricao da historia"
    gh issue list -R <org>/<repo> --state open
    gh issue close -R <org>/<repo> <numero>

Regras. O board espelha, o ledger transita. Item de board nunca dispara adocao de persona. Falha de acesso ao board nunca bloqueia o ciclo, registra-se a pendencia de sincronizacao no ledger e segue-se o trabalho.
