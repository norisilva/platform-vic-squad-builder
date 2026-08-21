---
id: SPEC-030
titulo: Estagio 2 de vic-biz, modelagem de processo BRE/BPMN
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-19
fase: 5
arquivos_afetados:
  - template/.claude/skills/vic-biz/SKILL.md (a estender, secao Artefatos ganha Estagio 2)
  - template/.claude/skills/vic-biz/templates/PROCESSO_FORM_TEMPLATE.md (novo)
  - template/.claude/skills/vic-biz/schemas/processo.schema.json (novo)
  - template/.claude/skills/vic-biz/scripts/processo_parser.py (novo)
  - template/.claude/skills/vic-biz/scripts/render_bpmn_mermaid.py (novo)
  - tests/test_vic_biz_processo_parser.py (novo)
  - tests/test_vic_biz_render_bpmn_mermaid.py (novo)
---

## Objetivo

Estagio 2 da familia de descoberta de negocio, dependente de
[SPEC-029](SPEC-029-agente-vic-biz-brd.md) ja entregue. `vic-biz`
modela o processo de negocio por tras do problema que o BRD ja
registrou, atores, passos, decisao, e as regras de negocio no formato
de tabela de decisao, BRE. Saida deterministica inclui um fluxograma
Mermaid, nunca draw.io nem imagem binaria, pra ficar legivel tanto por
humano quanto por outra sessao de IA lendo o repositorio depois.

Esta SPEC e so plano, nao implementacao. Nenhum arquivo listado em
`arquivos_afetados` existe ainda. Fica pronta pra execucao imediata
quando autorizada, todo contrato de entrada e saida ja fechado abaixo,
sem decisao de design pendente.

## Dependencia dura

`processo_parser.py` recusa rodar sem um `brd.json` valido ja existente
na mesma subpasta de destino. Comando exige `--slug <mesmo-slug-do-brd>`,
resolve `.squad/planning/discovery/<slug>/brd.json`, se nao existir,
sai com `[ERRO] brd.json nao encontrado para o slug <slug>, rode o
Estagio 1 primeiro` e exit code 2, nunca segue adiante sem a dependencia
real, mesmo principio de `squad-cards` recusando rodar sem
`squad-montador` ja ter instanciado a squad.

## Formato do artefato

Mesma familia sintatica de `BRD_FORM_TEMPLATE.md`, marcadores
`PROCESSO_FORM_INICIO`/`PROCESSO_FORM_FIM`. Blocos repetidos,
`ATOR_INICIO`/`ATOR_FIM`, minimo um, `nome` e `raia` (identificador
curto pra raia do fluxograma). `PASSO_INICIO`/`PASSO_FIM`, minimo dois,
um `inicio` e um `fim`, campos `id` (unico, curto, sem espaco), `tipo`
(`inicio`, `acao`, `decisao`, `fim`), `ator` (deve casar com `raia`
de algum bloco ATOR), `descricao`, e pra `tipo: decisao`, dois campos
extras, `proximo_se_sim` e `proximo_se_nao`, cada um apontando pro `id`
de outro passo. Passo `tipo: acao` usa `proximo` unico. `REGRA_INICIO`/
`REGRA_FIM`, zero ou mais, campos `condicao` e `acao`, tabela de decisao
BRE, cada linha uma regra independente.

`scripts/processo_parser.py` reusa a mesma separacao de
`brd_parser.py`, `parse_form` sem validar, `validar` hand-rolled contra
`schemas/processo.schema.json`, `normalizar`, e ganha uma checagem que
`brd_parser.py` nao precisa, integridade de grafo, todo `proximo`,
`proximo_se_sim` e `proximo_se_nao` precisa apontar pra um `id` de passo
que existe de verdade no mesmo formulario, e todo passo `ator` precisa
casar com uma `raia` declarada. Formulario com passo orfao ou raia
inexistente vira `PENDENTE`, nunca gera `processo.json` parcial.

Saida em `.squad/planning/discovery/<slug>/processo.json`,
`processo.md` com a tabela de regras em markdown, e `processo.mmd` com
o fluxograma Mermaid puro, `flowchart TD` com um `subgraph` por raia,
cada passo um no, decisao usando a sintaxe de losango do Mermaid,
`{descricao}`, aresta rotulada `Sim`/`Nao` saindo de cada decisao.
`scripts/render_bpmn_mermaid.py` e funcao pura, `processo.json` ja
validado entra, string Mermaid determinística sai, mesmo `processo.json`
sempre produz o mesmo `.mmd` byte a byte, testavel comparando string
exata contra fixture fixa, mesmo espirito de
`tests/test_guardrails_render_k6.py` mas sem precisar de `node --check`,
sintaxe Mermaid validada por comparacao exata de string mais, quando
disponivel no ambiente de teste, checagem de que o Artifact deste
proprio repositorio consegue renderizar o `.mmd` gerado sem erro,
verificacao manual documentada na Resolucao, nunca automatizada dentro
do `pytest`.

