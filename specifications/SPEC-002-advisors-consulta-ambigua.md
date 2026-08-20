---
id: SPEC-002
titulo: mecanismo de consulta ao ADVISORS.yaml e o protocolo de conflito no agente de guardrails ficam indefinidos ou contraditorios
severidade: bloqueante
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-18
arquivos_afetados:
  - template/.claude/agents/agente-brad-reviewer-guardrails.md (linhas 4, 11 a 14, 49 a 61, 65 a 67, 80, 81 a 94)
  - template/.squad/integration/ADVISORS.yaml (campo binding_kind, preferencia por agent)
  - template/.squad/code_review/report/README.md (convencao de nome de arquivo por id do ledger)
---

## Sintoma

Simulei dois cenarios seguindo a prosa do agente ao pe da letra, um
com capability presente e binding preenchido sem conflito, outro com
capability presente e binding preenchido em conflito com a regra que a
skill ia construir. Nenhum dos dois consegue ser seguido sem ambiguidade
real de execucao.

Ponto 1, linha 53, "Capability com binding preenchido, consulte antes de
fixar a regra". O texto nunca diz o que significa mecanicamente
consultar. O frontmatter do agente, linha 4, declara
`tools: Read, Grep, Glob, Bash, Write`, sem nenhuma ferramenta de
invocar outro agente ou skill, enquanto `ADVISORS.yaml` declara
preferencia por `binding_kind: agent`. Um agente real chegando nessa
linha nao tem instrucao suficiente para decidir a proxima acao
concreta.

Ponto 2, linhas 54 a 56, "PARE aquela skill especifica, registre o
conflito no relatorio e pergunte ao usuario como agir antes de
prosseguir". Essa frase le se como pausa sincrona dentro da propria
execucao do agente isolado. Isso contradiz os proprios quatro casos de
linha de ledger definidos nas linhas 81 a 93 do mesmo arquivo. O caso 2,
linhas 87 a 89, so e alcancavel se a resposta do usuario ja tiver sido
obtida dentro da mesma rodada. O caso 4, linhas 92 a 93, descreve
exatamente o oposto, resposta ainda nao obtida, como desfecho valido da
mesma rodada. O contrato de entrada, linhas 11 a 14, so recebe lista de
skills e tipo de projeto, nenhum campo carrega uma decisao previa do
usuario sobre aquela capability especifica. As duas leituras da linha
55, travar esperando resposta ao vivo ou so anotar a pendencia e
seguir, sao ambas defensaveis e levam a comportamento diferente.

Ponto 3, linhas 65 a 67, o report em `.squad/code_review/report/`
precisa ser nomeado conforme o README da pasta, que amarra o nome ao id
real do item do ledger. A linha 80 e 94 deixam claro que o id real so e
atribuido pelo orquestrador depois que recebe o relatorio do agente. O
agente precisa gravar o report durante a propria execucao, antes de
existir id real, e o texto nunca diz que nome usar nesse meio tempo.

Confirmado tambem que essa logica nunca rodou contra dado real, os seis
`ADVISORS.yaml` do repositorio, template e as cinco squads instanciadas
existentes, nao tem nenhuma capability com `binding` preenchido nem com
`brad-reviewer` em `allowed_callers`.

## Causa raiz

A prosa do agente foi escrita e revisada sem nunca ser exercitada contra
um cenario real de execucao, e trata "consultar um advisor" e
"perguntar ao usuario" como acoes triviais sem definir o mecanismo
concreto disponivel dentro do proprio toolset declarado no frontmatter.

## Comportamento esperado

O agente precisa ter, para cada situacao prevista na prosa, uma acao
mecanica executavel com as ferramentas que ele de fato possui, Read,
Grep, Glob, Bash, Write, sem depender de invocar outro agente nem de
receber resposta sincrona de um humano dentro da propria execucao.

## Plano de correcao

1. Definir explicitamente o que significa consultar um binding
   preenchido usando so as ferramentas disponiveis. Como a maioria
   dos agentes e skills externos a squad atua apenas gerando
   relatorios, a integracao no momento sera estritamente para
   consulta passiva quando necessario. O agente le a doutrina,
   relatorio ou output referenciado via `Read`, seguindo o padrao
   ja usado no exemplo `notes` de `python-clean-code-solid`. Nao e
   necessario ampliar o frontmatter com ferramentas de invocacao
   ativa neste momento.
2. Redesenhar o protocolo de conflito para nao depender de pausa
   sincrona dentro da execucao isolada. Modelo recomendado, o agente
   sempre encerra a rodada no caso 4, registra o conflito e a pergunta
   no relatorio, nunca trava esperando resposta. O caso 2 passa a
   descrever uma segunda rodada, iniciada pelo orquestrador depois que o
   usuario respondeu numa interacao anterior, com o contrato de entrada
   do agente ganhando um campo opcional para carregar essa decisao
   previa, por exemplo `decisoes_previas` associando capability a
   decisao do usuario.
