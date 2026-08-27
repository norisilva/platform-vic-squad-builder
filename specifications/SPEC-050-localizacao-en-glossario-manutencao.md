---
id: SPEC-050
titulo: Localizacao em ingles da documentacao, glossario bilingue e framework de manutencao
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-24
fase: 8
arquivos_afetados:
  - specifications/SPEC-050-localizacao-en-glossario-manutencao.md (este arquivo)
  - Nenhum arquivo de traducao criado ainda, esta SPEC nao autoriza implementacao
---

## Objetivo

Registrar o plano de quatro etapas para levar a documentacao de usuario
do produto Vic Squad Builder de PT-BR corrigido para uma primeira
versao em ingles, mais o framework de manutencao continua depois
disso. Elaborado a pedido explicito do usuario como cronograma
detalhado, nao como execucao imediata.

## Dependencia, desbloqueada

Estava bloqueado por [SPEC-049](SPEC-049-excecao-acentuacao-doc-usuario-vic.md),
que fechou status `corrigido` nesta sessao. Regra de acentuacao em
vigor, confirmada e executada, duas categorias sem mistura. Categoria
engenharia, sempre sem acento, `specifications/`, comentario de codigo,
doutrina tecnica de backend, `agent/`, `skills/`, `prompts/`,
`template/`. Categoria usuario final, sempre com acento padrao PT-BR,
`README.md` na raiz, `docs/` inteiro, `instalar.py`, `instalar_gui.py`,
`installer-ui/`. Etapa 1 abaixo, auditoria e correcao PT-BR, ja rodou
de verdade sobre a categoria usuario final, ver execucao registrada em
SPEC-049. Etapa 2, glossario, pode comecar a materializar como arquivo
versionado proprio. Etapas 3 e 4, traducao e manutencao, continuam sem
autorizacao de execucao, so plano.

## Etapa 1, auditoria e correcao PT-BR

| Passo | Como fazer | Saida |
|---|---|---|
| Levantamento automatizado | Corretor ortografico PT-BR, hunspell-pt-br ou LanguageTool, sobre todo arquivo dentro do escopo de documentacao de usuario final fechado em SPEC-049 | Lista de ocorrencias candidatas a correcao, por arquivo |
| Triagem de falso positivo | Corretor automatico erra em termo tecnico proprio do produto, squad, catraca, ledger, spoke, hub, malha, VicFramework, VicEngine, VicPilot. Filtrar contra o glossario da etapa 2 antes de aplicar correcao em lote | Lista limpa, so erro real de acentuacao e gramatica |
| Correcao manual | Revisor humano aplica a correcao final, mantendo o tom tecnico direto que o repositorio ja usa | Documentacao de usuario final corrigida |

## Etapa 2, glossario tecnico nordico e navegacao

Regra de decisao fechada. Vocabulario tecnico ja formal, squad, catraca,
ledger, hub, spoke, malha, guardrail, advisor, definido em SPEC-033,
nunca troca de nome para caber em metafora nautica, so traduz literal
para o ingles. Trocar esse vocabulario quebraria a decisao ja fechada em
SPEC-033 e todo o codigo e documentacao que ja referencia esses termos.
Vocabulario de marca novo, VicFramework, VicEngine, VicPilot, bussola,
carta nautica, farol, checkpoint, pode e deve usar a metafora nordica
levantada na exploracao de marca desta mesma sessao.

| Termo PT-BR | Categoria | Termo EN | Mantem tecnico ou usa metafora |
|---|---|---|---|
| squad | vocabulario tecnico fechado | squad | mantem |
| catraca | vocabulario tecnico fechado | gate | mantem |
| ledger | vocabulario tecnico fechado | ledger | mantem |
| hub | vocabulario tecnico fechado | hub | mantem |
| spoke | vocabulario tecnico fechado | spoke | mantem |
| malha | vocabulario tecnico fechado | mesh | mantem |
| guardrail | vocabulario tecnico fechado | guardrail | mantem |
| advisor | vocabulario tecnico fechado | advisor | mantem |
| Vic Squad Builder | marca nova, nome do produto geral | Vic Squad Builder | mantem, nome proprio, nunca so "Vic" isolado, ver SPEC-048 |
| VicFramework | marca nova, estritamente template/fundacao | VicFramework | mantem, nome proprio |
| VicEngine | marca nova, estritamente motor/backend | VicEngine | mantem, nome proprio |
| VicPilot | marca nova, estritamente extensao de VS Code que facilita o ecossistema, agentes reais rodam no Copilot/Claude | VicPilot | mantem, nome proprio |
| bussola de navegacao | marca nova, metafora de UI | compass | usa metafora |
| carta nautica | marca nova, metafora de UI | chart | usa metafora |
| farol | marca nova, metafora de UI | beacon | usa metafora |
| checkpoint | marca nova, metafora de UI | waypoint | usa metafora |

Tabela provisoria, cobre so os termos core levantados nesta sessao.
Materializar como arquivo versionado proprio quando a execucao desta
SPEC comecar, crescendo por termo novo conforme aparecer.

