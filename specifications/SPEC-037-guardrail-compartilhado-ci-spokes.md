---
id: SPEC-037
titulo: Distribuicao de guardrail compartilhado pra CI de cada spoke
severidade: planejamento
status: planejado
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-037-guardrail-compartilhado-ci-spokes.md (este arquivo)
  - template/.squad/code_review/guardrails/ (destino canonico proposto, sem mudanca ainda)
  - template/.claude/skills/guardrails-backend-*/scripts/render_*.py (out-dir a repensar, quando fechado)
  - template/.squad/management/tools/guardrails_extractor.py (get_tipo_projeto assume stack unica, risco achado em SPEC-039)
---

## Objetivo

Especificar como a configuracao de guardrail compartilhada, que o usuario
confirmou querer unica pro produto inteiro, chega de fato na esteira de
CI de cada spoke, respeitando a restricao do proprio produto, so git e
python, sem pacote externo. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) e de
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md).

## Risco adicional, achado durante SPEC-039

`guardrails_extractor.py`, funcao `get_tipo_projeto`, le um unico campo
`tipo_projeto` de `DOMINIOS.yaml` na raiz da squad, presumindo uma stack
so pra squad inteira. Numa squad hub e spokes, cada spoke pode ser uma
stack diferente. A config de guardrail compartilhada que esta SPEC
distribui precisa considerar isso, "compartilhada" pode significar regra
generica que vale pra qualquer stack, nomenclatura e comentario por
exemplo, mas nao pode significar um catalogo de guardrail especifico de
Java aplicado sem ajuste a um spoke TypeScript. Registrado aqui, ainda
sem solucao, cross referenciado em
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md), que achou o
mesmo problema pelo lado da geracao de cards.

## Pergunta em aberto real, respondida pelo usuario

Qual plataforma de CI os spokes usam, GitHub Actions ou outra, e se varia
por spoke. Respondida direto pelo usuario nesta rodada de fechamento,
antes de qualquer escolha entre as opcoes abaixo, sem inventar suposicao,
"o projeto da squad fabrica e APENAS no github e pode claramente depender
do github actions... a squad fabricada, por nossos agentes da mesma
forma, a unica diferenca e que ela ira suportar tb jira pra movimentacao
de board apenas, mas gitactions e padrao em ambos". GitHub Actions e a
plataforma de CI padrao, uniforme, tanto pra Fabrica quanto pra qualquer
squad fabricada, hub e spokes inclusos, nunca varia por spoke, Jira quando
presente serve so pra board, nunca CI. Guardado em memoria persistente por
pedido explicito do usuario, ver `ci-github-actions-padrao.md`.

## Opcoes tecnicas levantadas originalmente, nenhuma escolhida naquele momento

1. **CI do spoke faz checkout do hub tambem.** A esteira do spoke ganha
   um passo a mais, clonar ou fazer checkout raso do repositorio hub,
   ler a config de la. Exige que a CI do spoke tenha permissao de acesso
   ao repositorio hub, questao de credencial entre repositorios.
2. **Hub publica a config como artefato buscavel por URL.** A CI do
   spoke faz um `curl` ou equivalente contra uma URL raw do hub. Mais
   simples que checkout completo, mas exige o hub ser publico ou a CI
   ter token de leitura configurado.
3. **Sincronizacao automatizada, copia com checagem de desvio.** Um
   processo, disparado por humano ou por CI do proprio hub, copia a
   config renderizada pra dentro de cada spoke registrado, e um comando
   separado verifica se algum spoke ficou com copia desatualizada em
   relacao ao hub, alimenta a fase de escrita da extensao de VS Code, ver
   SPEC-042.

Nenhuma das tres foi escolhida quando registradas porque a plataforma de
CI ainda nao era conhecida, e as tres foram escritas genericas o
suficiente pra caber em qualquer CI, GitHub Actions ou outra. Escolher
sem essa resposta seria especular sem dado concreto, pratica que este
repositorio ja rejeitou explicitamente em decisao anterior registrada em
`specifications/README.md`, backlog de advisor externo, mesma disciplina
seguida aqui na primeira versao. Com a plataforma agora confirmada, as
tres continuam tecnicamente validas mas nenhuma e a melhor opcao
disponivel, existe mecanismo nativo do GitHub Actions especifico que
nenhuma das tres considerava, ver decisao abaixo.

## Decisao fechada, quarta opcao, workflow reutilizavel do GitHub Actions

Verificado contra a documentacao oficial do GitHub Actions antes de
decidir, nunca por suposicao, `docs.github.com`, secao "Calling a
reusable workflow" de "Reusing workflows", mais busca adicional focada em
acesso entre repositorios privados.

Nada disso existe no codigo real ainda, nenhum `.github/workflows/` novo
foi criado, esta secao inteira e especificacao pra quando a implementacao
for autorizada, conforme `Limites` abaixo ja deixa explicito.

**Mecanismo, descrito no presente por clareza de leitura, nada disso
implementado ainda.** O hub publicaria um ou mais arquivos de workflow
reutilizavel em `.github/workflows/` do proprio hub, por exemplo
`guardrail-generico.yml`, `guardrail-java.yml`. Cada spoke ganharia um
workflow proprio, curto, que so chama o do hub,

```yaml
jobs:
  guardrail:
    uses: <dono-do-hub>/<hub-squad>/.github/workflows/guardrail-java.yml@main
```