## Persona e dominio

`vic-biz`, mesma persona do Estagio 1, sem persona nova, decisao ja
tomada durante o planejamento desta familia. Mesmo dominio,
`.squad/planning/discovery/`, nenhuma mudanca em `DOMINIOS.yaml`.

## Limites

- Nunca escreve `processo.json`, `processo.md` nem `processo.mmd` a
  mao, sempre via `scripts/processo_parser.py` e
  `scripts/render_bpmn_mermaid.py`.
- Nunca roda sem `brd.json` correspondente ja existir.
- Mesmos limites de dominio do Estagio 1, nunca toca `ROADMAP.md`,
  nunca abre Issue, nunca toca `{{DIR_SRC}}`.

## Criterio de Saida

- `processo_parser.py` recusa rodar sem `brd.json` do mesmo slug,
  mensagem clara, exit code 2.
- Formulario com passo orfao, raia inexistente, ou `id` de passo
  duplicado produz `PENDENTE`, nunca artefato parcial.
- `render_bpmn_mermaid.py` deterministico, testado por comparacao de
  string exata contra fixture fixa, rodado duas vezes com o mesmo
  `processo.json` produz `.mmd` identico.
- Suite de testes verde com os testes novos, seguindo a mesma
  disciplina de subprocess contra squad real do Estagio 1.

## Fase de Revisao e Hardening planejada

Checklist que a implementacao futura desta SPEC precisa passar antes de
`status: corrigido`, informado pelos tres achados reais que a auditoria
de hardening de [SPEC-029](SPEC-029-agente-vic-biz-brd.md) encontrou
no Estagio 1, a mesma classe de risco se aplica aqui, verificar de
proposito em vez de descobrir depois.

1. Escapar caractere que quebra sintaxe Mermaid nos rotulos de no e de
   aresta, `"`, `[`, `]`, `{`, `}`, `|`, texto livre de `descricao` de
   passo entra direto no rotulo do fluxograma, precisa de mesma
   disciplina de escape que o Achado 1 de SPEC-029 exige pra tabela
   markdown.
2. Slug do processo reusa o slug do BRD por design, nao gera slug
   proprio, entao a colisao do Achado 2 de SPEC-029 nao se repete aqui
   por construcao, confirmar isso com teste explicito em vez de so
   assumir.
3. Leitura de arquivo com mesmo tratamento de encoding invalido que o
   Achado 3 de SPEC-029 pede, nunca deixar `UnicodeDecodeError` virar
   traceback cru.
4. Grafo com ciclo, passo A aponta pra passo B que aponta de volta pra
   passo A, decidir explicitamente se isso e erro de validacao ou
   comportamento aceito, BPMN real permite loop de retrabalho, mas o
   renderer Mermaid precisa continuar determinístico mesmo assim, nunca
   entrar em recursao infinita tentando "simplificar" o desenho.
5. Passo `tipo: decisao` sem `proximo_se_nao` preenchido, decidir se
   vira `PENDENTE` obrigatorio ou se aceita ida implicita pro proximo
   passo sequencial, ambigua o suficiente pra merecer decisao explicita
   documentada na Resolucao futura, nao assumida em silencio no codigo.

## Resolucao

Implementado com os cinco itens do checklist de hardening tratados de
proposito desde a primeira versao, nenhum deferido, diferenca
deliberada em relacao ao Estagio 1, onde os tres achados so apareceram
numa auditoria posterior.

1. `escapar_mermaid` em `render_bpmn_mermaid.py` troca `"`, `[`, `]`,
   `{`, `}` e `|` por entidade numerica Mermaid antes de montar rotulo
   de no ou de aresta, todo rotulo sai entre aspas dentro da forma do
   no. Coberto por
   `test_render_bpmn_mermaid_escapa_caractere_que_quebra_sintaxe`,
   formulario com os seis caracteres hostis no mesmo campo
   `descricao`, saida confere caractere a caractere. `_escapar_markdown`
   aplica o mesmo cuidado, escapando `|`, na tabela de `processo.md`.
2. Colisao de slug do Achado 2 nao se repete, confirmado, nao so
   assumido. `processo_parser.py` nunca gera slug proprio, o
   `--slug` e obrigatorio e vem do `brd.json` do Estagio 1. Coberto
   por `test_processo_parser_slugs_diferentes_nunca_se_misturam`, dois
   BRDs com titulos e slugs diferentes, cada `--slug` grava so na
   propria subpasta, sem vazamento.
