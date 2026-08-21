---
id: SPEC-029
titulo: Persona vic-biz e formulario BRD deterministico
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-19
corrigido_em: 2026-08-19
fase: 5
arquivos_afetados:
  - template/.claude/skills/vic-biz/SKILL.md (novo)
  - template/.claude/skills/vic-biz/templates/BRD_FORM_TEMPLATE.md (novo)
  - template/.claude/skills/vic-biz/schemas/brd.schema.json (novo)
  - template/.claude/skills/vic-biz/scripts/brd_parser.py (novo)
  - template/.squad/planning/discovery/README.md (novo)
  - template/.squad/management/DOMINIOS.yaml
  - template/.squad/planning/templates/FEATURE_SPEC_TEMPLATE.md
  - docs/AGENT_BOUNDARIES.md
  - docs/ARCHITECTURE.md
  - .agents/rules/fabrica-vs-produto.md
  - tests/test_vic_biz_brd_parser.py (novo)
---

## Objetivo

Fechar o ciclo de descoberta de negocio antes da squad rodar. Ate esta
SPEC, a primeira persona a tocar uma feature nova era `vic-pm`, que ja
comeca "dissecando regras de negocio", mas nenhuma persona existe pra
fazer o trabalho de antes disso, entrevistar quem entende o problema
real, mapear stakeholder e poder de decisao, e travar objetivo
mensuravel. `vic-biz`, primeira de uma familia planejada de personas
de descoberta, primeiro estagio, produz um BRD estruturado que vira
insumo obrigatorio da secao 1 e 2 do `FEATURE_SPEC_TEMPLATE.md`.

## Contexto

Auditoria de `template/.claude/skills/vic-pm/SKILL.md` e
`template/.claude/skills/vic-arch/SKILL.md` confirma o gap. `vic-pm`
e "dona do backlog, do ROADMAP e das Issues", regra 1 da persona diz
"todo requisito nasce do cruzamento do problema real do usuario com a
viabilidade tecnica", mas nenhuma regra da persona cobre como chegar no
problema real, isso e assumido como dado de entrada. `vic-arch` e Tech
Lead de arquitetura de software, nao cobre descoberta de negocio.
`squad-entrevistador`, unico agente de entrevista que ja existe, e da
Fabrica, cobre metadado de instalacao da squad, `source_dir`,
`tests_dir`, tipo de projeto, nada de negocio.

Esta SPEC e o primeiro de tres estagios planejados, BRD primeiro,
modelagem de processo BRE/BPMN depois, dependente do BRD existir,
arquitetura de solucao enxuta por ultimo, 12-factor mais diagrama C4
Context, dependente dos dois primeiros. TOGAF ADM completo, oito fases,
foi descartado do escopo inteiro do plano, a maior parte das fases
produz prosa de julgamento que dois analistas escrevem diferente pro
mesmo input, isso nao passa no criterio de reprodutibilidade que o
dono do repositorio exigiu explicitamente pra qualquer nova camada
desta squad.

## Formato do artefato

Entrevista conduzida por `vic-biz` preenche
`templates/BRD_FORM_TEMPLATE.md`, formato texto plano com marcadores
`BRD_FORM_INICIO`/`BRD_FORM_FIM`, mesma familia sintatica do
`SQUAD_FORM_INICIO`/`SQUAD_FORM_FIM` que `scripts/intake_parser.py` ja
usa na Fabrica. Stakeholder e metrica repetem em blocos
`STAKEHOLDER_INICIO`/`STAKEHOLDER_FIM` e
`METRICA_INICIO`/`METRICA_FIM`, minimo um de cada.

`scripts/brd_parser.py`, dentro da propria skill, nunca roda LLM, so
parseia o texto, valida contra as mesmas regras publicadas em
`schemas/brd.schema.json`, hand-rolled, sem dependencia de biblioteca
`jsonschema`, mesmo principio de `scripts/qa_context_validator.py` na
Fabrica. Formulario incompleto imprime linhas `PENDENTE: campo
(motivo)` e nunca escreve nada em disco. Formulario completo escreve
`brd.json`, estruturado, e `brd.md`, legivel por humano, em
`.squad/planning/discovery/<slug-do-titulo>/`, slug gerado por funcao
deterministica, minusculo, sem acento, hifen no lugar de espaco.

Determinismo aqui significa uma coisa especifica. A conversa de
entrevista com o stakeholder nunca e reproduzivel, pessoa diferente
responde diferente, isso e esperado, mesma situacao que
`squad_config.json` ja tem hoje na Fabrica. O que precisa ser
deterministico e testavel e a camada depois da entrevista, o parser que
valida o formulario preenchido e o schema que valida o JSON, mesmo
formulario sempre produz o mesmo `brd.json` e o mesmo `brd.md`, byte a
byte, testado diretamente sem precisar rodar LLM nenhum.

## Persona e dominio

