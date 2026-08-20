---
id: SPEC-013
titulo: Renomeacao squad-consultor para squad-triagem
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - agent/squad-consultor.agent.md (renomear para squad-triagem.agent.md)
  - instalar.py (referencias ao nome)
  - README.md
---

## Objetivo

Renomear o agente `squad-consultor` para `squad-triagem`, alinhando o nome a funcao real do agente, que e triagem e despacho, nao consultoria.

## Justificativa

O nome `squad-consultor` confunde dois conceitos distintos: (1) o repositorio/produto em si (squad-consultor), e (2) o agente de entrada (que e um dispatcher, nao um consultor). O agente de entrada nao da conselhos, nao conduz entrevistas, nao executa pipelines. Ele apenas identifica o objetivo e roteia. O nome `squad-triagem` e preciso e nao causa confusao com o nome do produto.

## Invariante de Retrocompatibilidade

O repositorio em si continua se chamando `squad-consultor`. Apenas o arquivo de agente e as referencias internas mudam.

## Escopo de Mudancas

1. Renomear `agent/squad-consultor.agent.md` para `agent/squad-triagem.agent.md`.
2. Atualizar cabecalho `name: squad-triagem` no frontmatter.
3. Atualizar `instalar.py`: varrer referencias de nome de agente, especificamente o fallback `["squad-consultor.agent.md"]` usado em `desinstalar()` quando `agent/` nao existe.
4. Atualizar `README.md` secao de arquitetura, a lista de agentes da Fabrica.
5. Garantir que `agent/squad-consultor.agent.md`, ja renomeado, e os agentes `squad-entrevistador`, `squad-montador` e `squad-cards` citem corretamente o novo nome quando precisarem referenciar o dispatcher.

`skills/squad-setup/SKILL.md` e `evals/runner/driver.py`, listados na
primeira versao desta SPEC, saem do escopo. `SKILL.md` linha 5 so usa a
frase generica "consultor de squads", boilerplate compartilhado com as
outras tres skills `squad-*`, nao um name-drop literal do agente, e
`driver.py` nao tem nenhuma ocorrencia de `consultor` nem `triagem` no
arquivo inteiro, a listagem original nesta SPEC era especulativa.

## Achado Critico Durante a Implementacao, NAO Renomear os Fixtures

A primeira revisao desta SPEC listava
`fixtures/squad-saudavel/.claude/agents/squad-consultor.agent.md` e o
par `.github` para renomear junto. Isso estava errado, e a correcao
importa mais que o resto desta SPEC.

O conteudo desses dois fixtures nao e o dispatcher simples de 18 linhas
que este `agent/squad-consultor.agent.md` contem hoje. E um agente de
200 linhas inteiramente diferente, "consultor de montagem de squads
agenticas no modelo de convivencia com camada global", com seis
invariantes I1 a I6, registro de advisors com capability e binding, e
catalogo de dez desvios. Nenhum termo desse vocabulario, convivencia com
camada global, seis invariantes, I1 a I6, advisors, aparece em nenhuma
SPEC de 010 a 027 nem em `.agents/rules/fabrica-vs-produto.md`.

Conferido contra `C:\Users\Windows 11\.claude\agents\squad-consultor.agent.md`,
o agente global de fato instalado nesta maquina, o corpo da doutrina bate
quase palavra por palavra com o fixture, nao com o dispatcher atual deste
repositorio. O frontmatter e o unico trecho que diverge entre os dois, o
arquivo global carrega o formato antigo de `tools` sem
`disable-model-invocation`, e o arquivo global tem uma secao inteira a
mais que o fixture nao tem, "7. Inicializacao do Backlog", cerca de
quinze linhas sobre criacao de cards GitHub Issues e Jira. Ou seja, o
`squad-consultor` realmente ativo agora, o que
qualquer sessao de Claude Code nesta maquina invoca por padrao, e essa
versao elaborada de seis invariantes, nao o dispatcher simples que este
repositorio hoje declara em `agent/`. A instalacao global esta obsoleta
em relacao ao working tree atual, e os fixtures parecem ser um snapshot
da mesma versao antiga, nunca atualizados quando o dispatcher foi
simplificado.

