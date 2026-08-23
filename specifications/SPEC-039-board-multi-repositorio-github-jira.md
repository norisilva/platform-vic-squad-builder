---
id: SPEC-039
titulo: Board multi repositorio, GitHub Projects e extensao do gerador Jira
severidade: planejamento
status: planejado
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-039-board-multi-repositorio-github-jira.md (este arquivo)
  - template/.squad/management/tools/board_sync.py (a estender, quando fechado)
  - scripts/squad_cards_generator.py (cards_manifest.json ganha campo servico, quando fechado)
  - template/.squad/management/DOMINIOS.yaml (campo novo metadata.github_project_number, quando fechado)
---

## Objetivo

Especificar como cards de squads hub e spokes aparecem no lugar certo,
repositorio certo no GitHub, board certo, tanto no GitHub Projects quanto
no Jira. Depende de [SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md)
pro nome do campo `servico`.

## Achado, parte disso ja existe no codigo

`board_sync.py`, funcao `create_github_issue`, ja recebe um parametro
`-R repo` por chamada, confirmado lendo o arquivo real. O mecanismo de
mandar cada card pro repositorio certo ja existe. Falta so
`cards_manifest.json` ganhar um campo `servico` opcional por card,
default o proprio hub quando ausente, e o board sync passar esse valor
adiante como o `repo` de cada chamada.

Confirmado tambem, `gh project item-add` e comando real do GitHub CLI,
verificado contra a documentacao oficial, sintaxe exata `gh project
item-add <numero> --owner <string> --url <string>`, precisa do numero do
project, do login do dono, e da URL da issue ja criada. Isso muda o
formato da chamada proposta abaixo, owner e URL precisam vir de algum
lugar, nao so o numero.

## Risco descoberto durante esta SPEC, fora do escopo dela pra resolver

Lendo `template/.squad/management/tools/guardrails_extractor.py`, funcao
`get_tipo_projeto`, o gerador de cards le um unico campo `tipo_projeto`
de `DOMINIOS.yaml` na raiz da squad, presume que a squad inteira e um
tipo de projeto so, java_backend ou typescript_frontend por exemplo. Numa
squad hub e spokes, cada spoke pode ser uma stack diferente, um
microservico Java, outro TypeScript. Esse mecanismo, do jeito que existe
hoje, gera cards errados ou incompletos pra squad hub, guardrail de
catalogo pra uma stack so aplicado a spokes de stacks diferentes. Isso
nao e escopo desta SPEC, que so cuida de roteamento de card ja gerado pro
repositorio certo, mas afeta diretamente
[SPEC-037](SPEC-037-guardrail-compartilhado-ci-spokes.md), guardrail
compartilhado pra CI de cada spoke, que precisa considerar tipo de
projeto por spoke, nao um so pra squad inteira. Registrado la tambem.

## Extensao proposta, GitHub, decidida

`gh` CLI tem comando pra Projects versao dois, `gh project item-add`,
nao usado hoje em `board_sync.py`, que so chama `gh issue create -R
repo`. A extensao adiciona uma chamada nova depois da criacao da issue,
`gh project item-add <numero> --owner <dono> --url <url-da-issue-criada>`,
a URL vem direto da saida de `gh issue create`, que ja retorna a URL da
issue nova. Isso associa o item ao Project configurado, permitindo um
board so no nivel de organizacao juntando issues de varios spokes.

Numero e dono do Project vai vir de `metadata` em `DOMINIOS.yaml`, campo
novo `github_project_number`, mesmo lugar onde `github_repo_slug` ja mora
hoje, dono inferido do proprio `github_repo_slug` do hub, formato
`dono/repo`. Nao perguntado na entrevista, decisao consciente, montar um
Project do GitHub e passo manual do usuario no proprio GitHub, feito
quando ele quiser, campo fica nulo por padrao. Quando implementado, se
`github_project_number` estiver nulo, `board_sync.py` deve pular a
chamada `gh project item-add` inteira, sem erro, sem bloquear a criacao
da issue, mesmo espirito de modo degradado que `ADVISORS.yaml` ja aplica
pra binding nulo. Nada disso existe no codigo real ainda, confirmado
lendo `board_sync.py` inteiro, este paragrafo e especificacao pra quando
a implementacao for autorizada, conforme `arquivos_afetados` no topo do
arquivo ja deixa explicito.

## Extensao proposta, Jira, decidida

O caminho Jira deste produto ja e deliberadamente indireto, gera
`jira_sync.sh` que o humano roda com o proprio token, nunca chama API
direto. Quando implementada, a extensao sera simetrica a do GitHub, o
gerador passara a escrever `--label <servico>` em cada comando
`jira issue create` gerado, o valor literal do campo `servico` do card,
sem concatenar prefixo nenhum.

Correcao de rumo, achada em auditoria ceptica. A primeira versao desta
secao propunha a formula `servico-<slug-do-spoke>`, mas o proprio
`Contrato do campo servico` abaixo ja diz que o campo `servico` guarda o
slug inteiro do spoke, que por convencao ja vem prefixado, por exemplo
`servico-pagamento`. Aplicar a formula proposta em cima desse valor
geraria `servico-servico-pagamento`, prefixo duplicado, contradizendo o
proprio exemplo que a secao seguinte mostra. Corrigido, o label e o
valor de `servico` direto, sem formula nenhuma, o prefixo `servico-` ja
vem embutido na convencao de nome do spoke, nao e adicionado aqui de
novo.

