---
id: SPEC-032
titulo: Fundamentos do discovery, causa raiz e descoberta de configuracao pelo IDE
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-032-fundamentos-discovery-microservicos.md (este arquivo, registro de discovery)
  - Nenhum arquivo de codigo criado ainda, esta SPEC nao autoriza implementacao
---

## Objetivo

Registrar a base de todo o discovery da Fase 6, squad-agentic-builder pra
sistema em microservicos. Esta SPEC e fundacao, as SPECs 033 a 042
dependem do que esta registrado aqui, causa raiz, respostas literais do
discovery e o unico fato tecnico ja fechado com verificacao real, item A,
descoberta de configuracao pelos dois clientes de IDE que o produto
precisa suportar.

Esta SPEC nao autoriza implementacao nenhuma.

## Causa raiz, reformulada durante o discovery

A pergunta original trazida pelo usuario foi sobre como manter o motor da
Fabrica, `.squad-consultor/`, compartilhado entre varios repositorios de
aplicacao em vez de copiado em cada um. Investigacao guiada por perguntas
de discovery revelou que essa nao e a causa raiz real.

A causa raiz e que o modelo de dados inteiro do produto, `DOMINIOS.yaml`,
`LEDGER.jsonl`, guardrails, cards, foi desenhado assumindo implicitamente
que uma squad cobre exatamente um repositorio git. O mercado alvo do
usuario, times que operam em microservicos, tem uma squad cuidando de um
produto so, mas esse produto e fisicamente composto por varios
microservicos, cada um com o proprio repositorio git e a propria esteira
de build. A unidade real de trabalho da squad precisa evoluir de
"repositorio" pra "produto", com repositorio virando detalhe de onde o
codigo mora, nao a fronteira da propria squad.

## Registro do discovery, perguntas e respostas

Conduzido em duas rodadas de perguntas estruturadas, decisao registrada
literalmente como o usuario respondeu, sem reinterpretacao.

**Rodada 1**

- Dor real hoje. Resposta, nao e este projeto nem projeto monolitico, e o
  mercado, o cliente alvo em sua maioria opera em microservicos, varios
  repositorios git diferentes, entendidos como modulos de um mesmo
  sistema, porque geralmente uma squad cuida de um produto so, mas esse
  produto tem varios microservicos.
- Quem sao os donos dos varios apps. Resposta, todos do proprio usuario,
  projetos pessoais ou da mesma empresa, sem necessidade de isolamento
  entre tenants diferentes.
- Objetivo do painel consolidado. Resposta, operacional, quer trabalhar
  dali mesmo, criar e mover artefato a partir de um lugar so, nao so
  visibilidade passiva.
- Escala e prazo. Resposta, pode crescer bastante, dezenas de
  repositorios ou mais, desenho precisa aguentar essa escala desde o
  inicio.

**Rodada 2**

- Formato do workspace de trabalho. Resposta, um hub com todos os
  microservicos clonados lado a lado, uma sessao de IA enxergando todos
  ao mesmo tempo.
- Guardrail por microservico ou compartilhado. Resposta, guardrail
  compartilhado, uma config so valendo pra todos os microservicos do
  produto, nao copia por repositorio.
- Existencia de caso concreto. Resposta, existem varios sistemas reais em
  microservicos no mercado alvo, mas o codigo real nao esta disponivel
  nesta sessao porque o produto esta sendo construido fora de um cliente
  real no momento. Usuario topou especificar e construir aplicacoes
  simuladas pra validar o desenho, ver SPEC-041.
- Onde mora o cerebro da squad. Resposta, um repositorio hub dedicado so
  pro cerebro da squad, sem codigo de producao nele.

**Rodada 3, insumo adicional**

Usuario alertou que o produto nao pode ser desenhado so contra Claude
Code, a empresa usa GitHub Copilot como cliente principal, so parte do
time tem licenca de Claude. Isso forcou verificar o item A abaixo contra
os dois clientes, nao so um.

## Item A, fechado, descoberta de configuracao pelo IDE

Unico item do discovery totalmente fechado com fato verificavel, nao
suposicao, contra os dois clientes de IA que o produto precisa suportar.

### Achado, Claude Code

Pesquisa conduzida contra documentacao oficial do Claude Code, arquivos
`skills.md`, `sub-agents.md`, `settings.md`.

- `.claude/settings.json` carrega so do diretorio exato onde a sessao
  comeca, sem heranca de pasta pai nem de subpasta.
- `.claude/agents` e descoberto caminhando pra cima a partir de onde a
  sessao comeca ate a raiz do repositorio, com um caso documentado
  adicional de agente de subprojeto aninhado tambem sendo descoberto.
- `.claude/skills` carrega na abertura da sessao so olhando pra cima, do
  ponto de abertura ate a raiz. Skill numa subpasta abaixo do ponto de
  abertura nao carrega no inicio da sessao, so passa a existir depois que
  o Claude le ou edita algum arquivo daquela subpasta, comportamento sob
  demanda, nunca automatico na abertura.