## Etapa 3, traducao e adaptacao EN

| Passo | Detalhe |
|---|---|
| Pre condicao | So traduzir depois que etapa 1 e etapa 2 fecharem para o arquivo em questao |
| Traducao inicial | Traducao tecnica termo a termo seguindo o glossario fechado, nunca traducao literal solta sem checar contra a tabela |
| Validacao idiomatica da metafora | Revisor nativo ou servico de QA linguistico confirma se a metafora nautica soa natural em ingles. Voyage, compass e waypoint sao termos de uso comum, vikingr fora de contexto pode nao ressoar, validar caso a caso antes de usar em copy externo |
| Estrutura de arquivo | Definir convencao unica antes de traduzir o primeiro arquivo, sufixo de idioma no nome do arquivo ou pasta separada por idioma, nunca as duas convencoes misturadas no mesmo repositorio |
| Revisao cruzada | Segundo revisor le PT-BR e EN lado a lado, confirma que nenhum termo do glossario divergiu entre os dois |

## Etapa 4, framework de manutencao

| Pratica | Objetivo |
|---|---|
| Checagem automatica de sincronia | PR que altera arquivo de documentacao de usuario verifica se a versao traduzida foi tocada tambem, falha o CI se nao, mesma cultura de guardrail deterministico que o resto do repositorio ja segue |
| Glossario como fonte unica | Glossario da etapa 2 vira arquivo versionado, toda proposta de termo novo passa por ele antes de entrar em qualquer documentacao |
| Revisao de documentacao como guardrail de squad | Avaliar se cabe como responsabilidade nova do reviewer ja existente na squad ou como skill propria, decisao de arquitetura que merece SPEC dedicada antes de implementar, fora de escopo aqui |
| Auditoria periodica | Rodar de novo o levantamento automatizado da etapa 1 a cada ciclo de release, documentacao nova sempre pode reintroduzir erro de acentuacao |

## Limites

- Nao autoriza traduzir nenhum arquivo ainda.
- Nao decide a estrutura de pasta bilingue final, so lista a decisao
  como pendente da etapa 3.
- Decisao de revisao de documentacao virar guardrail de squad fica fora
  de escopo desta SPEC, so registrada como item para SPEC futura.

## Criterio de Saida

- Cronograma de quatro etapas registrado, feito.
- Glossario tecnico versus marca, regra de decisao fechada, feito,
  tabela cobre os termos core incluindo Vic Squad Builder, crescer na
  execucao real de traducao.
- Dependencia de SPEC-049, desbloqueada, feito, aquela SPEC fechou
  `corrigido`.
- Etapa 1, auditoria e correcao PT-BR, feito sobre a categoria usuario
  final, execucao registrada em SPEC-049.
- Etapas 2 (materializar glossario como arquivo), 3 (traducao) e 4
  (manutencao continua), pendentes, sem autorizacao de execucao ainda.

## Correcao de rumo, status fechado como corrigido

Registrado em sessao de saneamento de metadados posterior. Decisao
explicita do usuario redefine o criterio de fechamento desta SPEC como
o cronograma de quatro etapas e a regra de decisao do glossario tecnico
versus marca, registrados e fechados nesta rodada, nao a execucao da
traducao em si. Etapa 1 ja rodou de verdade, execucao registrada em
SPEC-049. Etapas 2 (materializar glossario como arquivo), 3 (traducao)
e 4 (manutencao continua) seguem sem execucao autorizada, ficam para
SPEC ou item de execucao futuro, isso nao bloqueia o status `corrigido`
do plano em si.

Status `corrigido`. Bloqueio original removido, etapa 1 ja rodou de
verdade, etapas 2 a 4 continuam so como plano, sem execucao
autorizada, corrigido aqui cobre o discovery e o plano fechado, nao a
traducao executada.

## Correcao de rumo, etapa 3 destravada pro README raiz

Decisao explicita do usuario, pedida em sessao posterior. Fecha a
convencao de estrutura de arquivo que a etapa 3 deixava pendente,
sufixo de idioma no nome do arquivo, `README.en.md` ao lado de
`README.md`, nunca pasta separada por idioma. Justificativa, README
raiz e a unica peca traduzida ate agora, GitHub renderiza `README.md`
direto na pagina do repositorio e um sufixo fica visivel ali sem
depender de subpasta, pasta separada faria sentido so se o volume de
arquivo traduzido crescesse a ponto de justificar espelhar `docs/`
inteiro, o que nao e o caso agora. Toda traducao futura de novo
arquivo de documentacao de usuario final segue o mesmo sufixo,
`arquivo.en.md` ou `arquivo.en.html`, nunca pasta `en/` separada,
pra nao misturar as duas convencoes que a etapa 3 original ja
proibia.

Autoriza a execucao da traducao do README raiz especificamente,
`README.md` para `README.en.md`, seguindo o glossario ja fechado na
etapa 2. Nao autoriza traduzir nenhum outro arquivo da categoria
usuario final ainda, `docs/` inteiro, `instalar.py`, `instalar_gui.py`
e `installer-ui/` continuam pendentes de decisao futura especifica.
