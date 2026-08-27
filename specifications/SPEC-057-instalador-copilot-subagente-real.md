---
id: SPEC-057
titulo: instalar.py nunca habilitou o mecanismo real de subagente do Copilot e nunca migrou infer no ramo Copilot
severidade: alto
status: corrigido
descoberto_em: 2026-08-27
corrigido_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-057-instalador-copilot-subagente-real.md (este arquivo)
  - instalar.py (corrigido, ramo `cliente == 'copilot'`, mais a constante de modulo AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL)
  - tests/test_instalar_copilot.py (novo, 6 testes, ver Resolucao)
  - docs/BUG_TRACKER.md (BUG-022, registro da fixture desatualizada exigido pela secao Limites)
  - fixtures/squad-saudavel/.github/agents/squad-consultor.agent.md (fixture desatualizada, nao editada, ver a ressalva na secao Limites e BUG-022)
dependencias:
  - Nenhuma. Fecha sozinha, independente de SPEC-058 e SPEC-059.
relacionadas:
  - SPEC-058-handoff-sem-drama-squad-triagem.md, correcao irmao no arquivo fonte de prosa, mesma causa raiz de fundo, mexe em arquivo diferente
  - SPEC-059-validacao-ao-vivo-subagente-copilot.md, valida empiricamente se a correcao desta spec funciona de verdade dentro do VS Code, depende desta spec fechada primeiro
  - SPEC-027-installer-tools-infer.md, mesma classe de bug, mesma correcao ja aplicada no ramo `cliente == 'claude'` em 2026-08-19, este ramo Copilot nunca recebeu o equivalente
---

## Objetivo

Corrigir o ramo `cliente == 'copilot'` de `instalar.py` pra que ele gere
frontmatter de agente que corresponda ao formato real e atual que o
GitHub Copilot Chat no VS Code exige pra habilitar delegacao automatica
de subagente, e pra que ele pare de sobrescrever o campo `tools` de todo
agente com um array fixo nao documentado. Esta spec nasceu de uma
investigacao de nove agentes, cinco de pesquisa em paralelo contra
documentacao oficial e relato de comunidade, dois de reconciliacao contra
uma correcao empirica feita numa sessao separada noutra maquina de
trabalho ("sessao Lee"), um de desenho, tres de revisao adversarial. O
relatorio bruto completo, com toda citacao e URL, esta preservado fora do
repositorio, no historico da sessao de origem, esta spec extrai e
registra so o que sobreviveu a verificacao.

## Contexto, por que a sessao Lee nao e a fonte da correcao

Uma sessao separada do mesmo usuario, rodando noutra maquina de trabalho,
diagnosticou por tentativa e erro que `squad-triagem` nao conseguia
chamar outro agente customizado dentro do Copilot Chat, e "corrigiu"
isso localmente criando copias novas dos seis agentes em
`%APPDATA%\Code\User\prompts\*.agent.md`, com `tools: [read, search,
execute, edit, agent]` e `disable-model-invocation: false` em todas.
Funcionou, depois de recarregar a janela do VS Code o Copilot passou a
delegar.

A investigacao desta spec cruzou cada alegacao dela contra documentacao
oficial do VS Code (`code.visualstudio.com/docs/agent-customization/custom-agents`,
`code.visualstudio.com/docs/agents/run/subagents`), release notes oficiais
(v1.107, v1.109), e oito relatos de comunidade, quatro deles issues
abertas no proprio repositorio `microsoft/vscode`. Resultado, so uma das
seis alegacoes dela se sustenta sem ressalva, o caminho de perfil global
`%APPDATA%\Code\User\prompts`, confirmado pela issue oficial
`microsoft/vscode#305642` e pela correcao de documentacao no PR
`vscode-docs#9616`. As outras cinco, incluindo a lista exata de aliases
de `tools` que ela usou, furam ou precisam de correcao de nomenclatura.
Detalhe extraido, guardado nas duas secoes seguintes.

**O achado mais importante da investigacao nao veio da sessao Lee.**
Veio de ler o proprio `instalar.py` contra a documentacao oficial
atualizada. O ramo Copilot do instalador tem dois problemas concretos,
verificaveis por leitura direta de codigo, independentes de qualquer
coisa que a sessao Lee tenha feito ou nao. Essa e a causa raiz real, as
secoes seguintes tratam so dela, o resto do achado da Lee fica registrado
aqui como contexto historico, nao como base da correcao.

## Sintoma

`instalar.py`, funcao `instalar`, dentro do loop que gera cada
`agent/*.agent.md` pro cliente escolhido, linhas 146 a 150 na versao
vigente hoje.