3. Atualizar `guardrails-setup/SKILL.md` passo 6 para casar
   explicitamente com o novo protocolo, deixando claro que quem
   pergunta ao usuario e sempre o orquestrador, nunca o agente isolado.
4. Resolver o nome do report gravado antes do id real existir. Opcoes,
   usar um nome temporario deterministico como
   `PENDENTE-<timestamp-ou-hash-do-contexto>.md` que o orquestrador
   renomeia ao atribuir o id real, ou documentar explicitamente esse
   caso no README de `.squad/code_review/report/`.
5. Fundir as duas tabelas de decisao do arquivo, a do estado da
   consulta ao ADVISORS antes de construir, linhas 49 a 53, e a do
   resultado a propor no final, linhas 81 a 93, numa unica arvore de
   decisao explicita, para eliminar a leitura de que sao quatro casos
   quando na verdade sao dois conjuntos de quatro.
6. Documentar explicitamente, em `agente-brad-reviewer-guardrails.md` e
   em `ADVISORS.yaml`, que a leitura passiva do passo 1 e a forma de
   consulta valida hoje porque nenhum binding real existe ainda no
   repositorio, e nao uma decisao permanente de que a squad nunca
   interage com agente externo. Ver secao "Decisao de escopo" abaixo,
   nenhuma linguagem final deve dar a entender que integracao ativa com
   advisor externo esta descartada.

## Decisao de escopo

O produto final precisa manter em aberto a integracao ativa com
advisor externo, `binding_kind: agent`, mesmo que a correcao deste
SPEC nao implemente o mecanismo agora. Motivo, a promessa de squad
agentica que conversa com a camada global corporativa e parte do valor
de venda do projeto, declarar que a squad nunca fala com agente
externo derruba essa promessa.

Escopo desta correcao, o lado de consumo, como
`agente-brad-reviewer-guardrails` le o resultado de uma consulta,
sempre `Read` de um artefato ja materializado no caminho que `notes`
referencia. Essa parte e forward compatible por construcao, nao
importa se o artefato foi escrito a mao numa pasta de doutrina local
ou gerado por uma invocacao real de agente externo, o agente isolado
consome do mesmo jeito.

Fora do escopo desta correcao, deliberadamente adiado, o lado de
producao, quem dispara a invocacao real do advisor externo quando
`binding_kind` vier preenchido como `agent` pela camada corporativa, e
onde grava o resultado pro caminho que `notes` vai referenciar. Melhor
palpite hoje, isso cai no orquestrador, `guardrails-setup`, que roda na
sessao principal com toolset mais amplo, antes de lancar o agente
isolado, mas essa peca so deve ser desenhada de verdade quando existir
um binding real pra desenhar contra, desenhar sem esse dado concreto
hoje seria especular.

Registrar isso como item de backlog rastreado, nao deixar cair. Ver
[specifications/README.md](README.md).

## Criterios de aceitacao

- Reler o arquivo revisado como se fosse o agente executando os dois
  cenarios deste documento, sem encontrar nenhum ponto onde falte
  instrucao concreta usando so o toolset declarado no frontmatter.
- `guardrails-setup/SKILL.md` e `agente-brad-reviewer-guardrails.md`
  concordam explicitamente sobre quem pergunta ao usuario e quando.
- Pelo menos uma capability de exemplo em algum `ADVISORS.yaml` de
  fixture ou squad de teste com `binding` preenchido e
  `brad-reviewer` em `allowed_callers`, para permitir testar o fluxo
  real pelo menos uma vez, manual ou automatizado.
- README de `.squad/code_review/report/` cobre explicitamente o nome de
  arquivo antes do id real existir.
- Nenhum arquivo tocado por esta correcao afirma ou da a entender que a
  squad nunca interage com advisor externo. A linguagem final descreve
  o mecanismo de hoje como leitura passiva de artefato ja materializado,
  e menciona explicitamente que a producao ativa desse artefato para
  `binding_kind: agent` fica para quando existir binding real, sem
  fechar a porta.

## Resolucao

Corrigido por reescrita de prosa nos tres arquivos afetados, sem
mudanca de codigo Python, e validado por simulacao manual completa, os
seis passos do plano em ordem.

Passo 1, mecanismo de consulta definido. `agente-brad-reviewer-guardrails.md`
linhas 51 a 85 agora descrevem quatro ramos exaustivos e mutuamente
exclusivos, capability ausente, binding nulo, binding preenchido sem
decisao previa, binding preenchido com decisao previa. Consultar,
ramo 3, agora significa explicitamente `Read` do artefato no caminho
que `notes` referencia, nunca invocacao de outro agente, alinhado ao
toolset real do frontmatter.

Passo 2, protocolo de conflito redesenhado sem pausa sincrona.
Contrato de entrada, linhas 11 a 16, ganhou o campo opcional
`decisoes_previas`. Ramo 3 com conflito sempre termina a rodada
registrando pendencia, nunca trava. Ramo 4 consome uma decisao ja
recebida de rodada anterior. `guardrails-setup/SKILL.md` passo 4 a 6
deixa explicito que so o orquestrador pergunta ao usuario, nunca o
agente isolado, e como relancar a segunda rodada.

