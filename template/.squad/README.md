# Squad Agentica -- Modelo de Operacao

Este documento descreve o modelo de squad agentica deste repositorio para leitores
humanos. O que ele e, o que resolve, como resolve e quais limitacoes de ambiente ele
assume. Este repositorio e o campo de prova, o objetivo e validar o modelo em projeto
real antes de propo-lo em ambiente corporativo restrito. O registro historico de como o
modelo evoluiu vive nos anexos da secao 13.

Esta squad, cinco personas descritas na secao 1, e o produto que a Fabrica do
repositorio `squad-agentic-builder` constroi, agente `squad-montador`, `scripts/squad_builder.py`.
Este documento descreve como a squad opera depois de construida, nunca como ela e
construida, isso mora em `docs/ARCHITECTURE.md` do repositorio `squad-agentic-builder`, fora
desta squad ja instanciada, sem caminho relativo daqui porque a squad instanciada vive
em outro repositorio, sem relacao de pasta com a Fabrica que a gerou.

## 1. O que e

Uma squad de cinco personas especializadas de IA, PM, Tech Lead, Dev, Revisor e QA, que
desenvolve software dentro de um assistente de codigo baseado em chat, hoje o Claude
Code. Tres personas, PM, Tech Lead e Dev, sao skills de adocao que a sessao encarna.
Duas, Revisor e QA, sao personas delegadas que executam como agentes isolados lancados
por skill lancadora. Cada persona tem dominio de pastas, proibicoes e fluxo proprios. O processo inteiro, estado, fronteiras, transito e identidade, vive em
arquivos versionados no proprio repositorio e e verificado por ferramentas
deterministicas no commit e no CI. Nao existe servico rodando, o repositorio e o
sistema.

## 2. Ambiente alvo e limitacoes assumidas

O modelo foi desenhado para o ambiente mais restrito, o corporativo. As limitacoes
abaixo sao premissas de projeto, nao acidentes.

| Limitacao | Por que existe | Consequencia de design |
|---|---|---|
| Sem API key de LLM | Politica de seguranca corporativa | Nao ha agente residente nem chamada programatica de modelo. Tudo roda como sessao de chat |
| Sem LLM local | Restricao de infraestrutura e compliance | Nao ha roteador semantico executavel. Roteamento probabilistico de persona foi abolido |
| Sem framework de orquestracao | AutoGen, CrewAI e similares exigem runtime e chaves | A orquestracao e o proprio repositorio, skills nativas, arquivos de estado e git |
| Somente git e Python garantidos | Minimo comum de qualquer maquina de desenvolvimento | Determinismo vem de validador e hooks de git, instalados automaticamente pela pipeline de instanciacao, ver secao 9, nunca de framework externo |

Extensoes toleraveis quando a dor justificar, SQLite local e servicos em container via
Podman, Redis, Mongo e afins. Nenhuma esta em uso hoje. O criterio de adocao esta na
secao 11.

## 3. O que o modelo resolve e como

| Problema recorrente de squad agentica | Mecanismo do modelo | Onde esta |
|---|---|---|
| Regra citando artefato que nao existe, drift de ponteiro | Validador deterministico reprova no commit e no CI | `{{DIR_TOOLS}}squad_validator.py` |
| Estado espalhado e defasado entre sessoes | Blackboard em texto estruturado versionado | `DOMINIOS.yaml` e `LEDGER.jsonl`, secao 6 |
| Roteamento de persona por inferencia, disparo acidental | Invocacao explicita por skill nativa com contrato de adocao | `{{DIR_SKILLS}}`, secao 4 |
| Duas personas colidindo na mesma arvore git | Commit por dominio, guarda de staging e worktree para paralelo | Secao 8 |
| Acao sem rastro, auditoria impossivel | Ledger com id, origem, destino, tipo e status por item | Secoes 6 e 7 |
| Contexto perdido no fim da sessao | Checkpoint obrigatorio no ledger antes de encerrar | Toda skill, secao 6 |
| Organizacao virando o proprio produto | Criterio de validacao amarrado a entrega de produto | Secao 12 |

## 4. Personas e invocacao