```python
elif cliente == 'copilot':
    # Copilot: ferramentas do vscode e manter infer
    content = re.sub(r"tools:\s*\[.*\]", "tools: ['vscode', 'execute', 'read']", content)
    if 'infer:' not in content:
        content = re.sub(r"\n---\n", "\ninfer: false\n---\n", content, count=1)
```

Dois problemas reais nessas cinco linhas.

**Problema 1, `tools` sempre vira o mesmo array fixo, pra todo agente,
sem excecao.** O regex `tools:\s*\[.*\]` casa o campo `tools` de
qualquer um dos seis `agent/*.agent.md` fonte e substitui pelo literal
`['vscode', 'execute', 'read']`, sem olhar o que o agente fonte
realmente declarava. Isso destroi a curadoria por agente que ja existe
hoje no fonte, por exemplo `agent/squad-triagem.agent.md` declara
`tools: ['read']`, so leitura, de proposito, porque ele nunca deveria
escrever nada, e `agent/squad-entrevistador.agent.md` declara
`tools: ['read', 'vscode', 'execute']`. Depois de passar por esse regex,
os dois saem identicos, `['vscode', 'execute', 'read']`, a intencao do
fonte se perde.

Mais grave, nenhum dos seis agentes, em nenhuma versao ja gerada por
`instalar.py`, jamais recebeu o literal `agent` ou `runSubagent` dentro
de `tools`. A documentacao oficial do VS Code, pagina "Subagents in
Visual Studio Code", `code.visualstudio.com/docs/agents/run/subagents`,
diz de forma literal, "ensure that the runSubagent or agent tool is
included in the tools frontmatter property". Sem um dos dois nomes
presentes em `tools`, o agente principal fica tecnicamente incapaz de
disparar o mecanismo real de subagente do Copilot, documentado como
"agent-initiated", ou seja o proprio modelo decide sozinho, durante o
raciocinio, quando delegar, sem o usuario precisar trocar de agente na
interface. Antes desta correcao, a delegacao automatica no Copilot
estava desligada por construcao no proprio instalador, nao mal
configurada por prosa nem por decisao consciente de ninguem.

**Problema 2, o campo `infer` nunca migra.** O bloco `if 'infer:' not in
content` so cobre o caso em que a chave `infer` esta totalmente ausente
do fonte, injetando `infer: false`. Ele nunca converte uma linha `infer:
false` ja existente pra `disable-model-invocation` mais `user-invocable`,
os dois campos que substituiram `infer` na documentacao oficial atual.
O ramo `cliente == 'claude'`, linhas 131 a 145 do mesmo arquivo, ja fez
essa migracao terminologica corretamente em 2026-08-19, SPEC-027. O ramo
Copilot nunca recebeu o equivalente, e continua gravando `infer: false`
em todo agente instalado hoje pra Copilot, campo que a propria
documentacao oficial do VS Code marca como Deprecated desde a versao
1.109, historico registrado na issue oficial
`microsoft/vscode#291873`, titulo "Replace infer with
disable-model-invocation and user-invokable".

A tabela de campos da doc oficial ("Custom agents in VS Code",
`code.visualstudio.com/docs/agent-customization/custom-agents`) descreve
os dois campos novos assim, citacao literal, `disable-model-invocation`,
"Optional boolean flag to prevent the agent from being invoked as a
subagent by other agents (default is false)", e `user-invocable`,
booleano, controla se o agente aparece no dropdown de selecao manual do
usuario, default `true`, sem relacao com chamada automatica.

## Causa raiz

O ramo `cliente == 'copilot'` de `instalar.py` foi escrito antes do
recurso real de subagente do Copilot amadurecer, ou sem checar a
documentacao vigente dele, e nunca foi revisitado quando o ramo Claude
recebeu a correcao equivalente em SPEC-027. Os dois ramos deveriam
espelhar a mesma disciplina, fonte unica em `agent/*.agent.md`,
adaptador por cliente, mas só o lado Claude foi mantido em dia.

## Plano de correcao

Reescrever o bloco `elif cliente == 'copilot':` de `instalar.py`
com tres mudancas.

### 1, preservar `tools` do fonte, so adicionar `agent` onde ha delegacao real

Trocar a substituicao cega por uma que preserva o array original e so
insere o literal `agent` quando o agente em questao realmente deve
disparar outro agente como subagente.

