---
name: nova-squad
description: Formulario de intake para montar uma squad nova com o agente squad-entrevistador
author: squad-agentic-builder
version: 1.0.0
---

# Nova Squad

Preencha o bloco abaixo e envie a mensagem inteira ao agente `squad-entrevistador`. O texto apos espaco seguido de cerquilha e comentario e sera ignorado pelo parser. Campos deixados vazios serao perguntados na conversa.

```
SQUAD_FORM_INICIO
source_dir:            # ex src/
tests_dir:             # ex tests/
nome_do_projeto:       # ex Loja Virtual
github_repo_slug:      # OBRIGATORIO owner/repo com a barra, ex acme/loja-virtual
board:                 # github, jira ou none
alvo_absoluto:         # caminho absoluto onde a squad sera instalada
tipo_projeto:          # python_backend, java_backend, typescript_backend, typescript_frontend, go_backend ou outro
topologia_repositorio: # hub ou unico
SQUAD_FORM_FIM
```

Regras rapidas de preenchimento

- `github_repo_slug` precisa ter a barra separando owner de repositorio, formato owner/repo. Nao envie so o nome do repositorio nem o nome do projeto.
- `alvo_absoluto` precisa ser caminho absoluto, nunca relativo.
- `alvo_absoluto` nao pode ser o mesmo diretorio raiz da Fabrica, onde este arquivo mora. Escolha uma subpasta ou um diretorio totalmente externo.
- `tipo_projeto` aceita somente um dos valores literais listados no comentario.
- `board` com valor `none` significa operar sem board por enquanto.
- `topologia_repositorio` aceita somente `hub` (varios repositorios de
  codigo, um hub mais spokes, caminho assumido por padrao) ou `unico`
  (o sistema inteiro cabe num repositorio so, caso especial declarado).
