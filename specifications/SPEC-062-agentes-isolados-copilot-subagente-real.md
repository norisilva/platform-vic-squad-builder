---
id: SPEC-062
titulo: agentes isolados de produto nunca ganham traducao real pro mecanismo de subagente do Copilot, marcador de formato de cliente nunca persiste em disco
severidade: alto
status: planejado
descoberto_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-062-agentes-isolados-copilot-subagente-real.md (este arquivo)
  - instalar.py (nova funcao que grava o marcador de formato de cliente em `.squad-consultor/formato_cliente.json`)
  - scripts/formato_cliente_adapter.py (novo modulo compartilhado, extrai a logica de traducao `tools`/`disable-model-invocation`/`user-invocable` que hoje vive so dentro do ramo `cliente == 'copilot'` de `instalar.py`, pra ser reaproveitada por `squad_instantiator.py`)
  - scripts/squad_instantiator.py (novo argumento `--formato-cliente`, novo passo de materializacao condicional de `.github/agents/*.agent.md` pros tres agentes isolados que delegam)
  - scripts/squad_builder.py (repassa `--formato-cliente` pro subprocess de `squad_instantiator.py`)
  - agent/squad-montador.agent.md (novo passo lendo `.squad-consultor/formato_cliente.json` antes de invocar `squad_builder.py`)
  - template/.claude/skills/vic-reviewer/SKILL.md, vic-qa/SKILL.md, guardrails-setup/SKILL.md (sem mudanca de prosa esperada, ver Plano de correcao item 1, confirmar durante implementacao que nenhuma delas hardcoda mecanismo de cliente)
  - tests/test_squad_instantiator_formato_cliente.py (novo)
  - tests/test_instalar_formato_cliente_marcador.py (novo)
dependencias:
  - SPEC-061-formato-copilot-para-personas-de-produto.md fechada. Este arquivo e o plano de correcao final que a secao Criterio de Saida dela pediu, nascido da divisao registrada na Resolucao do refinamento dela por causa do escopo passar de quatro ou cinco arquivos.
  - Reusa diretamente, sem reinventar, a logica de conversao `tools`/`disable-model-invocation`/`user-invocable` que SPEC-027 e SPEC-057 ja construiram e testaram pro ramo `cliente == 'copilot'` de `instalar.py`.
relacionadas:
  - SPEC-057-instalador-copilot-subagente-real.md, fonte da logica de conversao reaproveitada aqui, mesma classe de problema, uma camada acima.
  - SPEC-013-renomeacao-triagem.md, vocabulario de `ENGINE_DIR`/`.squad-consultor` reaproveitado pro marcador de formato novo.
---

## Objetivo

Fechar o plano de correcao que SPEC-061 abriu, com causa raiz confirmada
por leitura de codigo e teste ao vivo, plano de correcao com trecho de
codigo esperado, plano de teste e criterio de saida, no mesmo padrao de
detalhe de SPEC-057. Este arquivo NAO autoriza implementacao imediata,
ver secao Limites, a decisao de adiar pra fora do freeze da Fase 10 ja
foi registrada explicitamente na Resolucao do refinamento de SPEC-061.

## Contexto, por que a promessa de suporte nativo a `.claude/agents` nao se sustenta

SPEC-061 levantou a hipotese de que o suporte experimental do VS Code a
skills no formato Claude, citado numa release note 1.107, pudesse cobrir
tambem a delegacao de subagente sem nenhuma duplicacao. A investigacao
de refinamento, registrada na Resolucao do refinamento de SPEC-061,
separou dois mecanismos que a hipotese original tratava como um so.

**Agent Skills, `.claude/skills`.** GA e ligado por padrao desde a versao
1.109 do VS Code. Funciona de verdade, prova ao vivo numa sessao de chat
gravada em disco de 2026-08-25 na squad `vendas`, eventos `Reading skill
[vic-pm]` e `Reading skill [vic-biz]` lendo direto de `.claude/skills/`
sem nenhum `.github/skills` existir. Nao e o mecanismo deste spec, ele ja
funciona e nao precisa de correcao nenhuma.