**Decisao de escopo critica, herdada da revisao adversarial desta
investigacao, nao pular esta parte.** Nem todo agente que hoje "encaminha"
pra outro na prosa deve ganhar `agent` em `tools`. O mecanismo real de
subagente do Copilot, igual ao `Task`/`Agent` do Claude Code, e consulta
isolada, o subagente roda numa janela de contexto propria e devolve so o
resultado final, sem o usuario interagir no meio da execucao dele.
`squad-entrevistador` conduz uma entrevista de multiplos turnos com o
humano, isso e estruturalmente incompativel com chamada de subagente
real. Se `squad-triagem` ganhar `agent` em `tools` pra chamar
`squad-entrevistador` dessa forma, a entrevista corre risco de rodar
isolada do usuario real, ou falhar de forma imprevisivel. Por isso **esta
spec autoriza `agent` em `tools` so pra `squad-montador`**, que chama
`squad-cards` de forma deterministica, sem turno de humano no meio,
compativel com o mecanismo real. `squad-triagem` fica de fora do
mecanismo tecnico de proposito, a correcao dele e so de prosa, ver
SPEC-058.

```python
# perto de ENGINE_DIR ou outra constante de modulo ja existente
AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL = {'squad-montador'}
```

Dentro do loop que ja itera `agent/*.agent.md`, o nome do agente
corrente (`agent_src.stem` menos o sufixo `.agent`, ou equivalente ao
que o loop ja calcula pra outros propositos) decide se `agent` entra.

```python
elif cliente == 'copilot':
    nome_agente = agent_src.stem.removesuffix('.agent')  # ajustar pro que o loop ja usa de verdade
    delega_de_verdade = nome_agente in AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL

    def _preservar_tools_e_adicionar_agent(m):
        bloco = m.group(0)
        if delega_de_verdade and re.search(r"['\"]agent['\"]", bloco) is None:
            # insere 'agent' dentro dos colchetes existentes, antes do ']' de fechamento,
            # preservando toda a lista original do fonte
            bloco = re.sub(r"\]\s*$", ", 'agent']", bloco)
        return bloco

    content = re.sub(r"tools:\s*\[.*\]", _preservar_tools_e_adicionar_agent, content)
```

O pseudocodigo acima e ilustrativo, a sessao que implementar deve
adaptar pro estilo real do arquivo e rodar contra os seis fontes de
verdade antes de considerar fechado. Ponto que nao pode mudar,
`squad-triagem.agent.md` continua saindo com `tools: ['read']` no
Copilot, sem `agent`, e todo agente que nao esteja em
`AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL` preserva exatamente a lista de
`tools` que ja tinha no fonte, sem adicionar nem remover nada.

### 2, migrar infer pra disable-model-invocation mais user-invocable, com fallback pra fonte futuro sem infer

```python
    disable_valor = 'true' if nome_agente == 'squad-triagem' else 'false'
    novo_bloco = f"disable-model-invocation: {disable_valor}\nuser-invocable: true\n"

    if re.search(r"infer:\s*(true|false)\n?", content):
        content = re.sub(r"infer:\s*(true|false)\n?", novo_bloco, content)
    else:
        # rede de seguranca, um agente fonte futuro sem linha infer: nao pode sair
        # sem nenhum campo de controle de invocacao, mesmo problema que o bloco antigo
        # so cobria pela metade
        content = re.sub(r"\n---\n", f"\n{novo_bloco}---\n", content, count=1)
```

`disable-model-invocation: true` vale exclusivamente pra
`squad-triagem`, o ponto de entrada da esteira, que nunca deve ser
chamavel como subagente por nenhum outro agente. Os outros cinco saem
com `false`, precisam continuar convocaveis por quem delega.
`user-invocable: true` vale pra todos os seis, nenhum agente da Fabrica
deixa de aparecer no seletor manual do usuario.

### 3, nao adicionar o campo `agents`

A documentacao oficial confirma que existe um campo `agents` separado de
`tools`, que restringe quais agentes especificos um agente pai pode
chamar como subagente, aceitando lista de nomes, `*` pra todos, `[]` pra
nenhum. O default documentado ja e `*`. Como a Fabrica hoje so tem uma
aresta de delegacao real, `squad-montador` para `squad-cards`, adicionar
esse campo so restringiria sem necessidade nenhuma agora, risco
desnecessario pro escopo desta spec. Registrar como decisao deliberada
de nao adicionar, nao como esquecimento, pra ninguem reabrir essa
discussao sem justificativa nova.

## Limites

- Ramo `cliente == 'claude'` de `instalar.py` permanece byte a byte
  intocado. Ja esta correto, ja tem teste dedicado sob SPEC-027, mexer
  nele sem motivo novo quebraria cobertura verde a toa.