- Multiplos `.git` aninhados na mesma arvore de pastas nao interferem na
  descoberta de configuracao do Claude Code, e assunto do git em si, nao
  da ferramenta.

### Achado, GitHub Copilot, VS Code

Pesquisa conduzida contra documentacao oficial da Microsoft e do VS Code,
mais dois issues publicos abertos no repositorio `microsoft/vscode`,
numero 294130 e 264837, que documentam comportamento real onde a
documentacao formal e omissa.

- A raiz de descoberta e exatamente a pasta aberta como workspace no VS
  Code, nunca o repositorio git mais proximo nem o diretorio de onde o VS
  Code foi iniciado por fora.
- Abrir uma pasta pai que contem o hub como subpasta nao funciona, o
  Copilot Chat nao ve `.github/copilot-instructions.md` de uma subpasta
  se a raiz do workspace estiver acima dela. Nao existe fallback sob
  demanda equivalente ao das skills do Claude Code.
- Existe a configuracao `chat.useCustomizationsInParentRepositories`, mas
  ela anda na direcao contraria do caso hub e spokes, ela sobe procurando
  um `.git` pai a partir da pasta aberta, nao desce procurando
  repositorio filho.
- Workspace multi raiz, arquivo `.code-workspace` somando o hub como uma
  das pastas, tecnicamente ve os arquivos do hub, mas mistura instrucao
  de toda pasta do workspace sem isolamento por repositorio. Um usuario
  pediu exatamente isolamento de instrucao por repositorio em workspace
  multi raiz no issue 294130, e a equipe do VS Code fechou o pedido como
  not planned, sem prometer suporte.
- O campo `applyTo` de `.instructions.md` restringe por padrao de caminho
  de arquivo dentro da mesma raiz de workspace, mas nao isola por
  repositorio dentro de um workspace multi raiz, mesma limitacao
  confirmada no issue 294130.
- Nao existe documentacao publica sobre o efeito especifico de `.git`
  aninhado, hub com spoke aninhado dentro tendo `.git` proprio, sobre a
  descoberta de customizacao do Copilot. Marcado como risco residual,
  ver SPEC-041.

### Conclusao do item A

Os dois clientes convergem pra mesma exigencia, a sessao de IA, seja
Claude Code ou GitHub Copilot, precisa abrir com o diretorio de trabalho
exatamente na raiz do repositorio hub, nunca numa pasta acima dele. O
Copilot e mais rigido que o Claude Code nesse ponto, sem nenhum fallback
sob demanda, falha silenciosa completa se a raiz estiver errada.

## Modelo de pasta resultante

```
hub-squad/                      raiz de abertura da sessao de IA
  .claude/
    skills/vic-pm ... vic-qa    carregam completos, cwd exato bate com a raiz
    agents/agente-vic-reviewer  agente isolado
  .github/                      equivalente Copilot, mesma raiz exata
  .squad/
    management/LEDGER.jsonl     ver SPEC-035
    management/DOMINIOS.yaml    ver SPEC-035
    code_review/guardrails/     ver SPEC-037
  .gitignore                    ignora cada pasta de spoke, hub nunca rastreia
                                 conteudo interno de um repositorio que ja
                                 tem dono proprio
  servico-pagamento/            git proprio, spoke aninhado
  servico-catalogo/             git proprio, spoke aninhado
  servico-notificacao/          git proprio, spoke aninhado
```

## SPECs derivadas

Esta SPEC e a fundacao. Cada SPEC seguinte da Fase 6 cobre uma decisao
fechada, nunca mais de uma, e referencia esta SPEC pro contexto e pro
modelo de pasta.

- SPEC-033, vocabulario e taxonomia.
- SPEC-034, convivencia com o modelo de repositorio unico.
- SPEC-035, schema de `DOMINIOS.yaml` e `LEDGER.jsonl`, dimensao servico.
- SPEC-036, mecanismo do hook de guarda entre spoke e hub.
- SPEC-037, distribuicao de guardrail compartilhado pra CI de cada spoke.
- SPEC-038, fluxo de montagem, montar hub e registrar spoke.
- SPEC-039, board multi repositorio, GitHub e Jira.
- SPEC-040, validador de squad hub e spokes.
- SPEC-041, fixture de simulacao pra validar o desenho na pratica.
- SPEC-042, extensao de VS Code companheira, trilha separada.
- SPEC-043, migracao de squad existente de repositorio unico pra hub e
  spokes, escopo confirmado pelo usuario depois da primeira rodada de
  registro, nao deixar fora desta lista de novo.

## Limites

- Esta SPEC nao autoriza criar nenhum arquivo de codigo novo.
- Nao decide vocabulario, schema, mecanismo nem fluxo, cada um tem SPEC
  propria.

## Criterio de Saida desta Fase de Discovery

- Todas as SPECs derivadas listadas acima existem e estao registradas no
  indice.
- Risco residual do Copilot com `.git` aninhado validado empiricamente
  via SPEC-041, ou aceito explicitamente como risco pelo usuario, mesmo
  padrao de decisao que SPEC-007 registrou pro caso do PMD.