| Skill | Persona | Dominio nuclear | Missao |
|---|---|---|---|
| `/Vic-pm` | Vic, Staff Data PM | `.squad/planning/`, `ROADMAP.md`, Issues | Discovery na esteira Medalhao, backlog cirurgico, unica que da Done |
| `/Vic-arch` | Vic, Tech Lead e Arquiteto | `{{DIR_DOCS_ARCH}}`, `.squad/management/` | Fiscal das Catracas, arquitetura, auditoria e merge |
| `/Vic-dev` | Vic, Engenheiro | {{#if_hub}}Repositorios spoke{{else}}`{{DIR_SRC}}`{{/if_hub}} | TDD, API-First headless, emuladores, tipagem forte |
| `/Vic-reviewer` | Vic, Revisor | `.squad/code_review/` | Concorrencia, DoD, auditor AST, laudos TD |
| `/Vic-qa` | Vic, SDET | `.squad/qa/`, `docs/user/` | Caos, contrato, black-box, cego para src por metodo |

Ferramenta auxiliar, `board_sync.py` atualiza o Board somente sob autoridade
da Vic-pm.

Contrato de invocacao. Invocacao somente explicita da skill ou mencao direta ao nome,
inferencia por palavra-chave e proibida. Vic-pm, Vic-arch e Vic-dev sao
adocao, a sessao encarna a persona. Vic-reviewer e Vic-qa sao delegacao, a skill
homonima lanca o agente isolado de `{{DIR_AGENTS}}` com metodo versionado em METODO.md
no dominio da persona. Uma persona por sessao ou por segmento explicito, com
encerramento declarado. Cada SKILL em `{{DIR_SKILLS}}` carrega o proprio contrato,
dominio e fluxo. Este
resumo nao o substitui.

## 5. Fluxo de trabalho

1. Vic-pm lapida a especificacao e grava handoff para Vic-arch.
2. Vic-arch opera a Catraca de DoR. Barrou, volta com registro de barragem. Passou,
   handoff para Vic-dev.
3. Vic-dev implementa com TDD e grava handoff para Vic-reviewer.
4. Vic-reviewer, executando como agente isolado lancado pela skill lancadora,
   reprova de volta para Vic-dev com laudo TD, ou aprova para Vic-arch.
5. Vic-arch audita a revisao e faz o merge, Catraca 4. Grava handoff para Vic-qa.
6. Vic-qa, executando como agente isolado lancado pela skill lancadora, reprova para
   Vic-dev com logs, ou aprova para Vic-pm.
7. Vic-pm da o Done definitivo e fecha a Issue.

Todo transito e uma linha no ledger, nunca pasta de fila nem mensagem solta. Na
delegacao, a linha e gravada pelo orquestrador da sessao a partir da proposta do agente.
As catracas de fase estao normatizadas em `{{PATH_QUALITY_GATES}}`.

## 6. Plano de estado

O estado compartilhado vive em `.squad/management/`, versionado e revisavel em diff.

**`DOMINIOS.yaml`** e a fonte unica de propriedade de caminho. Casamento por prefixo
mais longo. Caminho sem dono e terra de ninguem e exige marcador `[estrutural]` no
commit. A tabela da secao 10 e o espelho humano.

**`LEDGER.jsonl`** e o registro vivo de transito. Uma linha JSON por item.
- Campos obrigatorios `id`, `tipo`, `status`, `de`, `para`, `data`, `titulo`. Opcionais
  `caminhos`, `ref`, `detalhe`.
- `id` segue `SQ-NNN`, sequencial global, imutavel. `tipo` e um de `handoff`,
  `intervencao`, `barragem`, `decisao`, `checkpoint`. `status` e um de `aberto`,
  `em-execucao`, `fechado`, `obsoleto`. `de` e `para` usam o slug da persona, `squad` ou
  `humano`. `data` usa AAAA-MM-DD.
- Item novo entra por append. Mudanca de status edita a propria linha. Id duplicado e
  sinal de merge de worktrees a resolver, e o validador reprova ate resolver.
- Todo caminho em `caminhos` de linha aberto ou em-execucao precisa existir, salvo
  sufixo ` (planejado)`. Linha fechada ou obsoleta e registro do passado e fica isenta,
  registro nao se reescreve.
- O arquivo e ASCII puro, LF e newline final, sem linha em branco. Linha gravada e
  historia, id, tipo, de, para, data e titulo nunca mudam e delecao e proibida. A
  checagem de append-only compara a arvore com a versao de HEAD.
- Agente delegado nunca escreve o ledger. Ele propoe a linha no relatorio final, o
  orquestrador atribui o proximo id livre, grava por append e roda o validador dedicado
  `.squad/management/tools/ledger_validator.py`.
- Crescimento tem valvula. `python .squad/management/tools/ledger_expurgo.py` com corte
  AAAA-MM-DD move linha fechada ou obsoleta anterior ao corte para o arquivo morto
  `LEDGER_ARQUIVO.jsonl`, congelado por inteiro. A uniao dos dois arquivos preserva a
  sequencia de ids e o validador cobra as duas metades. Quem roda e o orquestrador, que
  registra a operacao como linha de decisao. Detalhe em ADR-004.

**Checkpoint de sessao.** Antes de encerrar a sessao ou perto do esgotamento de
contexto, a persona ativa grava no ledger a linha ou atualizacao que reflete o ponto
real do trabalho. Sessao que termina sem checkpoint deixa a squad cega.

## 7. Registro de identidade

| Familia | Uso | Estado |
|---|---|---|
| `SQ-NNN` | Linhas do ledger, transito e decisao | Ativa |
| `TD_00N` | Laudos de divida tecnica do Revisor | Ativa |
| `ADR-00N` | Decisoes de arquitetura | Ativa |
| `BARRAGEM_<issue>_<data>` | Bloqueios de catraca | Ativa |
| `F<N>-*` | Especificacoes de Feature | Ativa |
| `CA-NN` | Criterios de aceite do QA | Ativa |
| `H-0N` | Handoffs antigos | Encerrada, absorvida pelo ledger |

Todo artefato das familias TD, ADR e BARRAGEM nasce com as linhas Autor e ID no
cabecalho, verificadas pela checagem identidade do validador, e com linha correspondente
no ledger. Identidade nunca entra em metadata de commit, o autor do commit e a pessoa.
Coautoria de agente e decisao em aberto do Tech Lead.

## 8. Disciplina de git

- Commit por dominio. `git add -A` e proibido, cada persona adiciona apenas os proprios
  caminhos.
- Commit que cruza dominios de personas diferentes exige marcador `[handoff]`,
  `[intervencao]` ou `[estrutural]` na mensagem. A guarda de staging,
  `staging_guard.py`, roda como hook `commit-msg` e reprova sem o marcador.
  So pega o cruzamento quando os dois dominios sao staged juntos no mesmo
  commit, commit por dominio, o padrao recomendado nesta mesma secao, nao
  aciona a guarda, a exigencia nesse caso vem do campo `caminhos` da linha
  de ledger do handoff, nao do hook.
- Sessao paralela de persona usa worktree dedicado, protocolo em
  `{{PATH_PROTOCOLO_WORKTREES}}`. Trabalho serial fica na arvore principal.
- Caminho citado e contrato. Commit que move ou renomeia caminho citado por regra viva
  corrige a regra no mesmo commit, Catraca 4.

## 9. Validacao mecanica

`python .squad/management/tools/squad_validator.py` roda como hook `pre-commit` e como
step bloqueante do quality gate. Checagens, caminhos citados existem, schema do mapa de
dominios, casamento entre personas, skills e agentes executores, corrupcao de prefixo
numerico, BOM e ASCII puro nos arquivos vivos. A checagem do ledger e delegada ao modulo
dedicado `.squad/management/tools/ledger_validator.py`, camadas de bytes, schema,
sequencia continua de ids e append-only contra HEAD, com testes do ledger {{#if_hub}}rodando no quality gate.{{else}}com os testes
em `tests/` rodando no quality gate.{{/if_hub}}

Os dois hooks, `pre-commit` rodando `squad_validator.py` e `commit-msg` rodando
`staging_guard.py`, sao gravados nativamente pelo estagio `install_hook` do construtor
deterministico da Fabrica, `scripts/squad_builder.py`, agente `squad-montador`, sem
depender de pacote externo, so git e python. O destino real e sempre perguntado ao proprio git, `git rev-parse
--git-path hooks`, entao respeita `core.hooksPath` quando a empresa ja centraliza hooks
por politica corporativa, nao assume `.git/hooks` as cegas. Instalados automaticamente sempre que o
alvo ja e raiz de repositorio git no momento da instanciacao. Squad instanciada antes
do `git init`, ou cujo `.git` viva num diretorio pai, monorepo por exemplo, fica sem
hook ativo, reinstanciar por cima de uma squad ja em uso real reescreve o template
inteiro e nao e seguro so pra religar o hook. Nesse caso, copie
`.squad/management/tools/squad_validator.py` e `staging_guard.py` a mao pra
`.git/hooks/pre-commit` e `.git/hooks/commit-msg` respectivamente, mesmo formato que o
construtor geraria, ou peca ajuda ao `squad-triagem`. Hook ja existente no alvo, gravado
por outra ferramenta, nunca e sobrescrito pelo construtor.

## 10. Mapa de dominio, espelho humano

| Caminho | Dono | Conteudo |
|---|---|---|
| {{#if_hub}}Repositorios spoke{{else}}`{{DIR_SRC}}`{{/if_hub}} | Vic-dev | Codigo de producao, testes e emuladores |
| `.squad/planning/` | Vic-pm | Regras de negocio e recorte de escopo |
| `.squad/management/` | Vic-arch | Estado da squad, catracas, barragens |
| `.squad/code_review/` | Vic-reviewer | Divida tecnica e ferramental de qualidade |
| `.squad/qa/` | Vic-qa | Mocking, caos, contrato e validacao black-box |
| `{{DIR_DOCS_ARCH}}` | Vic-arch | Arquitetura, referencia binaria e governanca |
| `{{DIR_DOCS_FEATURES}}` | Vic-pm com Vic-arch | SDD e SDA por Feature |
| `docs/user/` | Vic-qa | Documentacao do jogador |
| `ROADMAP.md` | Vic-pm | Epicos e Features |
| `{{DIR_SKILLS}}`, `{{DIR_AGENTS}}` | Vic-arch | Constituicao e personas |

Divergencia entre esta tabela e `DOMINIOS.yaml` se resolve a favor do YAML.

## 11. Extensoes e criterio de adocao

- **SQLite** entra somente se o ledger precisar de consulta relacional ou de
  concorrencia de escrita alem do que texto append-only, um objeto JSON por
  linha, suporta sob o merge padrao do git. Quando entrar, sera
  derivado do texto versionado, nunca a fonte, para preservar revisao por diff.
- **Servicos em Podman**, Redis, Mongo e afins, entram por necessidade do produto ou de
  volume de dados, nunca para o estado da squad.
- Toda adocao de extensao entra como linha tipo decisao no ledger e atualiza este
  documento no mesmo commit.
- **Fronteira com a camada global.** O ferramental de organizacao da squad, validador
  de estado, validador do ledger, expurgo e guarda de staging, e mecanismo do modelo e
  nao do produto. O plano registrado em ADR-004 e migra-lo em sessao futura para as
  skills globais do kit do squad-agentic-builder, ficando neste repositorio somente a
  configuracao local. Nenhuma migracao acontece sem linha de decisao no ledger.

## 12. Criterio de validacao do modelo

O modelo se considera comprovado quando um ciclo completo de produto roda inteiro sob a
mecanica. Invocacao por skill, transito e checkpoint no ledger, commits de dominio unico
passando na guarda sem marcador, validador e suite verdes, sem nenhum bypass manual.
Ate la, e prototipo.

## 13. Como instanciar o modelo em outro repositorio

Kit minimo, oito pecas.

1. `{{DIR_SKILLS}}` com uma skill por persona. Persona de adocao leva o contrato no
   proprio SKILL.md. Persona delegada leva skill lancadora, agente executor em
   `{{DIR_AGENTS}}` e METODO.md no dominio dela.
2. `{{PATH_DOMINIOS}}` com o mapa de dominio do novo repositorio.
3. `{{PATH_LEDGER}}` iniciado com uma linha de decisao de adocao.
5. As ferramentas de `.squad/management/tools/`, validador de estado, validador dedicado
   do ledger com os testes e guarda de staging, ajustando o conjunto de arquivos
   escaneados.
6. Secao de orquestracao no arquivo de regras do assistente.

## 14. Historico e anexos

O historico de como o modelo chegou ate aqui nao mora neste documento.

- `.squad/management/HANDOFFS.md`, anexo historico dos itens H-01 a H-05.
- `.squad/management/ADR-001-ORGANIZACAO-DOCS.md`, decisao sobre organizacao de docs.
- `{{PATH_LEDGER}}`, linhas tipo decisao com cada mudanca de processo.
- Historico de versao das catracas na secao de log do `{{PATH_QUALITY_GATES}}`.