- `agent/squad-triagem.agent.md` nao ganha `agent` em `tools` nesta spec,
  de proposito, ver justificativa na secao Plano de correcao item 1. A
  correcao de prosa dele mora em SPEC-058, arquivo separado.
- O identificador `'vscode'` que `agent/squad-entrevistador.agent.md`
  ja usa hoje dentro de `tools` continua sem nenhuma fonte oficial ou de
  comunidade que confirme validade, nenhum dos nove agentes da
  investigacao achou esse nome documentado em lugar nenhum. Esta spec
  deliberadamente nao mexe nele, nem pra tirar nem pra generalizar, por
  falta de evidencia de que remover seja seguro. Fica registrado como
  item de investigacao futura, candidato a spec propria se `vscode`
  mostrar sinal real de quebrar leitura de frontmatter no Copilot.
- `fixtures/squad-saudavel/.github/agents/squad-consultor.agent.md` e
  fixture de outro sistema de doutrina, preservada intocada de proposito
  desde `SPEC-013-renomeacao-triagem.md`, secao "Achado Critico Durante a
  Implementacao, NAO Renomear os Fixtures". Ela documenta em comentario
  um formato Copilot diferente do que esta spec propoe, `tools:
  [search/codebase, read/terminalLastCommand, exec, write]`, mais os
  campos `agents: []` e `user-invocable: true` que nenhum
  `agent/*.agent.md` fonte real tem hoje. Nenhum teste em `tests/`
  compara a saida real de `instalar.py` contra essa fixture, entao
  implementar esta spec como esta nao quebra teste nenhum, mas deixa
  duas descricoes "canonicas" incompativeis de formato Copilot
  convivendo no repositorio. Nao editar essa fixture como parte desta
  spec, ela e de outra doutrina. Registrar no `docs/BUG_TRACKER.md`, ou
  numa spec de follow up dedicada, que ela ficou desatualizada em
  relacao ao formato real gerado, pra nao virar fonte de confusao pra
  quem for estender esta correcao depois.
- Esta spec nao autoriza nem tenta validar empiricamente, dentro de uma
  instancia real de VS Code com Copilot, se o mecanismo funciona de
  verdade depois da correcao. Isso e escopo de SPEC-059, que depende
  desta spec fechada primeiro.