**Custom Agents e o subagente real, `runSubagent`.** Este e o mecanismo
deste spec. A documentacao oficial atual do VS Code descreve uma secao
"Claude agent format" alegando que `.claude/agents` tambem e descoberto
pra fins de subagente. Essa alegacao NAO se sustenta na versao realmente
instalada nesta maquina. Leitura direta de
`extensions/copilot/dist/extension.js` da extensao GitHub Copilot Chat
`0.63.0`, embutida na instalacao real do VS Code `1.135.0` (commit
`08d4889f9ec4a1685d257b9b95de036c8e1ce1e5`) desta maquina, mostra que a
unica funcao de descoberta de agente customizado local,
`getLocalCustomAgentFiles`, le exclusivamente o diretorio `.github/agents`
do workspace:

```js
async getLocalCustomAgentFiles(n){
  // ...
  let l = Th(c.uri, ".github/agents"),
      u = await this._fileSystemService.readDirectory(l);
  // nenhum branch analogo pra ".claude/agents" existe nesta funcao
}
```

O setting `chat.agentFilesLocations`, que a documentacao cita como o
ponto de customizacao dos locais de busca de agente customizado, **nao
existe em lugar nenhum deste build**, zero ocorrencias em todo o
`extension.js`. As unicas duas ocorrencias literais de `.claude/agents`
no arquivo inteiro sao (1) uma entrada de lista de auto-aprovacao de
edicao de arquivo, `chat.tools.edits.autoApprove`, que so decide se uma
edicao autonoma precisa de confirmacao humana, sem nenhuma relacao com
descoberta ou invocacao de agente, e (2) uma funcao de classificacao de
tipo de arquivo usada pelo coletor automatico de instrucoes. Nenhuma das
duas alimenta `runSubagent`.

**Confirmado ao vivo, duas vezes, nesta mesma sessao e numa sessao
anterior.** O dono do produto testou a squad de produto em formato
Claude e relatou "problemas serios com delegacao de subagentes",
consistente com um achado anterior da mesma sessao, uma busca alegava
suporte nativo dos dois lados mas a aplicacao pratica gerou penalidade
real na invocacao de subagente. Em contraste, a squad `fabrica`, formato
Copilot, `.github/agents/*.agent.md`, e a unica forma comprovada de
verdade nesta maquina, sessao de chat gravada em disco de hoje mostra
`runSubagent` funcionando de ponta a ponta pra
`squad-triagem` → `squad-entrevistador` → `squad-montador` → `squad-cards`.

## Causa raiz

Duas causas que se somam, nenhuma delas culpa de configuracao do
usuario.

**Causa 1, o gap ja documentado por SPEC-061.**
`scripts/squad_instantiator.py`, funcao `main()`, nao tem nenhuma nocao
de formato de cliente. Ela copia `template/.claude/agents/*.md`
literalmente, byte a byte, pro alvo, e nunca gera nenhum equivalente em
`.github/agents/`. Isso vale pra QUALQUER cliente escolhido na
instalacao da Fabrica, inclusive Copilot puro.

**Causa 2, a extensao GitHub Copilot Chat instalada nesta maquina,
`0.63.0`, nao implementa a descoberta de `.claude/agents` que sua propria
documentacao oficial atual promete.** Mesmo que a Causa 1 nao existisse,
um `.claude/agents/agente-vic-reviewer.md` sentado sozinho no alvo nao
seria descoberto por `runSubagent` nesta versao de extensao, confirmado
por leitura direta do codigo dela. A unica forma comprovada de verdade
de habilitar delegacao real hoje e gerar o equivalente em
`.github/agents/*.agent.md`, exatamente o padrao que SPEC-027 e SPEC-057
ja provaram funcionar pra Camada 1.

Como a Causa 2 depende de uma extensao de terceiro que pode evoluir sem
aviso, a correcao deste spec NAO aposta em esperar a Microsoft/GitHub
fechar o gap. Ela aplica o mesmo padrao ja comprovado, fonte unica mais
adaptador explicito por cliente, independente de quando ou se o suporte
nativo a `.claude/agents` amadurecer nesta extensao.

## Plano de correcao

Escopo restrito aos seis arquivos de template que a Pergunta 5 de
SPEC-061 isolou como precisando de construcao real, mais tres arquivos
de infraestrutura de script e agente. Os dezoito arquivos de skill sem
delegacao NAO entram no Plano de correcao, ver item 4.

### 1, confirmar que as tres skills lancadoras continuam neutras de cliente