Decidido label, nao componente, porque componente exige o usuario criar
cada componente na configuracao do projeto Jira antes, via admin do
Jira, passo manual extra fora do controle deste produto, label nao
precisa de setup previo nenhum, mesmo espirito de fricao minima que o
resto do caminho Jira ja segue. Nao configuravel por squad. Um board
Jira construido por filtro JQL atravessando varios projetos Jira, ou um
projeto Jira so filtrando por esse label, consome isso sem o produto
nunca precisar falar com a API do Jira.

## Perguntas fechadas

- Numero e dono do Project do GitHub virao de `metadata.github_project_number`
  em `DOMINIOS.yaml`, nulo por padrao, nunca perguntado na entrevista.
- Jira usa label, valor literal do campo `servico`, sem formula de
  concatenacao, nao configuravel por squad.

## Checagem feita, nao decisao de design

Terceira duvida original nao era pergunta de trade off, era fato
verificavel. Confirmado por busca real no repositorio inteiro, `grep -i
classic` fora de `specifications/` e `node_modules/`, nenhuma mencao a
Projects versao classica do GitHub existe hoje em codigo nem
documentacao viva deste produto. Nada precisa ser atualizado por causa
da descontinuacao, e nao ha squad existente pra avisar sobre migracao.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `board_sync.py`,
  `squad_cards_generator.py` nem `DOMINIOS.yaml`.
- Fecha o contrato do campo `servico`, o que ele significa e como
  `board_sync.py` consome, mas nao decide o mecanismo de origem, qual
  script escreve esse campo em cada card e como ele descobre a qual
  spoke o card pertence, isso depende do risco de `tipo_projeto` unico
  registrado acima, sem solucao ainda.
- O contrato tambem depende de SPEC-035 decidir a forma de
  `metadata.github_repo_slug`, lista de slugs versus bloco de metadata
  por spoke, antes de poder ser implementado, ver correcao de rumo na
  secao acima. Esta SPEC nao decide isso, so registra a dependencia.

## Contrato do campo `servico`, fechado

`cards_manifest.json` vai ganhar, quando implementado, chave `servico`
por card, string opcional, valor que devera coincidir com o identificador
de spoke que `DOMINIOS.yaml` usar pra cada spoke, ver
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md). Ausente ou
vazia significara card do proprio hub, `board_sync.py` devera usar o
`github_repo_slug` do hub como `repo` de `gh issue create`. Presente,
`board_sync.py` devera resolver o `repo` como o `github_repo_slug` do
spoke correspondente, buscado em `DOMINIOS.yaml`, e falhar com erro
explicito, nunca silencioso, se o `servico` citado no card nao tiver
spoke registrado correspondente. Nada disso existe no `board_sync.py`
real ainda, confirmado lendo o arquivo inteiro, este e o contrato que a
implementacao futura precisa seguir.

Correcao de rumo, achada em auditoria ceptica. Este contrato assumia,
sem registrar a dependencia, uma forma especifica de schema pra
`metadata.github_repo_slug` em `DOMINIOS.yaml`. Mas
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md), dona real desse
schema, continua `em discovery` e lista, na propria secao "Decisao em
aberto dentro desta SPEC", que ainda nao esta decidido se
`github_repo_slug` vira lista de slugs, um por spoke, ou se cada spoke
ganha bloco proprio de metadata. Este contrato fecha uma forma de
resolucao, "buscado em DOMINIOS.yaml", sobre uma estrutura que a SPEC de
origem ainda nao escolheu. Registrado agora como dependencia explicita,
ver `Limites` abaixo, este contrato so pode ser implementado depois que
SPEC-035 fechar essa decisao especifica.

## Exemplos, GitHub e Jira

Ilustrativos de como ficaria, nao comportamento real hoje. Card com
`"servico": "servico-pagamento"`, GitHub, duas chamadas em sequencia,
usando donos diferentes de proposito pra deixar explicito que `--owner`
vem do `github_repo_slug` do hub, nao do spoke, mesmo quando os dois
repositorios pertencem a organizacoes ou contas diferentes,

```bash
gh issue create -R empresa-x/servico-pagamento --title "..." --body "..."
gh project item-add 3 --owner norisilva --url https://github.com/empresa-x/servico-pagamento/issues/42
```

Aqui `norisilva` e o dono do hub, `metadata.github_repo_slug` do proprio
`DOMINIOS.yaml` do hub, e `empresa-x` e o dono do repositorio spoke,
deliberadamente um valor diferente pra nao mascarar um caso onde hub e
spoke pertencem a contas distintas.

Mesmo card, gerador Jira, uma linha em `jira_sync.sh`,

```bash
jira issue create -tTask -s"$TITULO_1" -b"$BODY_1" --label servico-pagamento --no-input
```

## Criterio de Saida

- As duas perguntas de design fechadas pelo arquiteto com autoridade
  delegada, "faca so a proxima spec", nao revisadas termo a termo pelo
  usuario, mais a checagem de fato sobre Projects classico, feita.
- Contrato exato do campo `servico` em `cards_manifest.json`, fechado
  acima, deixando explicito que nada disso existe no codigo ainda.
- Exemplo de chamada `gh project item-add` e de linha `jira issue create`
  gerada, com o campo novo, fechados acima, formula do label Jira
  corrigida depois de auditoria achar contradicao entre a formula e o
  proprio exemplo.
- Risco de `tipo_projeto` unico por squad hub registrado, cross
  referenciado em SPEC-037, nao resolvido aqui de proposito.
- Dependencia da forma de `metadata.github_repo_slug`, ainda em aberto em
  SPEC-035, registrada como bloqueio de implementacao deste contrato, nao
  resolvida aqui de proposito, achado de auditoria ceptica desta rodada.

Todos os itens de design desta SPEC fechados. Nenhuma linha de codigo
foi escrita, nem autorizada, essa parte so acontece quando a
implementacao for liberada.