- Fase 10 esta sob feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`.
  Esta spec e excecao deliberada pedida direto pelo dono do produto
  durante a propria sessao de hardening, mesmo precedente de SPEC-053,
  SPEC-055 e SPEC-056. A correcao toca dois modulos, `instalar.py` e o
  arquivo de teste novo, dentro do limite que o proprio freeze pede pra
  discutir antes de aplicar, ja discutido e autorizado nesta rodada.

## Plano de testes

Hoje `tests/test_instalar.py` so cobre `cliente == 'claude'`, tres
testes, sob SPEC-027. Zero teste cobre `cliente == 'copilot'`, esse gap
e o motivo direto pelo qual os dois problemas desta spec sobreviveram
sem ser pegos antes. Seguir a secao "Reproducao Isolada" do
`docs/MVP-HARDENING-PLAN.md`, vermelho antes contra o codigo atual,
verde depois da correcao, exatamente como SPEC-027 ja fez do lado
Claude.

Novo arquivo, `tests/test_instalar_copilot.py`, ou secao nova dentro de
`tests/test_instalar.py`, a decidir na implementacao, rodando
`instalar.instalar([('copilot', tmp_path / '.github')], is_global=False)`
de verdade, sem mock, contra diretorio temporario, e conferindo por
leitura do arquivo gerado.

1. `squad-triagem.agent.md` gerado tem `tools: ['read']`, exatamente o
   que o fonte ja tinha, sem `agent` adicionado.
2. `squad-montador.agent.md` gerado tem `agent` dentro de `tools`, junto
   com o resto da lista original preservada, `execute` e `read` continuam
   presentes.
3. Nenhum dos outros quatro agentes, `squad-entrevistador`,
   `squad-cards`, `squad-qa-setup`, `squad-reviewer-setup`, ganhou `agent`
   em `tools`.
4. Todo agente gerado tem `disable-model-invocation` e `user-invocable`
   no frontmatter, nenhum tem `infer:` sobrando.
5. `squad-triagem.agent.md` gerado tem `disable-model-invocation: true`.
   Os outros cinco tem `disable-model-invocation: false`.
6. Todos os seis tem `user-invocable: true`.
7. Teste de regressao pro ramo Claude, os tres testes ja existentes de
   `tests/test_instalar.py` sob SPEC-027 continuam passando sem alteracao,
   confirmando que o ramo Claude nao foi tocado.

## Criterio de Saida

- `instalar.py`, ramo `cliente == 'copilot'`, preserva `tools` curado
  por agente do fonte, so adiciona `agent` em `squad-montador`.
- `instalar.py`, ramo `cliente == 'copilot'`, nunca mais grava `infer:`,
  sempre grava `disable-model-invocation` e `user-invocable` corretos
  por agente.
- Suite de teste nova cobrindo os sete pontos da secao Plano de testes,
  vermelho confirmado contra o codigo de hoje antes da correcao, verde
  depois.
- `pytest tests/ -q` inteiro continua verde, nenhuma regressao no ramo
  Claude nem em nenhum outro modulo.
- Ressalva registrada explicitamente, nenhum item desta spec foi
  validado dentro de uma instancia real de VS Code com Copilot rodando.
  O criterio de saida aqui e sobre o codigo do instalador e o teste
  automatizado, a prova empirica de que o Copilot de verdade delega
  depois disso mora em SPEC-059.

## Resolucao

Corrigido em 2026-08-27, branch fix/spec-057-instalador-copilot, ciclo
vermelho antes verde depois conforme a secao Reproducao Isolada de
docs/MVP-HARDENING-PLAN.md.

`instalar.py`, bloco `elif cliente == 'copilot':` reescrito conforme o
plano. Nova constante de modulo `AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL
= {'squad-montador'}` perto de `ENGINE_DIR`. A substituicao cega de
`tools` virou funcao de substituicao que preserva o array original do
fonte e so insere `'agent'` antes do colchete de fechamento quando o
agente corrente esta na constante e ainda nao tem o literal, guarda de
idempotencia via `re.search(r"['\"]agent['\"]")`. O nome do agente vem
de `agent_src.name.removesuffix('.agent.md')`. A migracao de `infer`
substitui a linha `infer: true|false` pelo par
`disable-model-invocation` mais `user-invocable: true`, com
`disable-model-invocation: true` exclusivo de `squad-triagem` e `false`
pros outros cinco. Fonte futuro sem linha `infer` cai na rede de
seguranca que injeta o mesmo par antes do `---` de fechamento do
frontmatter. O campo `agents` nao foi adicionado, decisao deliberada do
item 3 do Plano de correcao. Ramo `cliente == 'claude'` byte a byte
intocado.

`tests/test_instalar_copilot.py`, novo, 6 testes, `instalar.instalar([
('copilot', tmp_path / '.github')], is_global=False)` rodado de
verdade contra diretorio temporario, sem mock, conferindo por leitura
dos arquivos gerados os pontos 1 a 6 do Plano de testes. Alem do ponto
3 literal, o teste tambem confere que os quatro agentes sem delegacao
real preservam exatamente a linha `tools` do fonte, exigencia do
"Ponto que nao pode mudar" do item 1 do Plano de correcao, e o teste do
ponto 2 exige igualdade exata da linha `tools` do montador contra o
fonte mais `'agent'` no fim, endurecimento saido de revisao adversarial
pos implementacao, mera presenca passaria mesmo com o clobber antigo
mantido. Vermelho
confirmado antes da correcao, os 6 testes falharam contra o codigo
antigo exatamente pelos dois sintomas descritos, todo agente saia com
`['vscode', 'execute', 'read']` e com `infer: false`. Verde depois. O
ponto 7 do Plano de testes fica coberto pelos tres testes de
tests/test_instalar.py sob SPEC-027, que passaram sem nenhuma
alteracao.

`pytest tests/ -q` completo, 391 passed, 3 skipped, os tres skips sao
os testes de fixtures desabilitados antes desta spec no commit 7e99ecb,
nenhuma regressao.

Conferencia manual tambem feita, instalacao real contra diretorio de
teste, `squad-triagem.agent.md` sai com `tools: ['read']` e
`disable-model-invocation: true`, `squad-montador.agent.md` sai com
`tools: ['execute', 'read', 'agent']` e `disable-model-invocation:
false`, os outros quatro preservam o `tools` do fonte, todos os seis
com `user-invocable: true` e nenhuma linha `infer:` sobrando.

Registro exigido pela secao Limites feito em docs/BUG_TRACKER.md,
BUG-022, a fixture `fixtures/squad-saudavel/.github/agents/squad-consultor.agent.md`
ficou desatualizada em relacao ao formato real gerado e nao foi editada,
de proposito.

Ressalva do Criterio de Saida mantida, nada aqui foi validado dentro de
uma instancia real de VS Code com Copilot rodando, a prova empirica de
delegacao mora em SPEC-059.