Antes de qualquer mudanca de codigo, a sessao que implementar deve reler
`template/.claude/skills/vic-reviewer/SKILL.md`,
`template/.claude/skills/vic-qa/SKILL.md` e
`template/.claude/skills/guardrails-setup/SKILL.md` e confirmar que
nenhuma delas hardcoda um mecanismo de invocacao especifico de cliente
na propria prosa. A leitura feita durante o refinamento desta spec achou
so a formula generica "lance o agente X", sem referencia a Task tool
nem a `runSubagent` por nome. Se essa leitura se confirmar, **nenhuma
edicao de prosa e necessaria nestas tres skills**, a correcao inteira
mora nos agentes isolados que elas lancam e na infraestrutura de
materializacao. Se a releitura achar alguma referencia hardcoded, a
sessao de implementacao registra o achado e ajusta o escopo antes de
prosseguir.

### 2, extrair a logica de conversao de `instalar.py` pra modulo compartilhado

Hoje a conversao `tools` formato Claude pra formato Copilot, mais
`disable-model-invocation` e `user-invocable`, vive inline dentro do
ramo `elif cliente == 'copilot':` de `instalar.py`, escrita pra
`agent/*.agent.md` da Fabrica, formato de origem com `tools: [...]` em
colchetes. Os tres agentes isolados de produto,
`template/.claude/agents/agente-vic-reviewer.md`,
`agente-vic-qa.md`, `agente-vic-reviewer-guardrails.md`, usam um formato
de origem levemente diferente, `tools: Read, Grep, Glob, Bash, Write`,
string separada por virgula sem colchetes, o mesmo formato que o ramo
`cliente == 'claude'` de `instalar.py` ja produz pros agentes da
Fabrica. Em vez de duplicar um segundo regex em
`squad_instantiator.py`, extrair a conversao pra um modulo novo,
compartilhado pelos dois scripts.

```python
# scripts/formato_cliente_adapter.py, novo modulo
"""Traduz frontmatter de agente do formato Claude pro formato Copilot.
Fonte unica reaproveitada por instalar.py (Camada 1, agent/*.agent.md)
e squad_instantiator.py (Camada 2, template/.claude/agents/*.md).
Mesma disciplina de SPEC-027/057, nunca clobber cego de `tools`.
"""
import re

def tools_claude_para_lista(tools_claude: str) -> list[str]:
    """'Read, Grep, Glob, Bash, Write' -> ['read', 'grep', 'glob', 'bash', 'write']
    Mapeamento de nome de ferramenta Claude pra nome VS Code fica aqui,
    tabela unica, a sessao que implementar confirma contra a doc oficial
    atual antes de fechar os nomes, ver Limites deste spec.
    """
    ...

def traduzir_agente_isolado_para_copilot(content: str, *, delega_de_verdade: bool) -> str:
    """Recebe o conteudo de um agente isolado em formato Claude
    (`tools:` string sem colchetes, `disable-model-invocation` ja
    presente hoje nesses tres arquivos-fonte) e devolve o conteudo em
    formato Copilot, `tools: [...]` com colchetes, `agent` incluso so se
    delega_de_verdade, `user-invocable` adicionado. Reaproveita a mesma
    guarda de idempotencia de SPEC-057, re.search por 'agent' entre
    aspas antes de inserir.
    """
    ...
```

`instalar.py` passa a importar e chamar este modulo dentro do ramo
`cliente == 'copilot'` em vez de manter a logica inline, sem mudar
nenhum comportamento observavel pra Camada 1, os testes de
`tests/test_instalar_copilot.py` de SPEC-057 continuam cobrindo esse
caminho sem alteracao.

### 3, `squad_instantiator.py` ganha materializacao condicional de `.github/agents/`

Novo argumento `--formato-cliente`, aceitando `claude`, `copilot` ou
`claude,copilot` (lista separada por virgula, cobre o modo Ambos sem
inventar um terceiro literal).

```python
parser.add_argument(
    "--formato-cliente",
    default="claude",
    help="Lista separada por virgula dos formatos de cliente da Fabrica instaladora, claude e/ou copilot. Default claude, preserva o comportamento de hoje pra instalacao antiga sem marcador.",
)
```

Constante nova, mesmo padrao de nome que `AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL`
ja usa em `instalar.py`:

```python
# scripts/squad_instantiator.py
AGENTES_ISOLADOS_QUE_DELEGAM = {
    "agente-vic-reviewer",
    "agente-vic-qa",
    "agente-vic-reviewer-guardrails",
}
```

Passo novo dentro de `main()`, depois da copia do template e da
checagem de token orfao, mesmo ponto onde o passo de SPEC-056 ja roda
pos-processamento condicional sobre o alvo final:

```python
# Materializacao condicional de agente isolado pro Copilot. So roda se
# 'copilot' estiver entre os formatos pedidos. .claude/agents/*.md
# continua sendo copiado sempre, sem condicao, e permanece a fonte de
# verdade pro lado Claude e pra propria traducao abaixo.
formatos = {f.strip() for f in args.formato_cliente.split(",") if f.strip()}
if "copilot" in formatos:
    agents_claude_dir = os.path.join(target_dir, ".claude", "agents")
    agents_copilot_dir = os.path.join(target_dir, ".github", "agents")
    if os.path.isdir(agents_claude_dir):
        os.makedirs(agents_copilot_dir, exist_ok=True)
        for nome in AGENTES_ISOLADOS_QUE_DELEGAM:
            origem = os.path.join(agents_claude_dir, f"{nome}.md")
            if not os.path.isfile(origem):
                continue
            with open(origem, "r", encoding="utf-8") as f:
                conteudo = f.read()
            delega_de_verdade = True  # os tres em AGENTES_ISOLADOS_QUE_DELEGAM ja sao, por definicao, os que uma skill lancadora chama
            convertido = traduzir_agente_isolado_para_copilot(conteudo, delega_de_verdade=delega_de_verdade)
            destino = os.path.join(agents_copilot_dir, f"{nome}.agent.md")
            with open(destino, "w", encoding="utf-8") as f:
                f.write(convertido)
            print(f"Agente isolado {nome} traduzido para Copilot em {destino}")
```

Decisao deliberada, `.claude/skills/*` NUNCA e duplicado pra
`.github/skills/*`, nem quando `copilot` esta entre os formatos. Pergunta
1 desta spec ja confirmou que o Copilot descobre `.claude/skills`
nativamente por padrao, `chat.agentSkillsLocations`. Duplicar geraria
slash command repetido no menu do Copilot, comportamento ja documentado
como pegadinha de comunidade durante a pesquisa de SPEC-061.

### 4, os dezoito arquivos sem delegacao viram tarefa de documentacao, nao de codigo

Nenhuma linha de codigo e necessaria pros dezoito arquivos que a
Pergunta 5 de SPEC-061 isolou como funcionando nativamente hoje via
Agent Skills. O trabalho aqui e so `docs/`, uma nota curta em
`template/.github/copilot-profiles/default.md` e
`java-microservices-agentic.md` confirmando ao operador humano que as
personas de produto ja aparecem como slash command no Copilot Chat
assim que o workspace for confiavel, sem passo manual adicional. Este
item nao entra no Plano de testes automatizado, so no Criterio de Saida
como checagem de prosa.

### 5, `squad_builder.py` repassa o novo argumento

```python
# scripts/squad_builder.py, dentro de run_builder()
cmd_instantiate = [
    sys.executable, str(repo_root / "scripts" / "squad_instantiator.py"),
    "--config", str(config_path), "--target", str(target_dir),
    "--formato-cliente", formato_cliente,
]
```

`formato_cliente` chega como parametro novo de `run_builder()` e de
`main()`, argumento `--formato-cliente` espelhando o de
`squad_instantiator.py`, default `"claude"` pra preservar retrocompatibilidade
de quem chama `squad_builder.py` direto sem passar a flag nova.

### 6, `instalar.py` grava o marcador de formato

```python
# instalar.py, funcao nova, chamada de dentro de instalar()
def _gravar_marcador_formato_cliente(repo_root, clientes):
    """Grava .squad-consultor/formato_cliente.json uma vez por repo_root,
    lista completa de clientes resolvida por obter_clientes(), cobre o
    modo Ambos corretamente porque le a lista inteira, nao o cliente da
    iteracao corrente. Nao entra em ARTEFATOS_RUNTIME, uma reinstalacao
    real regrava o marcador do zero de qualquer forma.
    """
    marcador = repo_root / ENGINE_DIR / "formato_cliente.json"
    valores = sorted({cliente for cliente, _ in clientes})
    with open(marcador, "w", encoding="utf-8") as f:
        json.dump({"clientes": valores}, f, ensure_ascii=False, indent=2)
        f.write("\n")
```

