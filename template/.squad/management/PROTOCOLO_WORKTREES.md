# Protocolo de Worktrees -- Sessoes Paralelas

## Regra Base

O trabalho padrao deve ser estritamente **serial** na arvore principal do repositorio. Worktrees dedicados sao permitidos **exclusivamente** quando dois ou mais agentes precisarem executar tarefas em paralelo na mesma maquina. 

Worktrees permanentes sao proibidos para evitar fragmentacao de estado e complexidade de merge no Ledger.

## Abertura de Sessao Paralela

Crie o worktree em um diretorio irmao (fora da arvore atual do repositorio) para nao poluir o `.gitignore` e evitar loops recursivos de ferramentas de linting:

```bash
git worktree add ..\{{NOME_DO_PROJETO}}-wt-<persona> -b sessao/<persona>/<tema>
```

A sessao de IA secundaria deve ser iniciada tendo este novo diretorio como raiz.

## Execucao

- **Hooks Compartilhados**: Todos os worktrees compartilham o mesmo `.git` e gatilhos de `pre-commit`.
- **Merge de Ledger**: O `LEDGER.jsonl` e texto append-only, um objeto JSON por linha, entao o merge padrao do git ja combina appends paralelos sem conflito, sem exigir nenhum merge driver configurado. Ids duplicados gerados durante o paralelismo sao acusados por `ledger_validator.py` e devem ser renumerados na resolucao de conflitos.
- A Guarda de Staging e o controle por DOMINIOS.yaml aplicam-se uniformemente a qualquer worktree em uso.

## Fechamento e Limpeza

Apos a resolucao de merges com a branch principal, o worktree perde a validade. Ele e considerado lixo estrutural e **deve** ser removido imediatamente:

```bash
git worktree remove ..\{{NOME_DO_PROJETO}}-wt-<persona>
git branch -d sessao/<persona>/<tema>
```