Passo 3, `guardrails-setup/SKILL.md` atualizado nos mesmos passos 4 a
6, aproveitei pra corrigir de passagem a numeracao que pulava do item
3 pro 5 no arquivo original, sem relacao com este SPEC mas trivial o
bastante pra nao abrir unidade de trabalho separada.

Passo 4, nome do report resolvido. `agente-brad-reviewer-guardrails.md`
linhas 92 a 101 definem o nome temporario `PENDENTE-<slugs>.md`.
`.squad/code_review/report/README.md` reescrito, cobre esse nome
temporario, o momento da renomeacao pelo orquestrador, e deixa de
escopar a pasta so pro `agente-brad-reviewer`, agora cobre os dois
agentes isolados do revisor.

Passo 5, as duas tabelas fundidas. Os quatro ramos da secao de consulta,
linhas 53 a 78, e os quatro desfechos da linha de ledger, linhas 115 a
132, agora sao a mesma arvore, citada explicitamente como "mesma
numeracao" no texto, elimina a leitura de que existiam quatro casos
soltos quando eram dois conjuntos de quatro.

Passo 6, porta mantida aberta. Nota adicionada ao final da secao de
consulta, `agente-brad-reviewer-guardrails.md` linhas 80 a 85, e ao
comentario de `binding_kind` em `ADVISORS.yaml`, deixando explicito que
a leitura passiva e o mecanismo de hoje, nao uma renuncia permanente a
integracao ativa. Item de backlog rastreado em
[specifications/README.md](README.md).

### Simulacao manual contra fixture real

Nenhum `ADVISORS.yaml` do repositorio tinha capability com `binding`
preenchido e `brad-reviewer` em `allowed_callers`, entao criei uma pra
testar de verdade. Instanciei uma squad `java_backend` fresca em
`scratch/audit_java_backend` a partir do template ja corrigido,
`squad_validator.py` deu 8 verificacoes limpas depois. Adicionei a
capability `java-archunit-modernidade` em
`scratch/audit_java_backend/.squad/integration/ADVISORS.yaml`,
`allowed_callers: [brad-reviewer]`, `binding` preenchido, `notes`
apontando pra `.squad/integration/doutrina/java-archunit-modernidade.md`.
YAML validado com `yaml.safe_load`, quatro capabilities carregadas
sem erro.

**Cenario A, sem conflito.** Doutrina em
`doutrina/java-archunit-modernidade.md` probe Thread direta em
producao, mesma regra 2 que `guardrails-backend-archunit-java`
realmente constroi. Seguindo o texto do agente ao pe da letra, ramo 3,
linha 59, capability presente, binding preenchido, sem
`decisoes_previas`. Le a doutrina via `Read`, linha 61. Compara com a
regra que a skill ia construir, identicas, sem conflito. Ramo "sem
conflito", linha 65, constroi normalmente, registra no `detalhe` que a
capability foi consultada. Relatorio final, ramo 1 da linha de ledger,
linha 117, tipo `handoff`. Nenhum ponto de decisao ambiguo.

**Cenario B, com conflito.** Troquei o conteudo referenciado por
`doutrina/java-archunit-modernidade-cenario-b-conflito.md`, que abre
excecao pra Thread direta em job batch legado. Mesmo ramo 3, mas a
comparacao agora acha divergencia real contra a regra 2 da skill.
Ramo "com conflito", linha 67, PARE aquela skill, nunca constroi,
registra o conflito no campo 3 do relatorio, linha 68. A rodada termina
aqui, sem esperar resposta, exatamente a instrucao da linha 71.
Relatorio final, ramo de conflito pendente, linha 130, nao propoe linha
de ledger, so reporta a pendencia. Orquestrador recebe esse relatorio,
`guardrails-setup/SKILL.md` passo 5, leva a pergunta ao usuario fora da
execucao do agente.

**Continuacao, segunda rodada.** Usuario decide `seguir-local`.
Orquestrador relanca o agente com
`decisoes_previas: {"java-archunit-modernidade": "seguir-local"}`. Ramo
4, linha 73, aplica a decisao sem perguntar de novo, constroi
normalmente, registra a decisao recebida no `detalhe`. Relatorio final,
ramo 1 da linha de ledger. Testei tambem a variante `deferir-global`,
ramo 4 nao constroi aquela skill, relatorio final cai no ramo 2 da
linha de ledger, tipo `decisao`, de e para `brad-reviewer`.

Nenhum dos quatro caminhos, incluindo a continuacao de segunda rodada,
exigiu qualquer suposicao nao escrita no texto. Os dois achados
bloqueantes originais, mecanismo de consulta indefinido e contradicao
entre pausa sincrona e os quatro casos, nao se manifestam mais na
leitura literal do arquivo corrigido.

`pytest tests/ evals/tests -q` continua 127 passaram, este SPEC nao
tocou codigo Python, so prosa de agente, prosa de skill e um README,
nenhuma suite nova se aplica.