Chamada no mesmo ponto onde `instalar_motor()` ja roda, reaproveitando o
guard `motores_instalados` que ja existe:

```python
if not is_global and repo_root not in motores_instalados:
    instalar_motor(base_dir, repo_root)
    motores_instalados.add(repo_root)
    _gravar_marcador_formato_cliente(repo_root, clientes)
```

### 7, `squad-montador.agent.md` ganha passo novo

Entre o passo 1 atual, que confirma `squad_run.json`, e o passo 3 atual,
que monta a linha de comando de `squad_builder.py`, um passo novo,
renumerado como 2, empurrando os passos 2 a 13 atuais uma posicao pra
frente:

> **Passo 2, ler o formato de cliente instalado.** Leia
> `.squad-consultor/formato_cliente.json` com a ferramenta `read`. Campo
> `clientes`, lista de `claude` e/ou `copilot`. Arquivo ausente, trate
> como `["claude"]`, mesmo comportamento de hoje, instalacao antiga sem
> marcador nunca quebra. Monte o valor pra `--formato-cliente`, lista
> separada por virgula, e repasse ao invocar `squad_builder.py` no passo
> seguinte.

## Plano de testes

Seguir a disciplina de Reproducao Isolada de `docs/MVP-HARDENING-PLAN.md`,
vermelho antes contra o comportamento atual, verde depois, mesmo padrao
que SPEC-057 ja aplicou.

1. `tests/test_squad_instantiator_formato_cliente.py`, novo.
   1. `--formato-cliente claude` (ou omitido, default), alvo instanciado
      NAO tem `.github/agents/`, comportamento identico ao de hoje.
   2. `--formato-cliente copilot`, alvo instanciado tem
      `.github/agents/agente-vic-reviewer.agent.md`,
      `agente-vic-qa.agent.md`, `agente-vic-reviewer-guardrails.agent.md`,
      cada um com `tools` em formato de colchetes, `disable-model-invocation`
      e `user-invocable` presentes, nenhuma linha `infer:` sobrando.
   3. `--formato-cliente copilot`, `.claude/agents/*.md` continua
      presente no alvo, byte a byte igual ao fonte, a materializacao
      Copilot e aditiva, nunca substitui a fonte Claude.
   4. `--formato-cliente claude,copilot`, ambos os diretorios presentes
      e corretos.
   5. `--formato-cliente copilot`, `.github/skills/` continua NAO
      existindo no alvo, confirma a decisao deliberada do item 3 do
      Plano de correcao, sem duplicacao de skill.
2. `tests/test_instalar_formato_cliente_marcador.py`, novo.
   1. Instalacao com cliente Claude, `.squad-consultor/formato_cliente.json`
      gravado com `{"clientes": ["claude"]}`.
   2. Instalacao com cliente Copilot, `{"clientes": ["copilot"]}`.
   3. Instalacao com Ambos, `{"clientes": ["claude", "copilot"]}`, um
      unico arquivo gravado, nao dois, confirma reaproveitamento do
      guard `motores_instalados`.
   4. Modo global, `is_global=True`, nenhum marcador gravado, coerente
      com `instalar_motor()` tambem nao rodar nesse modo.
3. Teste de regressao, os seis testes de `tests/test_instalar_copilot.py`
   de SPEC-057 continuam passando sem alteracao, confirmando que a
   extracao do item 2 do Plano de correcao nao mudou comportamento
   observavel da Camada 1.
4. Validacao manual, fora do pytest, mesma ressalva estrutural que
   SPEC-057 registrou. Depois da correcao, abrir a squad de produto
   instanciada com `--formato-cliente copilot` dentro de uma instancia
   real de VS Code Copilot Chat e confirmar que `/vic-reviewer` ou
   `/vic-qa` conseguem de fato disparar `runSubagent` pro agente isolado
   correspondente, comparando contra o comportamento ja comprovado da
   squad `fabrica` citado na Resolucao do refinamento de SPEC-061. Esta
   validacao ao vivo fica registrada aqui como parte do Criterio de
   Saida deste spec, nao precisa de um SPEC-063 separado porque o
   formato alvo, `.github/agents/*.agent.md`, ja tem prova ao vivo
   funcionando pra Camada 1, reduzindo o risco que motivou SPEC-059 a
   existir separada de SPEC-057.

