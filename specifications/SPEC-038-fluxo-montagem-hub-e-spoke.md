---
id: SPEC-038
titulo: Fluxo de montagem, montar hub e registrar spoke
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-038-fluxo-montagem-hub-e-spoke.md (este arquivo)
  - Fluxo 1, implementado e verificado nesta rodada, ver "Correcao de rumo, Fluxo 1 implementado" abaixo
  - agent/squad-entrevistador.agent.md (setima pergunta, Topologia, feito)
  - scripts/intake_parser.py (campo topologia_repositorio validado e injetado, feito)
  - scripts/contract.json (chave {{TOPOLOGIA_REPOSITORIO}} em required_vars, feito)
  - scripts/squad_config_constants.py (TOPOLOGIA_VALIDOS e chave em CHAVES_INJETADAS, feito)
  - scripts/squad_config_validator.py (bloco de validacao de {{TOPOLOGIA_REPOSITORIO}}, feito)
  - scripts/squad_instantiator.py (pula DIR_SRC/DIR_TESTS quando hub, mais a mecanica nova de bloco condicional {{#if_hub}}, feito)
  - prompts/nova-squad.md (campo novo no formulario, feito)
  - template/.squad/management/DOMINIOS.yaml (metadata.topologia, feito)
  - template/.squad/management/tools/squad_validator.py (checar_pontos permanece cego a topologia por decisao do dono do repositorio, fix legitimo de docs/ em checar_spokes_git mantido, feito)
  - Dezoito pontos de prosa em doze arquivos de persona e skill de ferramenta, envolvidos em {{#if_hub}}, nunca amputados, ver secao de correcao de rumo pra lista completa, feito
  - fixtures/loja-virtual/squad_config.source.json e projects/loja-virtual/ (regenerado, SPEC-045, feito)
  - skills/squad-setup/SKILL.md (dicionario de defaults sincronizado com contract.json, feito)
  - Fluxo 2, ainda nao implementado, itens abaixo continuam como estavam
  - template/.claude/skills/vic-arch/SKILL.md (referencia nova ao Fluxo 2, quando fechado, nao tocado nesta rodada)
  - template/.claude/skills/registrar-spoke/SKILL.md (novo, Fluxo 2, quando fechado)
  - template/.squad/management/tools/spoke_registrador.py (novo, Fluxo 2, script delegado, quando fechado)
---

## Objetivo

Especificar os fluxos de montagem que o modelo hub e spokes exige, o
fluxo novo assumido por padrao, montar hub, o fluxo novo de registrar
spoke, e o fluxo existente de repositorio unico, que continua disponivel
como caso especial declarado conforme a politica de SPEC-034. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md),
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) e
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md), que o Fluxo 2 abaixo
cita como o mecanismo real que ele aciona. E a SPEC de
sintese da Fase 6, deliberadamente a ultima do nucleo a fechar porque
depende de todas as anteriores.

## Fluxo 1, montar hub

Fluxo padrao assumido pelo `squad-entrevistador`, conforme a politica
fechada em [SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
hub e spokes e o caminho assumido, nao o caso especial. O alvo nao tem
`src/` nem `tests/` proprios, so `.squad/`, `.claude/` e `.github/`.
`squad-entrevistador` assume multiplos repositorios de codigo por
padrao, e so cai no Fluxo 3, repositorio unico, quando o usuario declara
isso ativamente.

## Correcao de rumo, Fluxo 1 implementado e verificado

Implementacao autorizada pelo usuario numa sessao, pausada no meio por
uma decisao arquitetural em aberto, retomada e fechada numa sessao
seguinte. Historico completo da pausa em
`specifications/historico/fase-6-microservicos.md`, aqui so o desfecho.

Rodando um hub real pela primeira vez contra `squad_validator.py`,
`checar_pontos` acusou referencias quebradas a `` `src/` ``/`` `tests/` ``
em prosa de persona, porque `squad_instantiator.py` ja tinha deixado de
criar as duas pastas pra hub, mas o texto das personas continuava
prometendo os dois caminhos sem condicao nenhuma. Duas saidas foram
levantadas na pausa, isentar `checar_pontos` por topologia, tratado como
sintoma, ou excluir `vic-dev` inteiro da instanciacao quando hub, tratado
como amputacao de squad.

Decisao final do dono do repositorio, inegociavel, doutrina Framework
versus Initializer. `template/` e o Framework, uma squad agentica coesa
que atua em conjunto, o ecossistema em volta e o Initializer. Nenhum
arquivo nuclear de persona, `vic-dev`, `vic-qa`, `vic-reviewer` e demais,
e amputado ou excluido da instanciacao por causa de topologia. A squad
nasce sempre completa, qualquer que seja a topologia.

Com exclusao fora de cogitacao, a causa raiz do lockstep quebrado exigia
templating condicional, nunca perdao do validador nem corte de arquivo.
`squad_instantiator.py` ganhou `_resolver_condicionais_hub()`, resolvendo
blocos `{{#if_hub}}texto pra hub{{else}}texto pra unico{{/if_hub}}` por
arquivo, ANTES do replace padrao de variaveis, pra que o ramo escolhido
ainda leve `{{DIR_...}}` cru pro passo seguinte tratar normalmente. Bloco
`{{else}}` e opcional. O check de token orfao no fim da instanciacao
passou a vigiar tambem marcador de bloco condicional sobrando, malformado
ou sem par no template fonte estoura a instanciacao em vez de vazar em
silencio.

Dezoito pontos de prosa em doze arquivos, achados rodando uma instanciacao
real de hub maximo contra `squad_validator.py`, nao por inspecao visual,
ganharam o bloco condicional, ramo `else` sempre com o texto original
byte a byte, conferido por instanciacao real de squad `unico` em
paralelo, ramo hub sempre generico, nunca cita caminho local que nao vai
existir,

- `template/.claude/skills/guardrails-backend-construtor/SKILL.md`
- `template/.claude/skills/guardrails-qa-k6/SKILL.md`
- `template/.claude/skills/vic-arch/SKILL.md` (dois pontos)
- `template/.claude/skills/vic-biz/SKILL.md`
- `template/.claude/skills/vic-dev/SKILL.md` (dois pontos)
- `template/.claude/skills/vic-pm/SKILL.md`
- `template/.claude/skills/vic-qa/SKILL.md` (dois pontos)
- `template/.claude/agents/agente-vic-qa.md` (dois pontos)
- `template/.claude/agents/agente-vic-reviewer-guardrails.md`
- `template/.claude/agents/agente-vic-reviewer.md`
- `template/.squad/qa/METODO.md`
- `template/.squad/README.md` (tres pontos)

`checar_pontos` voltou a ser 100% cego a topologia e implacavel com
crases, sem excecao nomeada, mesma disciplina de sempre. O fix legitimo
de ignorar `docs/` em `checar_spokes_git`, achado real e nao sintoma,
ficou como estava. `tests/test_squad_validator_hub_checks.py` teve o
teste que cobria a isencao revertida invertido pra
`test_checar_pontos_reclama_de_src_tests_mesmo_quando_hub`, provando o
comportamento cego, o teste irmao de `unico` nunca dependeu da isencao e
ficou como estava.

Verificacao de ponta a ponta, nunca so alegada, instanciacao real de hub
maximo fecha `verify` com `[OK] 11 verificacoes em 28 arquivos`, mesma
instanciacao com topologia `unico` tambem fecha limpo, e o ramo `else`
renderiza identico ao texto anterior em todos os doze pontos. Suite
completa do repositorio, `python -m pytest tests/ -q`, verde. Sete
arquivos de teste pre existentes mais dois arquivos reais fora da lista
inicial de suspeitos, `skills/squad-setup/SKILL.md` e
`fixtures/loja-virtual/squad_config.source.json`, tambem precisaram da
chave `{{TOPOLOGIA_REPOSITORIO}}`, achado rodando a suite completa antes
do fix mecanico, nao por confiar na lista da sessao anterior. `projects/loja-virtual`
regenerado por `scripts/squad_builder.py` conforme SPEC-045,
`pytest tests/test_loja_virtual_atualizada.py -q` verde.

Fluxo 3, montar squad de repositorio unico, compartilha o mesmo codigo de
`squad_instantiator.py` que o Fluxo 1, portanto tambem esta implementado
e verificado por esta mesma rodada, comportamento identico ao de sempre
confirmado byte a byte. Fluxo 2, registrar spoke, foi implementado e
validado numa rodada seguinte, ver "Fechamento, Fluxo 2 implementado e
validado" no final deste arquivo.

## Fluxo 2, registrar spoke

Fluxo novo, sem equivalente hoje. Alvo e um repositorio de codigo que ja
existe, clonado como subpasta do hub. A acao adiciona entradas em
`DOMINIOS.yaml` pro novo servico, ver SPEC-035, instala o hook de guarda
apontando pro hub, ver SPEC-036, e adiciona o spoke ao `.gitignore` do
hub. Nao cria `.squad/` nem `.claude/` dentro do spoke, o spoke fica sem
configuracao propria por design, ver SPEC-032.

Correcao de rumo, achada nesta rodada de fechamento, resolvendo a tensao
de doutrina que a secao seguinte registrava em aberto. O paragrafo acima
nunca nomeou explicitamente quem aciona o Fluxo 2, e as duas versoes
anteriores desta SPEC listavam `agent/squad-montador.agent.md` e
`scripts/squad_builder.py` em `arquivos_afetados` como se este fluxo
fosse extensao natural do agente da Fabrica que hoje monta squad,
pressupondo Fabrica sem declarar isso como decisao. Corrigido, Fluxo 2 e
operacao da camada Produto, nunca da Fabrica, acionado por `vic-arch`
dentro da propria squad ja instanciada, nunca por `squad-montador` nem
qualquer outro agente de `agent/`. Frontmatter corrigido junto, removendo
`squad-montador.agent.md` e `squad_builder.py` da lista de arquivos deste
fluxo especificamente, ambos continuam afetados so pelo Fluxo 1.

## Fluxo 3, montar squad de repositorio unico, caso especial

Fluxo identico ao `squad-montador` de hoje, comportamento sem nenhuma
mudanca, so disparado quando o usuario declara ativamente que o produto
cabe inteiro num repositorio so, conforme a politica de SPEC-034.
`scripts/squad_builder.py`, arquivo fisico, ganha um `if` novo por causa
do Fluxo 1, ver tabela de contrato abaixo, mas o ramo que este Fluxo 3
percorre continua produzindo exatamente a mesma saida de hoje, incluido
aqui so pra deixar explicito que o caminho continua existindo e
disponivel, agora como caminho declarado, nao como padrao silencioso.

## Mecanica da pergunta de default, corrigida pra agente conversacional

SPEC-034 fecha a politica, hub e spokes e o padrao, e delega a esta SPEC a
mecanica exata.

Correcao de rumo, achada por mim mesmo antes de mandar esta SPEC pra
revisao externa. A primeira versao desenhava um prompt de estilo
terminal, colchete com letra maiuscula de default, `[H/r]`, caindo
sozinha num valor depois de duas tentativas sem resposta reconhecida,
citando `instalar.py` como precedente. Errado, `instalar.py` e um script
de CLI real, `input()` de verdade, mas `squad-entrevistador` nao e isso,
e um agente conversacional, ver `agent/squad-entrevistador.agent.md`, que
conduz a entrevista em linguagem natural. Esse mesmo agente ja tem regra
propria e inegociavel pra ambiguidade, secao "Entrevista Classica", campo
Alvo e campo Tipo, "Voce NUNCA inventa nem assume esses valores... repita
a pergunta ate obter". Um mecanismo de default silencioso pra hub versus
repositorio unico contradiria essa regra dentro do proprio agente que
teria que executa-lo.

Corrigido, a pergunta nova entra na Entrevista Classica com o mesmo
tratamento que Alvo e Tipo ja tem hoje, nunca assumida sozinha, sempre
respondida de forma explicita antes de prosseguir, nenhum default
silencioso. O que muda, em relacao a uma pergunta neutra, e so o
enquadramento, nao o mecanismo de confirmacao.

Achado numa segunda camada de revisao, a versao anterior desta secao
apresentava a pergunta solta, sem o mesmo formato de item de lista que as
seis perguntas reais do agente ja usam, `Campo: "texto da pergunta"
(vira {{VARIAVEL}})`, e sem declarar variavel de template. Corrigido,
entra como setima pergunta, mesmo formato,

> `Topologia: "Esse sistema e composto por varios repositorios de codigo,
> um hub mais spokes, ou tudo mora num repositorio so?" (vira
> {{TOPOLOGIA_REPOSITORIO}}, somente um destes valores literais, hub ou
> unico)`

Formulada assumindo multiplos repositorios como o caso normal, nao uma
pergunta binaria sim ou nao. Se a resposta vier ambigua ou nao trouxer um
dos dois valores literais exatos, `hub` ou `unico`, `squad-entrevistador`
repete a pergunta ate obter, mesma disciplina que Alvo e Tipo ja aplicam,
nunca decide sozinho. A frase cabecalho "Regra inegociavel para Alvo e
Tipo" no arquivo real do agente precisa virar "Regra inegociavel para
Alvo, Tipo e Topologia" quando esta SPEC for implementada, cobrindo os
tres campos pelo nome, nao so os dois originais.

Caminho do formulario, `Entrevista por Formulario` no agente, disparada
quando a mensagem ja vem com `SQUAD_FORM_INICIO`, recebe a mesma garantia
que o caminho conversacional, nao um tratamento a parte. `prompts/nova-squad.md`
ganha o campo `topologia_repositorio` na lista de sete, com o mesmo
comentario de valores literais aceitos que `board` e `tipo_projeto` ja
tem hoje, `hub` ou `unico`. `scripts/intake_parser.py` valida esse campo
contra essa lista fechada e produz `PENDENTE: topologia_repositorio
(vazio)` ou `PENDENTE: topologia_repositorio (invalido, ...)`, mesmo
padrao exato que os campos `board` e `tipo_projeto` ja tem hoje,
confirmado contra o codigo real de `intake_parser.py`, nunca um
mecanismo novo so pra este campo. Nenhum default silencioso em nenhum
dos dois caminhos, formulario ou conversa.

Este mecanismo fecha o terceiro item do Criterio de Saida de
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md). Os outros
itens desta propria SPEC-038, perguntas a fechar, tensao de doutrina,
contrato de entrada e saida, exemplo passo a passo, continuam em aberto,
esta secao fecha so a mecanica de default, nao a SPEC inteira.

## Decisao fechada, tensao com a doutrina Fabrica versus Produto

Achado em auditoria ceptica, `docs/ARCHITECTURE.md` linha 77 registra que
a Fabrica escreve a squad inicial no disco e depois nunca mais toca esse
repositorio, "sem volta pra Fabrica exceto quando o humano decide rodar
squad-reviewer-setup ou squad-qa-setup de novo". Duas excecoes nomeadas,
nada alem disso. O Fluxo 2 desta SPEC, registrar spoke, e uma acao da
Fabrica tocando um hub ja instanciado, potencialmente dezenas de vezes ao
longo da vida do hub, sem ser nenhuma das duas excecoes ja nomeadas.
[SPEC-043](SPEC-043-migracao-repositorio-unico-para-hub.md) tem a mesma
tensao, com `scripts/squad_migrator.py` proposto sob a mesma pasta
`scripts/` da Fabrica.

Duas saidas foram propostas, nenhuma escolhida por mim, decisao que so o
dono do repositorio podia tomar, pergunta feita direto, sem inventar
resposta.

- Estender a lista de excecoes nomeadas em `docs/ARCHITECTURE.md`,
  registrando "registrar spoke" e "migrar squad pra hub" como terceira e
  quarta excecao explicitas, com a mesma justificativa que as duas
  primeiras ja tem, operacao estrutural de instanciacao, nao operacao de
  produto.
- Reclassificar o Fluxo 2 como operacao da camada Produto, um script ou
  skill dentro de `template/.squad/management/tools/`, acionado por
  `vic-arch` em vez de por um agente da Fabrica, o que quebraria a regra
  de que a Fabrica e quem instancia estrutura, nao a squad em operacao.

Respondida pelo usuario nesta rodada, segunda saida, reclassificar como
operacao de Produto. Fluxo 2 e o Fluxo equivalente de SPEC-043 nunca
tocam o repositorio `squad-agentic-builder` nem nenhum agente de
`agent/`, viram capacidade nova dentro da propria squad ja instanciada,
acionada por `vic-arch`. Consequencia direta, `docs/ARCHITECTURE.md`
linha 77, como esta escrita hoje, nao precisa de edicao nenhuma, continua
verdadeira exatamente como esta, a Fabrica de fato nunca mais toca um hub
ja montado, porque o Fluxo 2 deixou de ser acao da Fabrica. A primeira
saida, estender a lista de excecoes, fica registrada aqui como opcao
descartada, nao apagada, mesma disciplina de nunca esconder o caminho nao
escolhido que este catalogo ja segue.

Lacuna registrada, achada nesta propria auditoria, fora do escopo desta
SPEC resolver agora. A decisao acima nao explica como um hub que ja foi
montado antes desta feature existir ganha `spoke_registrador.py` e a
skill `registrar-spoke` no proprio `.squad/management/tools/` e
`.claude/skills/` dele, ja que reclassificar Fluxo 2 pra Produto fecha de
proposito o caminho que as duas excecoes nomeadas de
`docs/ARCHITECTURE.md` linha 77 cobririam. Isso e o mesmo problema geral
de squad ja instanciada ficando pra tras quando o `template/` evolui, que
SPEC-045 ja resolveu pro caso especifico de `projects/loja-virtual`,
fixture da propria Fabrica, regenerado sob demanda. Squad real de
producao, fora do controle da Fabrica, nao tem esse caminho de
regeneracao ainda. Registrado aqui como pergunta nova em aberto, nao
resolvida por esta SPEC, mesma disciplina de nunca deixar tensao
silenciosa que motivou esta propria secao.

Nome da capacidade nova fechado tambem, skill `registrar-spoke`, mesmo
padrao que `github-issue-sync` ja usa, "Executa somente sob autoridade da
persona vic-pm, dona exclusiva do Kanban", confirmado literal em
`template/.claude/skills/github-issue-sync/SKILL.md:3`, aqui "Executa
somente sob autoridade da persona vic-arch, dona da arquitetura e do
`.squad/management/`", confirmado contra
`template/.claude/skills/vic-arch/SKILL.md:16`, secao "Dominio e
guardrails", "Voce e guardiao da arquitetura, do `.squad/management/`,
`{{DIR_SKILLS}}` e do sistema documentado em `.squad/README.md`",
citacao completa agora, sem cortar o final. Invocada so por
`/registrar-spoke` ou mencao direta, nunca por inferencia de palavra-chave,
mesma regra que toda skill orquestradora deste catalogo ja segue. Delega
a operacao deterministica pro script novo
`template/.squad/management/tools/spoke_registrador.py`, nunca escreve
`DOMINIOS.yaml` a mao, mesmo padrao de "persona nunca escreve direto,
delega ao script" que `guardrails-setup` ja usa pros renderers.

## Perguntas a fechar

- Reformulada a luz da decisao de doutrina acima, deixou de fazer sentido
  perguntar se `squad-montador` ganha um segundo agente dedicado, porque
  Fluxo 2 deixou de ser acao de `squad-montador` ou de qualquer agente da
  Fabrica. Pergunta real que substitui essa, Fluxo 2 vira skill nova
  dentro da squad instanciada, um script deterministico so, ou capacidade
  nova dentro do proprio `vic-arch/SKILL.md`. Fechado, ver "Decisao
  fechada" acima, skill `registrar-spoke` nova, separada do
  `SKILL.md` de `vic-arch`, mesmo padrao de skill orquestradora que
  `github-issue-sync` e `guardrails-setup` ja usam, gated sob autoridade
  de uma persona sem inflar o `SKILL.md` dela.
- Ordem obrigatoria, hub precisa existir antes de qualquer spoke ser
  registrado, o que acontece se alguem tentar registrar spoke contra uma
  pasta que nao e hub. Fechado, ver "Decisao fechada, ordem obrigatoria"
  abaixo.
- Quantos spokes minimos e maximos por hub, se existe limite ou e
  ilimitado, considerando a escala de dezenas de repositorios que o
  usuario projetou no discovery. Fechado, ver "Decisao fechada, limite de
  spokes" abaixo.

## Decisao fechada, ordem obrigatoria

Hub precisa existir e estar montado, Fluxo 1 concluido, antes de
qualquer spoke ser registrado. `spoke_registrador.py` confirma isso
lendo `metadata.topologia` de `DOMINIOS.yaml` na raiz de onde e chamado,
mesmo campo que [SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md) ja
usa pra `squad_validator.py` detectar hub, nenhum mecanismo novo. Se
`metadata.topologia` nao existir, ou existir com valor diferente de
`hub`, o script recusa e nunca escreve nada, mesmo padrao `[FALHA]` que
`squad_validator.py` e `staging_guard.py` ja usam,

```
[FALHA] registrar spoke exige rodar dentro de um hub, metadata.topologia
de DOMINIOS.yaml nao e "hub" neste diretorio. Rode Fluxo 1 primeiro, ou
confirme que esta sessao abriu na raiz certa, ver SPEC-032.
```

Nao existe caminho pra registrar spoke antes do hub existir, por
construcao, o proprio comando so roda de dentro de uma squad ja
instanciada.

## Decisao fechada, limite de spokes

Sem maximo artificial imposto pela ferramenta. O proprio discovery desta
fase, [SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
Rodada 1, ja registrou a resposta literal do usuario, "pode crescer
bastante, dezenas de repositorios ou mais, desenho precisa aguentar essa
escala desde o inicio". Impor um teto contradiria essa resposta ja
fechada sem motivo tecnico novo pra isso. Minimo e zero, um hub recem
montado pelo Fluxo 1 comeca sem spoke nenhum ate o primeiro Fluxo 2
rodar, mesmo estado que `detectar_spokes()` de `squad_validator.py` ja
trata hoje, lista vazia quando nenhuma subpasta com `.git` proprio
existe, confirmado no levantamento de SPEC-035 e SPEC-036.

## Contrato de entrada e saida de cada fluxo

Mesmo formato de tabela que `docs/ARCHITECTURE.md` ja usa pra Agentes da
Fabrica, entrada, saida, script delegado, estendida com a coluna Camada
porque o Fluxo 2, pela primeira vez nesta familia, nao e Fabrica.

| Fluxo | Camada | Entrada | Saida | Script delegado |
|---|---|---|---|---|
| 1, montar hub | Fabrica | `squad_run.json` e `squad_config.json` com `topologia_repositorio: hub`, produzidos por `squad-entrevistador` | Hub instanciado no disco, `.squad/`, `.claude/`, `.github/`, sem `src/` nem `tests/` | `scripts/squad_builder.py`, mesmo script de hoje, pulando a etapa de criar `src/`/`tests/` quando a topologia e `hub` |
| 2, registrar spoke | Produto, `vic-arch` | Caminho do spoke ja clonado como subpasta do hub, mais nome do servico, coletados por `vic-arch` na conversa, nunca assumidos, mesma disciplina de nunca inventar valor ambiguo que `squad-entrevistador` ja segue | Entradas novas em `dominios` e em `metadata.spokes.<nome>` de `DOMINIOS.yaml`, ver SPEC-035, hook de guarda instalado no spoke apontando pro hub, ver SPEC-036, spoke adicionado ao `.gitignore` do hub | `template/.squad/management/tools/spoke_registrador.py`, novo, acionado pela skill `registrar-spoke` |
| 3, montar squad de repositorio unico | Fabrica | `squad_run.json` e `squad_config.json` com `topologia_repositorio: unico`, identico ao fluxo de hoje | Squad instanciada identica ao padrao de repositorio unico atual, `src/`, `tests/`, `.squad/`, `.claude/` juntos | `scripts/squad_builder.py`, mesmo arquivo do Fluxo 1, ganha um `if` novo por causa do Fluxo 1, mas o ramo `topologia: unico` que este Fluxo 3 percorre sai identico ao comportamento de hoje, saida sem mudanca, arquivo com mudanca |

## Exemplo passo a passo completo, do zero ate hub com dois spokes registrados

Escrito agora, arquiteto com autoridade delegada, ver Criterio de Saida.
Nada disso executado de verdade, exemplo narrativo pra guiar a
implementacao futura, nao evidencia de teste rodado.

1. Humano abre sessao de IA numa pasta vazia, `minha-squad/`, e invoca
   `squad-triagem` pedindo montagem de squad nova.
2. Depois desta SPEC implementada, `squad-entrevistador` passaria a
   conduzir a Entrevista Classica com sete perguntas em vez das seis reais
   de hoje, confirmadas em `agent/squad-entrevistador.agent.md:25`,
   ganhando `Topologia` como setima. Usuario responde `hub`. Agente grava
   `squad_config.json` e `squad_run.json` com `topologia_repositorio:
   hub`, encerra.
3. Humano invoca `squad-montador`, Fluxo 1. `squad_builder.py` instancia
   `minha-squad/.squad/`, `.claude/`, `.github/`, sem `src/` nem `tests/`.
   `DOMINIOS.yaml` sai com `metadata.topologia: hub`, `metadata.spokes`
   ainda vazio.
4. Humano clona dois repositorios de codigo ja existentes pra dentro do
   hub, `minha-squad/servico-pagamento/` e `minha-squad/servico-catalogo/`,
   cada um com o proprio `.git`.
5. Sessao de IA continua aberta na raiz do hub, ver SPEC-032 item A,
   humano invoca `/registrar-spoke`. Skill pergunta caminho e nome do
   servico se nao vieram na mensagem, nunca assume. Humano confirma
   `servico-pagamento`. `spoke_registrador.py` confirma
   `metadata.topologia: hub` no `DOMINIOS.yaml` da raiz, ver "Decisao
   fechada, ordem obrigatoria" acima, adiciona entradas de dominio
   prefixadas `servico-pagamento/`, ver SPEC-035, grava
   `metadata.spokes.servico-pagamento`, instala hook de guarda no spoke
   apontando pro hub, ver SPEC-036, adiciona `servico-pagamento/` ao
   `.gitignore` do hub.
6. Repete o passo 5 pra `servico-catalogo`.
7. Hub termina com dois spokes registrados, `metadata.spokes` com dois
   blocos, `DOMINIOS.yaml` com quatro entradas de dominio no minimo, duas
   por spoke, `.gitignore` do hub ignorando as duas pastas de spoke,
   `squad_validator.py`, extensao de SPEC-040, roda limpo contra esse
   estado, `detectar_spokes()` acha as duas pastas por presenca de
   `.git`, cruzando certo contra as entradas de `DOMINIOS.yaml` que o
   passo 5 e 6 gravaram.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `squad-entrevistador`,
  `squad-montador`, `squad_builder.py`, `vic-arch/SKILL.md` nem cria
  nenhum arquivo novo de fato. Superado, ver "Correcao de rumo, Fluxo 1
  implementado e verificado" acima, o dono do repositorio autorizou a
  implementacao numa sessao seguinte, edicoes reais aconteceram nesses
  arquivos e em outros, mantido aqui so como registro do limite original
  desta versao da SPEC.
- Nao substitui o fluxo de repositorio unico existente, que continua
  identico conforme SPEC-034.

## Criterio de Saida

- As tres perguntas acima respondidas, feito.
- Mensagem exata da pergunta de default do Fluxo 1 versus Fluxo 3,
  incluindo o que acontece se a resposta vier vazia ou ambigua. Fechado,
  ver "Mecanica da pergunta de default" acima, decidido pelo arquiteto
  com autoridade delegada pelo usuario, nao revisado termo a termo por
  ele.
- Decisao de tensao com a doutrina Fabrica versus Produto fechada, feito,
  segunda saida, reclassificar como operacao de Produto, respondida
  diretamente pelo usuario, nao decidida sozinha. Mesma resposta se
  aplica a tensao equivalente de SPEC-043, fechada em seguida nesta
  mesma sessao, ver aquele arquivo pra confirmar, nunca prometida aqui
  como ja feita antes de acontecer de fato.
- Contrato de entrada e saida de cada fluxo escrito, mesmo formato que
  `docs/ARCHITECTURE.md` ja usa pra entrada, saida e script delegado por
  agente. Feito, ver secao propria abaixo.
- Exemplo passo a passo completo, do zero ate um hub com dois spokes
  registrados, escrito. Feito, ver secao propria abaixo. Decidido pelo
  arquiteto com autoridade delegada pelo usuario, "pode seguir a
  sequencia inteira", mesmo padrao de registro honesto de nivel de
  confirmacao que SPEC-033, SPEC-035, SPEC-036 e a "Mecanica da pergunta
  de default" acima ja usam, nao revisado termo a termo pelo usuario.

Todos os itens fechados. SPEC-038 mudou de `em discovery` pra `planejado`,
plano completo, ultima das SPECs de desenho do nucleo da Fase 6 a fechar,
exatamente como a propria SPEC ja se declarava desde o inicio.

Atualizacao posterior, implementacao do Fluxo 1 autorizada e concluida
numa sessao seguinte, ver "Correcao de rumo, Fluxo 1 implementado e
verificado" acima.

## Fechamento, Fluxo 2 implementado e validado

Numa rodada seguinte a implementacao do Fluxo 1, o Fluxo 2, registrar
spoke, foi implementado e validado tambem. O motor de blocos condicionais
`{{#if_hub}}` de `squad_instantiator.py`, ja usado pelo Fluxo 1 e pelo
Fluxo 3, e `template/.squad/management/tools/spoke_registrador.py`, que
implementa o Fluxo 2 por completo, confirmar_hub, escrita cirurgica em
`DOMINIOS.yaml`, instalacao do hook de guarda da SPEC-036 e adicao ao
`.gitignore` do hub, junto com a skill `template/.claude/skills/registrar-spoke/SKILL.md`,
estao concluidos e cobertos por suite de teste real e verde,
`tests/test_squad_instantiator_if_hub.py` e `tests/test_spoke_registrador.py`.
Os tres fluxos desta SPEC tem implementacao real e verificada. Status
deste arquivo muda de `planejado` pra `corrigido`.
