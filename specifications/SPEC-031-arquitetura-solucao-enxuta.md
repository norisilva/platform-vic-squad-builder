---
id: SPEC-031
titulo: Estagio 3, arquitetura de solucao enxuta, 12-factor mais C4 Context
severidade: planejamento
status: planejado
descoberto_em: 2026-08-19
fase: 5
arquivos_afetados:
  - template/.claude/skills/vic-arch/SKILL.md (a estender, ganha secao Artefatos de descoberta)
  - template/.claude/skills/vic-arch/templates/SOLUTION_ARCH_FORM_TEMPLATE.md (novo)
  - template/.claude/skills/vic-arch/schemas/solution_arch.schema.json (novo)
  - template/.claude/skills/vic-arch/scripts/solution_arch_parser.py (novo)
  - template/.claude/skills/vic-arch/scripts/render_c4_context_mermaid.py (novo)
  - tests/test_vic_arch_solution_arch_parser.py (novo)
  - tests/test_vic_arch_render_c4_context.py (novo)
---

## Objetivo

Estagio 3 e ultimo da familia de descoberta planejada nesta rodada,
dependente de [SPEC-029](SPEC-029-agente-vic-biz-brd.md) e
[SPEC-030](SPEC-030-bre-bpmn-vic-biz.md). Produz dois artefatos
deterministicos, checklist de doze fatores, 12-factor app, e diagrama
de contexto C4, nivel 1, sistema e atores externos, nunca os niveis
Container ou Component, isso e detalhe de implementacao que pertence a
`vic-dev` durante o desenho tecnico, nao a descoberta.

Esta SPEC e so plano, nao implementacao. Nenhum arquivo listado em
`arquivos_afetados` existe ainda.

## Por que TOGAF ficou de fora, decisao registrada

TOGAF ADM completo tem oito fases, Preliminar, Visao, Negocio, Sistemas
de Informacao, Tecnologia, Oportunidades, Migracao, Governanca. A
imensa maioria produz documento de prosa e julgamento, "visao de
arquitetura", "principios de arquitetura", que dois arquitetos
experientes escrevem de forma diferente pro mesmo input, nao existe
parser nem schema capaz de validar "essa visao esta certa" de forma
mecanica e reproduzivel. Isso nao passa no criterio que o dono do
repositorio exigiu explicitamente, se o resultado nao repete pro mesmo
input, descarta. Cortado do escopo inteiro desta familia de SPECs, nao
so desta SPEC.

Os dois artefatos escolhidos no lugar sao genuinamente deterministicos.
12-factor e uma lista fechada de doze itens, cada resposta so pode ser
`conforme`, `nao-conforme` ou `nao-aplicavel`, com justificativa
obrigatoria, checavel item a item. C4 Context e diagrama estrutural, o
mesmo grafo de atores, sistema e relacoes sempre produz o mesmo Mermaid,
nao ha julgamento de prosa envolvido na renderizacao, so na coleta dos
fatos, que e trabalho de entrevista, nao de geracao.

## Dependencia dura

`solution_arch_parser.py` recusa rodar sem `brd.json` e `processo.json`
do mesmo slug ja existirem. Mensagem `[ERRO] brd.json e processo.json
precisam existir para o slug <slug> antes do Estagio 3, rode os
Estagios 1 e 2 primeiro`, exit code 2.

## Formato do artefato, doze fatores

`SOLUTION_ARCH_FORM_TEMPLATE.md`, marcadores
`FATORES_FORM_INICIO`/`FATORES_FORM_FIM`, doze blocos
`FATOR_INICIO`/`FATOR_FIM` obrigatorios, um por fator, `id` fixo de 1 a
12 na ordem canonica, codebase, dependencias, config, servicos de apoio,
build-release-run, processos, binding de porta, concorrencia,
descartabilidade, paridade dev-prod, logs, processos de admin. Campos
`resposta` (`conforme`, `nao-conforme`, `nao-aplicavel`) e
`justificativa`, texto obrigatorio nao vazio em todos os tres casos,
inclusive `nao-aplicavel` precisa dizer por que nao se aplica, nunca
fica implicito.

`validar` em `solution_arch_parser.py` rejeita formulario com menos ou
mais de doze blocos `FATOR`, rejeita `id` fora de 1 a 12, rejeita `id`
duplicado, rejeita `justificativa` vazia em qualquer fator, mesma
disciplina de "nada assumido, tudo verificado" que `brd_parser.py` ja
aplica.

## Formato do artefato, C4 Context

Mesmo arquivo de formulario, blocos `C4_SISTEMA_INICIO`/`C4_SISTEMA_FIM`
unico, `nome` e `descricao` do sistema sendo desenhado. Blocos
`C4_ATOR_INICIO`/`C4_ATOR_FIM`, minimo um, `nome`, `tipo` (`pessoa` ou
`sistema-externo`), `descricao`. Blocos `C4_RELACAO_INICIO`/
`C4_RELACAO_FIM`, minimo um, `origem` e `destino` (cada um precisa
casar com o nome do sistema ou de algum ator declarado), `descricao` da
interacao. Mesma checagem de integridade de grafo que SPEC-030 exige
pros passos de processo, toda relacao aponta pra algo que existe de
verdade no formulario.