Renomear o arquivo do fixture para `squad-triagem.agent.md` sem reescrever
o corpo inteiro produziria um artefato pior que o atual, um arquivo
chamado triagem com texto inteiro descrevendo um consultor de seis
invariantes que a triagem real nao faz. Fixtures ficam de fora do escopo
desta SPEC. Se fixtures/squad-saudavel deve ser reescrito para refletir
o dispatcher novo, ou se essa versao de seis invariantes e um produto
paralelo genuinamente diferente que precisa continuar existindo do jeito
que esta, e decisao que exige o dono do repositorio, nao algo para uma
sessao de implementacao decidir sozinha no meio de uma renomeacao.

## Coordenacao com Outras SPECs

Esta SPEC toca `README.md` e `instalar.py` nos mesmos arquivos que
[SPEC-026](SPEC-026-drift-squad-operador.md) e
[SPEC-027](SPEC-027-installer-tools-infer.md) tambem tocam, por motivos
diferentes, SPEC-026 corrige mencao a `squad-operador`, SPEC-027 corrige
a logica de `tools`/`infer` do instalador. Quem implementar qualquer uma
das tres depois desta deve rebasear contra este trabalho antes de
fechar.

## Criterio de Saida

- Nenhuma ocorrencia de `squad-consultor` como nome do dispatcher da
  Fabrica nos arquivos listados no escopo.
- Todas as ocorrencias de `squad-consultor` como nome do produto
  (repositorio, README de instalacao, engine dir `.squad-consultor/`,
  etc.) permanecem intactas.
- Fixtures em `fixtures/squad-saudavel/` permanecem intocados, decisao
  registrada acima, fora do escopo desta SPEC.
- Suite de testes verde.

## Resolucao

`agent/squad-consultor.agent.md` renomeado para `agent/squad-triagem.agent.md`,
`name:` e titulo atualizados, corpo do agente identico fora isso.
`instalar.py`, fallback de `desinstalar()` corrigido para
`squad-triagem.agent.md`, linha `agentes_nomes = [...] if agent_src_dir.exists() else ["squad-triagem.agent.md"]`
hoje em 185, numero sujeito a drift por SPEC-026 e SPEC-027 mexerem no
mesmo arquivo depois, o texto da linha e a referencia estavel, nao o
numero. `README.md`, lista de agentes da Fabrica na
secao Arquitetura atualizada para as quatro linhas atuais, `squad-triagem`,
`squad-entrevistador`, `squad-montador` e `squad-cards`, a linha antiga
de `squad-operador` removida dali por ja nao ter arquivo de agente
proprio nem descrever o fluxo real, tratado com mais detalhe em
[SPEC-026](SPEC-026-drift-squad-operador.md). `agent/squad-consultor.agent.md`
linha 12 (antes da renomeacao) ja citava `squad-montador` e ganhou
tambem `squad-cards` no mesmo passo.

Achado adicional durante a implementacao, seis prompts em `prompts/`,
`arquitetura-review.md`, `auditar-squad.md`, `diagnosticar-squad.md`,
`metricas-executivas.md`, `verificar-code-review.md` e
`verificar-qa.md`, instruiam "envie ao agente `squad-consultor`"
literalmente, nome de agente, nao nome de produto. Nenhum estava listado
no escopo original desta SPEC. Todos os seis corrigidos para
`squad-triagem`. As ocorrencias de "raiz do squad-consultor", nome do
produto, permanecem intactas em todos os arquivos, inclusive
`agent/squad-entrevistador.agent.md` linhas 32 e 35 e nos dois prompts
novos de SPEC-011 e SPEC-012.

Achado critico, documentado em detalhe na secao acima, o agente
`squad-consultor` de fato instalado hoje em
`C:\Users\Windows 11\.claude\agents\squad-consultor.agent.md`, o que
qualquer sessao de Claude Code nesta maquina realmente invoca, e uma
versao de 200 linhas completamente diferente do dispatcher simples deste
repositorio, sistema de seis invariantes de convivencia com camada
global que nenhuma SPEC de 010 a 027 menciona. Essa instalacao global
esta obsoleta em relacao ao `agent/` deste repositorio e so sera
substituida quando alguem rodar `python instalar.py --global-install`
de novo. Fixtures em `fixtures/squad-saudavel/` parecem ser snapshot da
mesma versao antiga. Nenhuma acao tomada sobre isso nesta SPEC alem de
registrar e nao tocar, decisao sobre reconciliar ou nao os dois sistemas
fica com o dono do repositorio.