`vic-biz` segue o mesmo formato de `vic-pm` e `vic-arch`, persona
direta, sem agente isolado, nunca em `PERSONAS_DELEGADAS` de
`squad_validator.py`. Dona exclusiva de `.squad/planning/discovery/`,
registrado em `template/.squad/management/DOMINIOS.yaml`, `dono:
vic-biz`, `codonos: [vic-pm]`, prefixo mais especifico que
`.squad/planning/` de `vic-pm`, regra de prefixo mais longo vence ja
documentada no topo do proprio `DOMINIOS.yaml`.

## Limites

- Nunca escreve `brd.json` nem `brd.md` a mao, sempre via
  `scripts/brd_parser.py`.
- Nunca toca `ROADMAP.md`, nunca abre Issue, nunca decompoe User Story,
  isso e trabalho de `vic-pm` a partir do `brd.json` que `vic-biz`
  entrega.
- Nunca toca `{{DIR_SRC}}`, `{{DIR_CODE_REVIEW}}`, `{{DIR_QA}}`,
  `{{DIR_DOCS_ARCH}}` nem `{{DIR_DOCS_GUIDES}}`.
- Nunca inventa stakeholder, objetivo ou metrica que o humano nao
  disse, campo sem resposta real fica pendente ate a resposta existir.

## Criterio de Saida

- `template/.claude/skills/vic-biz/SKILL.md` publicado, mesma forma de
  `vic-pm`/`vic-arch`.
- `scripts/brd_parser.py` publicado com formulario valido gerando
  `brd.json` e `brd.md`, formulario invalido gerando linhas `PENDENTE`
  sem escrever nada em disco.
- `template/.squad/management/DOMINIOS.yaml` com `vic-biz` na lista de
  personas e o dominio `.squad/planning/discovery/` registrado.
- `python .squad/management/tools/squad_validator.py` passa limpo numa
  squad recem construida com `vic-biz` instalado.
- `docs/AGENT_BOUNDARIES.md`, `docs/ARCHITECTURE.md` e
  `.agents/rules/fabrica-vs-produto.md` atualizados com a persona nova,
  mesma disciplina que SPEC-024 e SPEC-023 exigem de manter as tres
  fontes sincronizadas.
- Suite de testes verde, com testes novos cobrindo formulario valido,
  formulario incompleto, formulario sem bloco reconhecido, arquivo
  inexistente, e o `squad_validator.py` aceitando a squad inteira.

## Resolucao

`template/.claude/skills/vic-biz/` criado completo, `SKILL.md` com
Dominio e guardrails, Regras da persona, secao Artefatos documentando o
caminho exato de saida, Fluxo de trabalho via ledger, Checkpoint e
Encerramento, mesmo esqueleto de `vic-pm`/`vic-arch`.
`schemas/brd.schema.json`, JSON Schema draft 2020-12, `titulo`,
`problema`, `objetivos_negocio`, `stakeholders`, `metricas_sucesso`,
`escopo_incluido`, `escopo_excluido` e `restricoes` como campos
conhecidos, os tres primeiros e `escopo_incluido` obrigatorios com
minimo um item, `escopo_excluido` e `restricoes` sempre presentes mas
podem ser lista vazia.

`scripts/brd_parser.py`, funcoes separadas, `parse_form` so le o texto
sem aplicar regra nenhuma, `validar` aplica as regras e devolve lista
de pendencias, `normalizar` limpa espaco e caixa antes de gravar,
`renderizar_markdown` gera o `.md` a partir do dict ja normalizado.
Separacao deliberada, `validar` fica reutilizavel por uma etapa futura
que precise confirmar um `brd.json` ja gravado sem reparsear o
formulario original, documentado no proprio docstring da funcao.

Testado manualmente contra squad real construida por
`scripts/squad_builder.py` antes de escrever o teste automatizado,
formulario valido completo gerou `brd.json` e `brd.md` corretos de
primeira, formulario com `problema` vazio, `objetivos_negocio` vazio,
stakeholder sem nome, `poder_decisao` invalido e sem bloco de metrica
nenhum gerou as cinco linhas `PENDENTE` esperadas, nenhuma pasta criada.
`python .squad/management/tools/squad_validator.py` rodado contra a
squad com `vic-biz` instalado, `[OK] 8 verificacoes em 28 arquivos`,
confirma que o roster de `DOMINIOS.yaml` e o diretorio de skills casam
e que o dominio novo aponta pra caminho que existe de verdade.

`tests/test_vic_biz_brd_parser.py` criado com cinco testes, mesma
disciplina de todo teste de skill de produto neste repositorio,
subprocess contra squad real, nunca mock, nunca import direto do modulo
do template. Formulario valido, incluindo prova de que rodar o parser
duas vezes com o mesmo formulario produz o mesmo `brd.json` byte a
byte. Formulario incompleto. Formulario sem bloco
`BRD_FORM_INICIO`/`BRD_FORM_FIM`. Arquivo de formulario inexistente,
exit code 2. `squad_validator.py` aceitando a squad inteira com
`vic-biz` instalado.