## Criterio de Saida

- `scripts/formato_cliente_adapter.py` novo, com a tabela de mapeamento
  de nome de ferramenta Claude pra VS Code confirmada contra a
  documentacao oficial atual antes de fechar, nao herdada de memoria.
- `instalar.py` usa o modulo novo no ramo `cliente == 'copilot'`, sem
  mudar comportamento observavel pra Camada 1, testes de SPEC-057 verdes
  sem alteracao.
- `instalar.py` grava `.squad-consultor/formato_cliente.json` corretamente
  nos tres cenarios, Claude, Copilot, Ambos, e nunca no modo global.
- `scripts/squad_instantiator.py` materializa `.github/agents/*.agent.md`
  pros tres agentes isolados so quando `copilot` esta no formato pedido,
  preserva `.claude/agents/*.md` intocado sempre, nunca duplica skill em
  `.github/skills/`.
- `scripts/squad_builder.py` repassa `--formato-cliente` de ponta a
  ponta, default `claude` preserva retrocompatibilidade de chamada
  direta sem a flag nova.
- `agent/squad-montador.agent.md` le o marcador antes de montar, com
  fallback seguro pra instalacao antiga sem marcador.
- As tres skills lancadoras, `vic-reviewer`, `vic-qa`, `guardrails-setup`,
  confirmadas neutras de cliente na propria prosa, ou ajustadas se a
  releitura do item 1 do Plano de correcao achar o contrario.
- Nota de documentacao adicionada aos perfis de `copilot-instructions.md`
  confirmando que as personas sem delegacao ja funcionam nativamente,
  item 4 do Plano de correcao.
- Suite de teste nova cobrindo os pontos do Plano de testes, vermelho
  confirmado antes da correcao, verde depois.
- `pytest tests/ -q` inteiro continua verde, nenhuma regressao na
  Camada 1 nem em nenhum outro modulo.
- Validacao manual dentro de uma instancia real de VS Code Copilot Chat
  feita e registrada, ponto 4 do Plano de testes.

## Limites

- Este spec fecha o desenho, causa raiz, plano de correcao, plano de
  teste e criterio de saida. **Nao autoriza a implementacao comecar
  nesta mesma sessao.** A decisao de adiar pra fora da janela de freeze
  da Fase 10 ja foi registrada explicitamente na Resolucao do
  refinamento de SPEC-061, escopo de nove arquivos excede o precedente
  de um a tres arquivos de SPEC-053/055/056/057/058. Implementacao
  autorizada so numa sessao seguinte, quando o freeze da Fase 10 acabar
  ou o dono do produto pedir explicitamente uma excecao pontual nova
  para este spec especifico.
- A tabela exata de mapeamento de nome de ferramenta Claude pra nome de
  ferramenta VS Code, dentro de `traduzir_agente_isolado_para_copilot`,
  fica deliberadamente aberta neste desenho. A pesquisa de refinamento
  achou a citacao "VS Code maps Claude-specific tool names to the
  corresponding VS Code tools" mas nao uma tabela completa e literal.
  Read, Grep, Glob, Bash, Write dos tres agentes isolados de produto
  precisam de confirmacao individual contra a documentacao oficial
  atual, ou contra o comportamento ja em producao dos seis agentes da
  Fabrica, no momento da implementacao, nao herdada por suposicao deste
  desenho.
- Este spec nao reabre nem contesta a decisao de SPEC-057 de nao
  adicionar o campo `agents` ao frontmatter Copilot. Os tres agentes
  isolados novos seguem a mesma decisao deliberada, sem `agents`
  explicito, default `*` da propria documentacao.
- A extensao GitHub Copilot Chat e software de terceiro fora do controle
  deste repositorio. Se uma versao futura implementar de verdade a
  descoberta de `.claude/agents` que a documentacao ja promete, este
  spec nao precisa ser desfeito, a materializacao em `.github/agents/`
  continua sendo o caminho comprovado e nao conflita com um suporte
  nativo que venha a existir depois, na pior hipotese fica redundante,
  nunca quebrada.