Suite completa, 138 testes, verde antes e depois desta mudanca, nenhuma
alteracao aqui tocou codigo executavel, so markdown e as duas linhas de
`instalar.py`.

## Correcao Posterior, Auditoria Ceptica de SPEC-011 a SPEC-027

Uma sessao de auditoria, sem acesso ao historico das sessoes anteriores,
conferiu esta SPEC a mao contra o arquivo real em
`C:\Users\Windows 11\.claude\agents\squad-consultor.agent.md` e achou
duas imprecisoes de fato, nenhuma delas muda a conclusao central, que a
instalacao global segue obsoleta e a decisao de reconciliar segue
pendente com o dono do repositorio.

Primeira, a contagem de linhas do arquivo global estava errada, 193 em
vez de 200, `wc -l` direto no arquivo confirma 200, corrigido nas duas
ocorrencias acima.

Segunda, "bate quase palavra por palavra com o fixture" nao era preciso.
O corpo da doutrina de fato bate quase igual, mas o frontmatter diverge,
o arquivo global carrega o formato antigo de `tools` sem
`disable-model-invocation`, corrigido depois por SPEC-027 so no lado do
instalador, nunca reaplicado ao arquivo global porque
`--global-install` nao rodou de novo. E o arquivo global tem uma secao
inteira a mais, "7. Inicializacao do Backlog", que o fixture nao tem.
Ou seja, sao dois snapshots do mesmo sistema antigo, nao snapshots
identicos entre si. Corrigido na secao "Achado Critico" acima.

Nenhuma acao de codigo decorre desta correcao, so precisao de citacao.
A decisao de reconciliar os dois sistemas de `squad-consultor` continua
aberta, nenhuma SPEC de 014 a 027 trata disso.

## Correcao Posterior, Decisao Tomada e Instalacao Global Reconciliada

Na mesma sessao de auditoria acima, o dono do repositorio decidiu entre
as tres opcoes levantadas, Opcao A, aposentar o sistema de seis
invariantes e sobrescrever a instalacao global com o `squad-triagem`
atual. Decisao explicita, perguntada diretamente, nao inferida.

Executado em 2026-08-19. Antes de tocar em qualquer coisa, o arquivo
`C:\Users\Windows 11\.claude\agents\squad-consultor.agent.md`, 200
linhas, foi copiado literal para
[docs/archive/squad-consultor-seis-invariantes-legado.agent.md](../docs/archive/squad-consultor-seis-invariantes-legado.agent.md),
unica copia completa desse sistema que sobrava no disco desta maquina,
o fixture em `fixtures/squad-saudavel/` e parecido mas nao identico, ver
diferencas na secao anterior.

`instalar()` em `instalar.py` nao apaga arquivo de nome antigo que nao
esta mais na lista de fontes, so grava os seis agentes atuais por nome,
entao rodar `--global-install` de novo sozinho teria deixado o
`squad-consultor.agent.md` antigo orfao ao lado dos seis novos, sem
remove-lo. Arquivo antigo removido manualmente antes de rodar o
instalador, pra nao sobrar duplicata.

`python instalar.py --global-install`, opcao 1, formato Claude, rodado
de verdade contra o perfil global desta maquina. Resultado conferido em
disco,
`C:\Users\Windows 11\.claude\agents\` agora tem exatamente os seis
arquivos, `squad-cards.agent.md`, `squad-entrevistador.agent.md`,
`squad-montador.agent.md`, `squad-qa-setup.agent.md`,
`squad-reviewer-setup.agent.md`, `squad-triagem.agent.md`, nenhum
`squad-consultor.agent.md` sobrando. `squad-triagem.agent.md` gerado
com `tools: Read, Grep, Glob, Bash, Write` sem colchetes e
`disable-model-invocation: true`, formato correto de SPEC-027, prova
de que a instalacao global agora reflete o working tree atual, nao mais
uma versao obsoleta.

Instalacao global e working tree deste repositorio reconciliados. O
sistema de seis invariantes de convivencia com camada global nao existe
mais como agente instalado nesta maquina, so como referencia historica
arquivada.