`docs/AGENT_BOUNDARIES.md`, tabela Personas do Produto ganhou a linha
`vic-biz`, contagem atualizada de cinco pra seis personas.
`docs/ARCHITECTURE.md`, diagrama mermaid e tabela de dominio ganharam
`vic-biz` como primeiro no de `Camada Produto`, seta rotulada
`brd.json` apontando pra `vic-pm`. `.agents/rules/fabrica-vs-produto.md`
lista de personas atualizada. `FEATURE_SPEC_TEMPLATE.md` secao 2 ganhou
nota curta orientando a preencher a partir do `brd.json` quando existir.

Suite completa subiu pra 205 testes, verde, `pytest tests/ -q`.
`scripts/phase_gate_validator.py` continua com as quatro catracas
abertas, esta SPEC nao mexeu em nenhum criterio das quatro fases
anteriores. `scripts/boundaries_lint.py` inalterado na contagem de
Agentes da Fabrica, seis, vic-biz e persona de produto, fora do escopo
desse script.

Estagios 2 e 3 do plano, BRE/BPMN e arquitetura de solucao enxuta, ficam
pra SPECs proprias, dependentes desta existir e funcionar primeiro.

## Fase de Revisao e Hardening

Passo padrao que toda SPEC desta familia de descoberta passa a exigir a
partir daqui, revisar a propria entrega com entrada hostil antes de
considerar o estagio fechado de verdade, nao so passando no caminho
feliz. Rodado contra o `brd_parser.py` ja publicado, tres achados reais,
confirmados por reproducao direta, nenhum especulativo.

**Achado 1, injecao de tabela markdown.** `renderizar_markdown` monta
linha de tabela por interpolacao direta de string, sem escapar o
caractere `|`. Stakeholder com `nome: Nome | Com Pipe` produz a linha
`| Nome | Com Pipe | Papel normal | alto |`, quatro celulas em vez de
tres, tabela corrompida a partir dali, quebra qualquer parser markdown
downstream. Reproduzido rodando o parser contra formulario com `|` no
campo `nome` de um stakeholder. Severidade media, afeta legibilidade do
`brd.md`, nao corrompe o `brd.json`, que continua uma string comum.
Pendente, fix e escapar `|` como `\|` em todo campo de texto livre antes
de montar linha de tabela, cobrir com teste de regressao.

**Achado 2, colisao silenciosa de slug.** `slugificar` normaliza
pontuacao pra hifen antes de remover das pontas, "Projeto Alfa!!!" e
"Projeto Alfa???" caem no mesmo slug, `projeto-alfa`. Segunda execucao
sobrescreve `brd.json` e `brd.md` da primeira sem aviso nenhum, sem
erro, sem pedir confirmacao, duas iniciativas de negocio genuinamente
diferentes, uma apaga a outra. Reproduzido rodando o parser duas vezes
com titulos que colidem no slug. Severidade alta, perda de dado real
sem sinalizacao. Pendente, fix e checar se o diretorio de destino ja
existe com um `titulo` normalizado diferente do titulo atual antes de
sobrescrever, e nesse caso recusar com `PENDENTE: titulo (colide com
iniciativa existente em <slug>, escolha um titulo mais especifico)` em
vez de sobrescrever.

**Achado 3, excecao crua em vez de erro tratado.** `main` chama
`caminho_form.read_text(encoding="utf-8")` sem tratar
`UnicodeDecodeError`. Formulario salvo em encoding diferente de UTF-8,
ou com byte binario acidental, produz traceback Python cru no stderr em
vez de uma mensagem `[ERRO]` limpa, inconsistente com o resto do script,
que nunca deixa excecao vazar sem tratamento. Reproduzido escrevendo
bytes invalidos de proposito no arquivo de formulario. Severidade
baixa, o exit code ainda sai 1 por acidente do comportamento padrao do
Python, mas a mensagem e ilegivel pra quem esta so seguindo o protocolo
da persona. Pendente, fix e envolver a leitura em try/except e emitir
`[ERRO] formulario nao esta em UTF-8 valido` antes de qualquer outra
coisa.

Os tres achados foram documentados como pendentes originalmente e corrigidos em sessao posterior focada em revisao de complexidade e manutencao. `brd_parser.py` recebeu o escape de `|` nas tabelas markdown via `replace`, bloqueio na escrita se houver colisao de slug com `titulo` divergente lendo o `brd.json` existente, e bloco `try/except UnicodeDecodeError` devolvendo exit code 2. Suite de testes expandida com tres novas assercoes em `test_vic_biz_brd_parser.py` para cada cenario de falha, mantendo os 100% de passagem sem regressoes.