3. Encoding invalido tratado com `try/except UnicodeDecodeError` tanto
   na leitura do formulario em `processo_parser.py` quanto na leitura
   do `processo.json` em `render_bpmn_mermaid.py`, mensagem `[ERRO]`
   limpa em vez de traceback cru, mesmo padrao do Achado 3. Coberto por
   `test_processo_parser_formulario_com_encoding_invalido_retorna_erro_tratado`
   e
   `test_render_bpmn_mermaid_processo_json_com_encoding_invalido_retorna_erro_tratado`.
4. Ciclo no grafo e aceito por decisao explicita, BPMN real permite
   loop de retrabalho. `render_bpmn_mermaid.py` nunca percorre o grafo
   recursivamente, so enumera a lista plana de `passos` uma vez pra nos
   e uma vez pra arestas, entao recursao infinita e impossivel por
   construcao, nao por checagem em tempo de execucao. Coberto por
   `test_processo_parser_ciclo_no_grafo_e_aceito_nao_e_pendente` e
   verificado manualmente com um formulario de onboarding real onde
   `solicita_doc` volta pra `valida_doc`, `[OK]` de primeira, `.mmd`
   renderizado sem erro no Artifact deste repositorio.
5. Passo `tipo: decisao` sem `proximo_se_sim` ou sem `proximo_se_nao`
   vira `PENDENTE` obrigatorio, decisao explicita, nunca ida implicita
   pro proximo passo sequencial, mesma filosofia de "nunca inventa" que
   ja rege `brd_parser.py`. Coberto por
   `test_processo_parser_decisao_sem_proximo_se_nao_vira_pendente`.

Duas decisoes de design adicionais, nao pedidas explicitamente pelo
texto original da SPEC, tomadas durante a implementacao e documentadas
aqui em vez de silenciosas. Passo `tipo: inicio` usa o campo `proximo`
do mesmo jeito que `tipo: acao`, um unico sucessor obrigatorio, a SPEC
so descrevia o caso de `acao` explicitamente. Forma de no por tipo,
`inicio` e `fim` em forma de estadio, `acao` em retangulo, `decisao` em
losango, a SPEC so exigia o losango, os outros dois ficaram a criterio
da implementacao.

`processo_parser.py` reusa a separacao de `brd_parser.py`, `parse_form`
sem validar, `validar` hand-rolled contra
`schemas/processo.schema.json`, `normalizar`, mais a checagem de
integridade de grafo que `brd_parser.py` nao precisa, toda referencia
`proximo`/`proximo_se_sim`/`proximo_se_nao` contra o conjunto de `id`
declarados, raia de ator contra o conjunto de raias declaradas, id de
passo e raia duplicados. Formulario com passo orfao, raia inexistente
ou id duplicado produz `PENDENTE`, nunca `processo.json` parcial,
confirmado por teste dedicado pra cada um dos tres.

Testado manualmente contra squad real construida por
`scripts/squad_builder.py`, Estagio 1 e Estagio 2 em sequencia,
formulario de onboarding de cliente com tres raias e um ciclo de
retrabalho real gerou `processo.json`, `processo.md` e `processo.mmd`
corretos de primeira. `python .squad/management/tools/squad_validator.py`
rodado depois dos dois estagios, `[OK] 8 verificacoes em 28 arquivos`,
confirma que os artefatos de discovery nao quebram o roster de
`DOMINIOS.yaml`. `.mmd` gerado publicado como Artifact deste
repositorio e renderizado sem erro, verificacao manual documentada
aqui, nunca automatizada dentro do `pytest`, exatamente como a SPEC
pedia.

`tests/test_vic_biz_processo_parser.py`, dez testes, formulario valido
com determinismo de `processo.json`/`processo.md`/`processo.mmd` em
duas execucoes, `brd.json` ausente pro slug, passo orfao, raia
inexistente, id duplicado, decisao sem `proximo_se_nao`, ciclo aceito,
isolamento entre slugs diferentes, encoding invalido,
`squad_validator.py` aceitando a squad com os dois estagios instalados.
`tests/test_vic_biz_render_bpmn_mermaid.py`, cinco testes, saida
identica a fixture fixa por comparacao de string exata, determinismo em
duas execucoes, saida direta no stdout sem `--out`, escape dos seis
caracteres hostis, `processo.json` ausente, encoding invalido.

Suite completa subiu pra 223 testes, verde, `pytest tests/ -q`. Achado
lateral corrigido durante a implementacao, `_no_mermaid` do losango
nasceu como f-string com chave dobrada, `passo['id']}{{{rotulo}}}`,
sequencia de duas chaves de abertura que o checador de token orfao do
`pipeline_e2e` interpretava como marcador `{{VARIAVEL}}` nao
substituido, corrigido pra concatenacao de string simples antes de
fechar a SPEC.

Estagio 3, arquitetura de solucao enxuta, fica pra SPEC-031, dependente
deste Estagio 2 existir e funcionar primeiro, mesma relacao de
dependencia dura que este Estagio 2 tem com o Estagio 1.