`render_c4_context_mermaid.py`, funcao pura, gera `C4Context` no
formato que o Mermaid nativo entende, `Person`, `System`,
`System_Ext`, `Rel`, saida em
`.squad/planning/discovery/<slug>/c4_context.mmd`. Testado por
comparacao de string exata, mesmo espirito de SPEC-030.

## Persona e dominio

`vic-arch`, persona ja existente, sem persona nova, decisao ja tomada
durante o planejamento desta familia, a fronteira de arquitetura ja e
dela, so ganha alcance maior. Saida grava em
`.squad/planning/discovery/<slug>/`, mesma pasta dos dois estagios
anteriores, apesar do dono do dominio ali continuar sendo `vic-biz`
por `DOMINIOS.yaml`. `codonos: [vic-pm]` do dominio precisa virar
`codonos: [vic-pm, vic-arch]` nesta SPEC, unica mudanca de
`DOMINIOS.yaml` que este estagio exige, vic-arch passa a escrever
dentro de um dominio que nao e dela por padrao, decisao explicita de
compartilhar em vez de criar subpasta nova so pra manter o artefato de
descoberta inteiro coeso numa pasta so por iniciativa.

## Limites

- Nunca escreve `checklist_12factor.json`, `c4_context.json` nem
  `c4_context.mmd` a mao, sempre via os dois scripts desta SPEC.
- Nunca roda sem `brd.json` e `processo.json` do mesmo slug existirem.
- Continua proibido de tocar `ROADMAP.md` e Issue, mesma fronteira que
  `vic-arch` ja tem hoje pra decisao arquitetural em geral.

## Criterio de Saida

- Formulario com fator faltando, fator duplicado, ou justificativa
  vazia produz `PENDENTE`, nunca artefato parcial.
- Formulario com relacao C4 apontando pra ator ou sistema inexistente
  produz `PENDENTE`.
- `render_c4_context_mermaid.py` deterministico, testado por
  comparacao de string exata.
- `DOMINIOS.yaml` do template atualizado com `codonos: [vic-pm,
  vic-arch]` no dominio `.squad/planning/discovery/`.
- Suite de testes verde com os testes novos.

## Fase de Revisao e Hardening planejada

Mesma disciplina de SPEC-030, informada pelos achados reais de
[SPEC-029](SPEC-029-agente-vic-biz-brd.md).

1. Escapar caractere que quebra sintaxe C4 do Mermaid nos rotulos de
   `Person`, `System` e `System_Ext`, aspas duplas em particular,
   `descricao` de ator ou sistema entra direto no rotulo.
2. Confirmar por teste explicito que os doze fatores sempre saem na
   mesma ordem no `checklist_12factor.md` gerado, independente da ordem
   em que os blocos `FATOR_INICIO` apareceram no formulario, ordenar
   por `id` numerico na normalizacao, nunca preservar ordem de digitacao.
3. Mesmo tratamento de encoding invalido do Achado 3 de SPEC-029.
4. Dois scripts, `solution_arch_parser.py` e `render_c4_context_mermaid.py`,
   moram em `template/.claude/skills/vic-arch/scripts/`, decidir se
   compartilham alguma funcao utilitaria com
   `template/.claude/skills/vic-biz/scripts/`, por exemplo a mesma
   logica de slugificar ou de parse de bloco `INICIO`/`FIM`, e se sim,
   extrair pra um modulo comum em vez de duplicar, mesmo principio que
   motivou `scripts/pipeline_common.py` na Fabrica, SPEC-025. Decisao a
   tomar durante a implementacao, nao especulada aqui sem o codigo dos
   dois lados na frente.
5. `codonos` compartilhado entre `vic-biz` e `vic-arch` no mesmo
   dominio e uma excecao ao padrao usual de dono unico por pasta. Ja
   confirmado contra o codigo real de `checar_dominios` em
   `template/.squad/management/tools/squad_validator.py`, o loop `for
   codono in entrada.get("codonos", [])` nao limita quantidade, aceita
   lista com mais de uma persona sem problema, checagem feita durante o
   planejamento desta SPEC, nao precisa refazer na implementacao.

## Correcao de Rumo (2026-08-25)

BUG-003, achado durante o Dia 2 do hardening do MVP
(`docs/MVP-HARDENING-PLAN.md`), expos que colocar C4 Model e desenho
macro de sistema dentro de `vic-arch` deixava a persona acumulando dois
papeis de natureza diferente, Tech Lead que fiscaliza a base de codigo
existente e Arquiteto de Solucoes que desenha o sistema antes do codigo
existir. A secao "Persona e dominio" acima, "vic-arch, persona ja
existente, sem persona nova", fica preservada como registro historico da
decisao original, nunca apagada, mas deixa de valer.

[SPEC-053](SPEC-053-persona-solution-arch.md) cria `vic-solution-arch`,
persona nova, e realoca pra ela o escopo de C4 Model, todos os niveis
que o desenho exigir, nao so Context, arquitetura corporativa e
integracoes externas. Quando esta SPEC-031 for implementada de verdade,
os artefatos de C4 Context e 12-factor descritos acima nascem sob
`vic-solution-arch`, nao sob `vic-arch`, e o `codonos` de
`.squad/planning/discovery/` em `DOMINIOS.yaml` troca `vic-arch` por
`vic-solution-arch`, ja aplicado por SPEC-053 mesmo antes desta SPEC
executar. Nenhum arquivo da lista `arquivos_afetados` acima chegou a ser
criado, a reversao troca dono de escopo ainda no papel, nao desfaz
codigo.