Sintaxe exata confirmada na documentacao oficial, `{owner}/{repo}/.github/workflows/{filename}@{ref}`,
funciona pra repositorio publico e privado, e o GitHub Actions resolve o
conteudo do workflow do hub sozinho nesse `uses:`, sem nenhum passo de
checkout manual do hub. Pra repositorio privado, dono ou organizacao
precisa habilitar isso uma vez em Settings, Actions, General, Access
policy, do lado do hub, liberando acesso pros repositorios spoke, feature
GA desde dezembro de 2022, disponivel em qualquer plano, sem exigir
Enterprise, confirmado por busca. Nenhuma credencial nem token novo pra
gerenciar ou rotacionar, diferente do que as opcoes 1 e 2 originais
exigiam.

**Referencia por `@main`, nao por SHA fixo.** Tambem design, nao codigo
real ainda. Cada spoke referenciaria a branch padrao do hub, nao uma tag
nem SHA fixo. GitHub Actions resolve o
conteudo do workflow reutilizavel no momento da execucao, sempre a versao
mais recente do hub, nunca uma copia baixada uma vez. Isso elimina o
problema de raiz que a opcao 3 original tentava resolver por fora, copia
mais checagem de desvio, o desvio deixa de ser possivel por construcao,
todo spoke sempre roda contra o guardrail atual do hub, sem processo de
sincronizacao nem comando de checagem separado.

**Config do guardrail embutida no proprio workflow, nunca arquivo XML
buscado a parte.** O passo do job que roda dentro do workflow reutilizavel
executa no runner do spoke, com o checkout do proprio spoke, nao do hub.
Um arquivo `.xml` de regra vivendo so no hub nao fica visivel pro job sem
outro checkout, reabrindo o mesmo problema de credencial que este
mecanismo evita. Solucao, o conteudo do guardrail, regra PMD, Checkstyle
etc, entra embutido dentro do proprio arquivo de workflow do hub, escrito
pelo passo do job direto no disco do runner antes de rodar a ferramenta,
por exemplo heredoc de shell. Isso muda o alvo de saida dos renderers
`guardrails-backend-*` especificamente pro caso hub e spokes, do arquivo
`.xml` separado que `template/.squad/code_review/guardrails/` recebe hoje
pra conteudo inline dentro de `.github/workflows/guardrail-*.yml` do hub.
Squad de repositorio unico continua exatamente como hoje, arquivo `.xml`
separado, sem nenhuma mudanca, essa nova saida so existe pro caso hub e
spokes. `out-dir a repensar`, ja registrado em `arquivos_afetados` deste
arquivo, resolvido nesse sentido, implementacao real fica pra quando
autorizada.

## Risco de `tipo_projeto` unico por squad, combinacao dos dois

Fechado, combinacao dos dois, nao guardrail generico puro nem guardrail
por spoke puro, decisao de design, nenhum workflow real criado ainda. O
hub manteria um workflow reutilizavel generico, sem suposicao de stack,
nomenclatura, comentario, regra que vale pra qualquer linguagem, que todo
spoke sempre chamaria, mais um workflow reutilizavel por stack,
`guardrail-java.yml`, `guardrail-typescript.yml` etc, que cada spoke
chamaria so se sua propria stack tiver um. Cada spoke declararia
explicitamente quais workflows do hub chamar no momento em que e
registrado, Fluxo 2 de SPEC-038, nunca por deteccao automatica de stack
em tempo de execucao.

Ponto de extensao natural pra registrar essa escolha,
`metadata.spokes.<nome>.tipo_projeto` em `DOMINIOS.yaml`. Correcao de
precisao, achada nesta propria auditoria, o paragrafo anterior desta
secao alegava que SPEC-035 "ja deixou pronto" esse campo, mais forte do
que SPEC-035 realmente fecha. Verificado contra o texto real de
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md), a frase exata e
"abre um lugar natural pra guardar outro campo por spoke no futuro, por
exemplo `tipo_projeto`... Esta SPEC nao resolve esse risco agora, so nota
que o schema fechado aqui nao fecha a porta pra resolver depois". SPEC-035
deixa o espaco estruturalmente possivel, `metadata.spokes.<nome>` ja e um
bloco por spoke, mas nao decide nem reserva esse campo especifico, e o
exemplo completo de `DOMINIOS.yaml` que SPEC-035 fecha nao inclui
`tipo_projeto` dentro de nenhum bloco de spoke. Corrigido, esta SPEC
propoe usar esse espaco, nao alega que ele ja esta pronto pra isso, quem
fecha `tipo_projeto` como campo real dentro de `metadata.spokes.<nome>` e
esta SPEC-037, quando implementada, nao SPEC-035.

## Limites

- Esta SPEC nao autoriza nenhuma edicao nos renderers de
  `guardrails-backend-*`.
- Nao decide o conteudo de nenhum workflow reutilizavel especifico,
  arquivo real de `.github/workflows/` no hub, isso e implementacao,
  autorizada so quando esta SPEC virar `corrigido`.

## Criterio de Saida

- Pergunta de plataforma de CI respondida pelo usuario, feito, GitHub
  Actions, uniforme.
- Uma das tres opcoes originais escolhida, ou uma quarta opcao registrada
  se nenhuma servir, feito, quarta opcao, workflow reutilizavel do GitHub
  Actions, verificado contra documentacao oficial.
- Mecanismo de checagem de desvio especificado em detalhe, campo a campo,
  se a opcao 3 for a escolhida. Nao se aplica, opcao 3 nao foi a
  escolhida, desvio deixa de ser possivel por construcao com referencia
  `@main` resolvida em tempo de execucao, ver decisao acima.
- Risco de `tipo_projeto` unico por squad tratado, escolha explicita entre
  guardrail generico sem stack, guardrail por spoke com stack propria, ou
  combinacao dos dois, feito, combinacao dos dois.

Todos os itens fechados. SPEC-037 muda de `em discovery` pra `planejado`,
plano completo, implementacao ainda nao autorizada.
