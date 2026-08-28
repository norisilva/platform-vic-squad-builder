---
id: SPEC-062
titulo: agentes isolados de produto nunca ganham traducao real pro mecanismo de subagente do Copilot, marcador de formato de cliente nunca persiste em disco
severidade: alto
status: corrigido
descoberto_em: 2026-08-27
corrigido_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-062-agentes-isolados-copilot-subagente-real.md (este arquivo)
  - instalar.py (nova funcao que grava o marcador de formato de cliente em `.squad-consultor/formato_cliente.json`)
  - scripts/formato_cliente_adapter.py (novo modulo, traduz `tools`/`disable-model-invocation`/`user-invocable` do formato de origem dos tres agentes isolados de produto pro formato Copilot, usado so por `squad_instantiator.py`; o ramo `cliente == 'copilot'` de `instalar.py` fica intocado, ver Plano de correcao item 2)
  - scripts/squad_instantiator.py (novo argumento `--formato-cliente`, novo passo de materializacao condicional de `.github/agents/*.agent.md` pros tres agentes isolados que delegam)
  - scripts/squad_builder.py (repassa `--formato-cliente` pro subprocess de `squad_instantiator.py`)
  - agent/squad-montador.agent.md (novo passo lendo `.squad-consultor/formato_cliente.json` antes de invocar `squad_builder.py`)
  - template/.claude/skills/vic-reviewer/SKILL.md, vic-qa/SKILL.md, guardrails-setup/SKILL.md (sem mudanca de prosa esperada, ver Plano de correcao item 1, confirmar durante implementacao que nenhuma delas hardcoda mecanismo de cliente)
  - tests/test_formato_cliente_adapter.py (novo, teste de unidade do modulo do item 2, achado da revisao adversarial)
  - tests/test_squad_instantiator_formato_cliente.py (novo)
  - tests/test_instalar_formato_cliente_marcador.py (novo)
  - tests/test_squad_builder.py (novo caso pro item 5, achado da revisao adversarial)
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
detalhe de SPEC-057. Desenho fechado e revisado adversarialmente,
implementacao autorizada, excecao de freeze concedida ao vivo pelo dono
do produto em 2026-08-27, ver secao Limites.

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

### 2, modulo novo pro formato de origem da Camada 2, Camada 1 fica intocada

**Correcao de escopo feita na revisao adversarial desta spec.** A
redacao original prometia um modulo "compartilhado pelos dois scripts"
como se uma unica funcao de parsing servisse os dois formatos de
origem. Isso e falso, os dois formatos de origem sao diferentes. Os seis
`agent/*.agent.md` da Fabrica ja chegam com `tools: ['read', 'vscode']`,
colchetes e aspas simples, e o ramo `cliente == 'copilot'` de
`instalar.py`, linhas 152 a 179 hoje, so PRESERVA esse bloco via regex
`tools:\s*\[.*\]` e insere `'agent'` condicionalmente, sem nenhum
parsing de string separada por virgula. Ja os tres agentes isolados de
produto, `template/.claude/agents/agente-vic-reviewer.md`,
`agente-vic-qa.md`, `agente-vic-reviewer-guardrails.md`, chegam como
`tools: Read, Grep, Glob, Bash, Write`, string separada por virgula sem
colchetes. Forcar as duas entradas por uma funcao so arriscaria quebrar
os seis testes de regressao de `tests/test_instalar_copilot.py` de
SPEC-057.

**Decisao registrada agora, pra proxima sessao nao decidir sozinha no
meio da implementacao.** O ramo `cliente == 'copilot'` de `instalar.py`
**fica byte a byte intocado**, sua logica de preservar colchetes e
injetar `'agent'` continua exatamente onde esta, protegendo a regressao
de SPEC-057. O modulo novo serve exclusivamente ao formato de origem da
Camada 2, string separada por virgula, e nao e importado por
`instalar.py` nenhum. O nome do arquivo de `arquivos_afetados` que cita
`instalar.py` acima se refere so ao item 6 deste plano, o marcador de
formato, nao a este item 2.

```python
# scripts/formato_cliente_adapter.py, novo modulo
"""Traduz frontmatter de agente isolado de produto do formato Claude
(`tools:` string separada por virgula, ja usado hoje em
template/.claude/agents/*.md) pro formato Copilot (`tools: [...]` com
colchetes, mesmo formato que agent/*.agent.md ja usa). Serve so a
Camada 2, o ramo `cliente == 'copilot'` de instalar.py (Camada 1) nao
importa este modulo e permanece intocado, ver item 2 do Plano de
correcao de SPEC-062."""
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

`scripts/squad_instantiator.py` importa e chama este modulo dentro do
passo novo do item 3 abaixo. `instalar.py` NAO importa este modulo,
correcao explicita da frase "compartilhado pelos dois scripts" da
redacao original.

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
# verdade pro lado Claude e pra propria traducao abaixo. Ramo else
# REMOVE a materializacao Copilot de execucao anterior, achado real da
# revisao adversarial desta spec, sem isso uma reinstanciacao que tira
# 'copilot' dos formatos deixa .github/agents/*.agent.md orfao,
# apontando pra um mecanismo que a propria squad nao pede mais.
formatos = {f.strip() for f in args.formato_cliente.split(",") if f.strip()}
agents_claude_dir = os.path.join(target_dir, ".claude", "agents")
agents_copilot_dir = os.path.join(target_dir, ".github", "agents")
if "copilot" in formatos:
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
    else:
        print(f"AVISO: {agents_claude_dir} nao existe, materializacao Copilot dos agentes isolados pulada.", file=sys.stderr)
elif os.path.isdir(agents_copilot_dir):
    # 'copilot' saiu dos formatos pedidos nesta execucao. Remove so os
    # tres arquivos que este passo escreve, nunca a pasta inteira, outro
    # agente customizado do operador pode morar no mesmo .github/agents/.
    for nome in AGENTES_ISOLADOS_QUE_DELEGAM:
        orfao = os.path.join(agents_copilot_dir, f"{nome}.agent.md")
        if os.path.isfile(orfao):
            os.remove(orfao)
            print(f"Removido {orfao}, 'copilot' nao esta mais entre os formatos pedidos.")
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

`instalar.py` hoje nao importa `json` (so `os`, `shutil`, `pathlib`,
`argparse`, `re`, confirmado por leitura direta do topo do arquivo).
Adicionar `import json` junto com a funcao nova abaixo, achado da
revisao adversarial desta spec, pra ninguem esquecer na implementacao.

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

**Correcao de sequencia feita na revisao adversarial desta spec.** O
passo novo entra logo depois do passo 1 atual (confirma `squad_run.json`)
e empurra os passos 2 a 13 atuais uma posicao pra frente. Isso significa
que o passo imediatamente seguinte ao novo Passo 2 continua sendo a
pergunta de `git init` (passo 2 atual, vira passo 3), NAO a invocacao de
`squad_builder.py` (passo 3 atual, vira passo 4). O valor lido no novo
Passo 2 so e consumido dois passos depois, no futuro Passo 4. A redacao
original desta spec dizia "repasse no passo seguinte", impreciso,
corrigido abaixo com a redacao completa dos dois passos afetados.

> **Passo 2, ler o formato de cliente instalado (novo).** Leia
> `.squad-consultor/formato_cliente.json` com a ferramenta `read`. Campo
> `clientes`, lista de `claude` e/ou `copilot`. Arquivo ausente, trate
> como `["claude"]`, mesmo comportamento de hoje, instalacao antiga sem
> marcador nunca quebra. Guarde o valor, lista separada por virgula, por
> exemplo `claude,copilot`, pra usar no Passo 4.
>
> **Passo 3 (era Passo 2), git init.** Sem mudanca de conteudo, so
> renumerado. Pergunte ao humano, "Este diretorio ja possui um
> repositorio Git? Se nao, deseja que eu inicialize um (git init) agora?".
>
> **Passo 4 (era Passo 3), invocar o construtor deterministico (linha de
> comando alterada).** Invoque
> `python scripts/squad_builder.py --run-file squad_run.json --formato-cliente <valor-do-passo-2>`,
> com `--git-init` anexado se o Passo 3 pediu inicializacao. `<valor-do-passo-2>`
> e a lista separada por virgula lida no novo Passo 2, por exemplo
> `claude,copilot` ou so `claude` no fallback de marcador ausente.

## Plano de testes

Seguir a disciplina de Reproducao Isolada de `docs/MVP-HARDENING-PLAN.md`,
vermelho antes contra o comportamento atual, verde depois, mesmo padrao
que SPEC-057 ja aplicou.

**Correcoes e adicoes feitas na revisao adversarial desta spec**, oito
lacunas reais achadas contra o padrao ja estabelecido no repositorio,
listadas antes da renumeracao final abaixo pra rastreabilidade.

1. `tests/test_formato_cliente_adapter.py`, novo, faltava por completo
   na redacao original, o modulo novo do item 2 do Plano de correcao
   nao tinha nenhum teste de unidade proprio, so seria tocado
   indiretamente pelo teste de integracao do item seguinte. Padrao de
   `tests/test_squad_instantiator_if_hub.py`, chama as duas funcoes
   direto, sem tocar disco.
   1. `tools_claude_para_lista("Read, Grep, Glob, Bash, Write")` devolve
      a lista de nomes VS Code esperada, contra a tabela fechada no
      Limites atualizado desta spec.
   2. `traduzir_agente_isolado_para_copilot` chamada duas vezes seguidas
      sobre o mesmo texto de entrada produz o mesmo resultado, `'agent'`
      nao duplica, mesma guarda de idempotencia que SPEC-057 ja tem.
2. `tests/test_squad_instantiator_formato_cliente.py`, novo.
   1. `--formato-cliente claude` (ou omitido, default), alvo instanciado
      NAO tem `.github/agents/`, comportamento identico ao de hoje.
   2. `--formato-cliente copilot`, alvo instanciado tem
      `.github/agents/agente-vic-reviewer.agent.md`,
      `agente-vic-qa.agent.md`, `agente-vic-reviewer-guardrails.agent.md`,
      cada um com `tools` em formato de colchetes, `disable-model-invocation: true`
      exato (valor travado, nao so presenca, os tres fontes ja tem
      `disable-model-invocation: true`, a traducao preserva sem alterar,
      mesmo rigor de `test_triagem_disable_true_os_outros_cinco_false`
      de SPEC-057) e `user-invocable: true` presente, nenhuma linha
      `infer:` sobrando.
   3. `--formato-cliente copilot`, `.claude/agents/*.md` continua
      presente no alvo, byte a byte igual ao fonte, a materializacao
      Copilot e aditiva, nunca substitui a fonte Claude.
   4. `--formato-cliente claude,copilot`, ambos os diretorios presentes
      e corretos.
   5. `--formato-cliente copilot`, `.github/skills/` continua NAO
      existindo no alvo. Nota de rigor, achado da revisao adversarial,
      este caso e verdadeiro hoje pra QUALQUER formato, inclusive antes
      desta spec existir, porque `template/` nunca teve `.github/skills/`
      fisicamente. Mantido como rede de seguranca contra regressao
      futura, mas registrado aqui que ele nao prova de forma ativa a
      decisao do item 3 do Plano de correcao por si so.
   6. Idempotencia, achado da revisao adversarial, padrao ja usado em
      `tests/test_pipeline_e2e.py` ("Golden Run" e "Idempotencia Run").
      Rodar `squad_instantiator.py` com `--formato-cliente copilot`
      duas vezes seguidas contra o mesmo alvo, sucesso nas duas rodadas,
      conteudo dos tres `.agent.md` gerados identico na segunda rodada.
   7. Regressao de formato, achado da revisao adversarial, cenario
      inverso do 2.6. Rodar primeiro com `--formato-cliente claude,copilot`,
      depois com `--formato-cliente claude` sozinho contra o MESMO alvo,
      e confirmar que os tres `.agent.md` em `.github/agents/` da
      primeira rodada foram removidos pela segunda, provando o ramo
      `elif` de remocao de orfao do item 3 do Plano de correcao.
   8. Alvo sem `.claude/agents/` (cenario raro, essa pasta hoje vem
      sempre do template de forma incondicional, mas o guard existe no
      pseudocodigo do item 3), `--formato-cliente copilot` nao quebra,
      so imprime o aviso e segue sem materializar nada em
      `.github/agents/`.
3. `tests/test_instalar_formato_cliente_marcador.py`, novo.
   1. Instalacao com cliente Claude, `.squad-consultor/formato_cliente.json`
      gravado com `{"clientes": ["claude"]}`.
   2. Instalacao com cliente Copilot, `{"clientes": ["copilot"]}`.
   3. Instalacao com Ambos, `{"clientes": ["claude", "copilot"]}`, um
      unico arquivo gravado, nao dois, confirma reaproveitamento do
      guard `motores_instalados`.
   4. Modo global, `is_global=True`, nenhum marcador gravado, coerente
      com `instalar_motor()` tambem nao rodar nesse modo.
4. Teste de regressao, os seis testes de `tests/test_instalar_copilot.py`
   de SPEC-057 continuam passando sem alteracao, confirmando que
   `instalar.py` ficou byte a byte intocado no ramo `cliente == 'copilot'`,
   correcao de escopo do item 2 do Plano de correcao.
5. `tests/test_squad_builder.py`, novo caso, achado da revisao
   adversarial, faltava cobertura do item 5 do Plano de correcao apesar
   de aparecer como bullet propria do Criterio de Saida. Mesmo estilo de
   `test_builder_golden_via_config_e_target`, ja existente, chamar
   `squad_builder.py` via subprocess com `--formato-cliente copilot` e
   confirmar que `squad_instantiator.py` recebeu o parametro e
   materializou os agentes isolados no alvo.
6. Checagem de conteudo do fallback em `squad-montador.agent.md`, achado
   da revisao adversarial. Prosa de prompt lida por um agente LLM, nao
   da pra testar comportamento via pytest deterministico, mas o arquivo
   `.agent.md` em si e testavel por leitura de texto, mesmo estilo dos
   testes de frontmatter ja existentes. Confirmar por leitura direta que
   o novo Passo 2 contem a instrucao de fallback pra `["claude"]` quando
   o marcador esta ausente, texto exato a decidir na implementacao.
7. Validacao manual, fora do pytest, mesma ressalva estrutural que
   SPEC-057 registrou. Depois da correcao, abrir a squad de produto
   instanciada com `--formato-cliente copilot` dentro de uma instancia
   real de VS Code Copilot Chat e confirmar que `/vic-reviewer` ou
   `/vic-qa` conseguem de fato disparar `runSubagent` pro agente isolado
   correspondente, comparando contra o comportamento ja comprovado da
   squad `fabrica` citado na Resolucao do refinamento de SPEC-061.
   Inclui tambem rodar `squad-montador` uma vez contra uma Fabrica sem
   `.squad-consultor/formato_cliente.json` (instalacao anterior a esta
   spec) e confirmar o fallback pra `claude` na pratica, nao so por
   leitura de texto. Esta validacao ao vivo fica registrada aqui como
   parte do Criterio de Saida deste spec, nao precisa de um SPEC-063
   separado porque o formato alvo, `.github/agents/*.agent.md`, ja tem
   prova ao vivo funcionando pra Camada 1, reduzindo o risco que
   motivou SPEC-059 a existir separada de SPEC-057.

## Criterio de Saida

- `scripts/formato_cliente_adapter.py` novo, usado so por
  `squad_instantiator.py`, com a tabela de mapeamento de nome de
  ferramenta Claude pra VS Code confirmada contra a documentacao oficial
  atual antes de fechar, nao herdada de memoria.
- `instalar.py` fica byte a byte intocado no ramo `cliente == 'copilot'`,
  correcao de escopo do Plano de correcao item 2, testes de SPEC-057
  verdes sem alteracao.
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
  fallback seguro pra instalacao antiga sem marcador, checado por
  leitura de conteudo (Plano de testes item 6) e por validacao manual
  ao vivo (item 7).
- Reinstanciacao com `copilot` saindo dos formatos remove os tres
  `.github/agents/*.agent.md` orfaos da rodada anterior, Plano de testes
  item 2.7.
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

- **Excecao de freeze concedida, 2026-08-27, mesma sessao.** A redacao
  original desta secao adiava a implementacao pra fora da janela de
  freeze da Fase 10, escopo de nove arquivos excedendo o precedente de
  um a tres arquivos de SPEC-056/057/058, as tres specs cuja propria
  secao Limites usa a citacao literal "excecao deliberada pedida direto
  pelo dono do produto durante a propria sessao de hardening" (SPEC-055
  nao usa essa linguagem, ela segue o padrao vizinho de "desenho fechado
  agora, implementacao autorizada em sessao seguinte" sem invocar
  excecao de freeze nenhuma, e SPEC-053 registra sua justificativa em
  `specifications/README.md`, nao na propria secao Limites, correcoes
  feitas aqui apos a revisao adversarial apontar que a redacao anterior
  citava as cinco specs juntas sem essa distincao). O dono do produto
  disse ao vivo, nesta mesma sessao, textualmente, "temos que resolver a
  questao do copilot hj", nao havendo nenhuma outra questao de Copilot
  em aberto na sessao alem do gap de subagente isolado que este spec
  documenta. Isso e tratado aqui como a mesma classe de autorizacao
  explicita que SPEC-056/057/058 ja registraram, aplicada a este spec.
  **Ressalva registrada pela propria revisao adversarial**, o freeze
  (`docs/MVP-HARDENING-PLAN.md`, secao Correcao Cirurgica) exige so que
  tocar mais de um modulo seja "discutido antes de aplicar", nao que a
  implementacao saia fatiada em commits separados. Nao ha exigencia
  formal de multi-commit aqui. Ainda assim, dada a dependencia real
  entre os itens do Plano de correcao, o item 2 (modulo novo) e pre
  requisito do item 3 (instanciador), que e pre requisito do item 5
  (builder), que e pre requisito do item 7 (montador), enquanto o item 1
  (releitura das tres skills) e gate de leitura que deve vir primeiro e
  os itens 4 e 6 sao independentes, a ordem recomendada de implementacao
  e, 1) item 1 como gate, 2) item 6 com teste novo, 3) item 2 com os
  seis testes de regressao de SPEC-057 confirmados verdes sem alteracao,
  4) item 3 com o Plano de testes item 2 completo, 5) item 5, 6) item 7,
  7) item 4, com `pytest tests/ -q` inteiro verde conferido apos cada
  etapa, nao so no final, e a validacao manual ao vivo por ultimo. Isso
  e recomendacao de sequenciamento por risco, nao clausula de freeze.
- SPEC-062 nao cobre desinstalacao da squad de produto (Camada 2).
  **Achado real da revisao adversarial, nenhuma rotina de desinstalar
  squad de produto existe hoje em lugar nenhum do repositorio**,
  `desinstalar()` em `instalar.py` conhece so os agentes da Fabrica,
  Camada 1, e apaga `ENGINE_DIR` inteiro, sem nenhuma nocao dos tres
  agentes isolados nem do `.github/agents/*.agent.md` que este spec
  passa a materializar no alvo de produto. Essa lacuna e pre-existente
  ao spec, nao introduzida por ele, e fica deliberadamente fora do
  escopo aqui. Decisao registrada, uma vez implementado este spec, o
  unico jeito de remover os tres arquivos `.github/agents/*.agent.md` de
  uma squad de produto e reinstanciar com `--formato-cliente claude`
  sozinho, item 3 do Plano de correcao ja cobre esse caminho. Uma
  rotina de desinstalacao completa da squad de produto fica registrada
  como candidata a spec futura, fora desta.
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

## Resolucao

Corrigido em 2026-08-27, branch
fix/spec-062-agentes-isolados-copilot-subagente-real, ciclo vermelho
antes verde depois conforme a secao Reproducao Isolada de
docs/MVP-HARDENING-PLAN.md, ordem de implementacao seguindo a
recomendacao de sequenciamento da secao Limites, `pytest tests/ -q`
inteiro conferido apos cada etapa, nao so no final.

**Item 1, gate de leitura.** As tres skills lancadoras,
`template/.claude/skills/vic-reviewer/SKILL.md`, `vic-qa/SKILL.md` e
`guardrails-setup/SKILL.md`, relidas por completo. Nenhuma hardcoda
mecanismo de cliente, a formula em uso e sempre generica, "lance o
agente X" ou "invoque". Nenhuma referencia a Task tool nem a
`runSubagent` por nome em nenhuma das tres. Nenhuma edicao de prosa
feita nelas, confirmando a hipotese da propria spec.

**Item 6, marcador de formato.** `instalar.py` ganhou `import json` e a
funcao `_gravar_marcador_formato_cliente(repo_root, clientes)`, chamada
dentro do guard `motores_instalados` existente, gravando
`.squad-consultor/formato_cliente.json` com a lista ordenada de
clientes resolvida por `obter_clientes()`. `tests/test_instalar_formato_cliente_marcador.py`,
novo, 4 testes, cobrindo Claude, Copilot, Ambos (um unico arquivo,
guard reaproveitado) e modo global (nenhum marcador gravado). Vermelho
confirmado antes, 3 dos 4 falhando contra o codigo antigo. Os 6 testes
de `tests/test_instalar_copilot.py` de SPEC-057 continuam verdes sem
nenhuma alteracao em `instalar.py` fora da adicao isolada acima.

**Item 2, `scripts/formato_cliente_adapter.py`.** Modulo novo, usado so
por `squad_instantiator.py`, `instalar.py` nao importa. Tabela de
mapeamento `TOOLS_CLAUDE_PARA_VSCODE` fechada durante a implementacao,
confirmada contra a doc oficial atual (`code.visualstudio.com/docs/agents/run/subagents`
e `.../agent-customization/custom-agents`, fetch ao vivo nesta sessao)
e contra o comportamento ja em producao dos seis `agent/*.agent.md` da
Fabrica. A doc oficial confirma a existencia do mapeamento ("VS Code
maps Claude-specific tool names to the corresponding VS Code tools") e
documenta o exemplo literal `tools: ['agent', 'read', 'search', 'edit']`
na pagina de subagents, mas nao publica uma tabela completa. Decisao
registrada, `read` -> `read`, `grep` -> `search`, `glob` -> `search`
(Grep e Glob colapsam no mesmo `search` documentado, sem tool literal
de glob na doc), `bash` -> `execute` (mesmo nome ja comprovado
funcionando de verdade em producao pelos agentes da Fabrica, SPEC-057,
preferido a um `runCommands` nao testado nesta extensao), `write` ->
`edit` (nome literal do exemplo oficial). `tests/test_formato_cliente_adapter.py`,
novo, 8 testes, chamando as duas funcoes direto sem tocar disco.
Vermelho confirmado, `ModuleNotFoundError` contra o modulo inexistente.
Os 6 testes de regressao de SPEC-057 conferidos verdes de novo depois.

**Item 3, `squad_instantiator.py`.** Novo argumento `--formato-cliente`
(default `claude`), nova constante `AGENTES_ISOLADOS_QUE_DELEGAM` e nova
funcao `_materializar_agentes_isolados_copilot(target_dir, formato_cliente)`,
chamada em `main()` logo depois do bloco de selecao de perfil de Copilot
de SPEC-056. Logica identica ao pseudocodigo do Plano de correcao,
extraida em funcao propria (mesmo padrao de `_remover_entradas_dominios`
e `_validar_marcadores_if_hub` ja existentes neste arquivo) exatamente
para o subitem 8 do Plano de testes poder chamar o cenario raro, alvo
sem `.claude/agents/`, sem precisar reconstruir esse estado via `main()`
inteiro, que sempre recria essa pasta a partir do template. `tests/test_squad_instantiator_formato_cliente.py`,
novo, 8 testes cobrindo os oito subitens do Plano de testes, os sete
primeiros via subprocess real contra `main()`, o oitavo chamando a
funcao direto. Vermelho confirmado, `unrecognized arguments:
--formato-cliente` e `AttributeError` contra o codigo antigo.

**Item 5, `squad_builder.py`.** `run_builder()` e `main()` ganharam o
parametro `formato_cliente` (default `"claude"`), repassado como
`--formato-cliente` pro subprocess de `squad_instantiator.py`. Dois
casos novos em `tests/test_squad_builder.py`, repasse da flag ate o
alvo final materializar os tres `.agent.md`, e retrocompatibilidade sem
a flag preservando o comportamento de hoje. Vermelho confirmado, o
primeiro caso falhava com `unrecognized arguments`.

**Item 7, `agent/squad-montador.agent.md`.** Novo Passo 2, le
`.squad-consultor/formato_cliente.json` com fallback pra `["claude"]`
quando ausente, com a redacao exata fechada na revisao adversarial da
spec. Passos antigos 2 a 13 renumerados pra 3 a 14, o antigo Passo 3
(invocar `squad_builder.py`) virou Passo 4 com a linha de comando
levando `--formato-cliente <valor-do-passo-2>`. As duas referencias
cruzadas da secao Aprovacao Educacional dos Cards, "passo 9" e "passo
10", atualizadas pra "passo 10" e "passo 11". `tests/test_squad_montador_agent_formato_cliente.py`,
novo, 6 testes de leitura de texto confirmando o novo Passo 2, o
fallback, a renumeracao e as referencias cruzadas corrigidas.

**Item 4, documentacao dos perfis de Copilot.** Nota curta adicionada
em `template/.github/copilot-profiles/default.md` e
`java-microservices-agentic.md`, secao "Personas de produto no Copilot
Chat", confirmando ao operador que as personas ja aparecem como slash
command assim que o workspace for confiavel, sem passo manual. Sem
teste automatizado, conforme o proprio item 4 do Plano de correcao.

`pytest tests/ -q` completo, 419 passed, 3 skipped, conferido depois de
cada etapa acima, nenhuma regressao em nenhum modulo, os tres skips sao
os mesmos ja preexistentes de fixture desabilitada.

**Ressalva sobre o Plano de testes item 7, validacao manual.** A sessao
que implementou este spec nao tem ferramenta de automacao de interface
grafica nem de controle interativo do VS Code, so shell e edicao de
arquivo. Os dois pontos que exigem uma instancia real de VS Code
Copilot Chat, `/vic-reviewer` ou `/vic-qa` disparando `runSubagent` de
verdade, e o fallback do marcador ausente observado ao vivo por um
agente rodando dentro do Copilot Chat, NAO foram executados por esta
sessao, diferente do que o restante deste documento cobre. Preparado
como apoio pro dono do produto fechar esse ponto, sem precisar montar
nada do zero.

- Squad de produto ja instanciada com `--formato-cliente copilot`, via
  `squad_builder.py` real, guardrails `squad_validator.py` conferido
  (12 verificacoes em 31 arquivos, OK), pronta pra abrir no VS Code e
  testar `/vic-reviewer` ou `/vic-qa` no Copilot Chat.
- Fabrica instalada em formato Copilot com o marcador
  `.squad-consultor/formato_cliente.json` removido em seguida, simulando
  uma instalacao anterior a esta spec, pronta pra abrir no VS Code,
  rodar a entrevista e o `squad-montador`, e observar se o novo Passo 2
  cai mesmo no fallback `claude` sem quebrar.

Os dois caminham ficaram fora deste repositorio, dentro do diretorio de
scratchpad da sessao que implementou, efemero por natureza. Se esse
diretorio ja tiver sido limpo quando este documento for lido, os dois
comandos abaixo reproduzem os dois cenarios em qualquer maquina com o
repositorio clonado.

```
python scripts/squad_builder.py --config <config.json> --target <alvo> --formato-cliente copilot
```

```
python instalar.py --destino <fabrica-alvo>
# escolher opcao 2 (Copilot) na pergunta interativa, depois apagar
# <fabrica-alvo>/.squad-consultor/formato_cliente.json
```

Ate o dono do produto confirmar os dois pontos ao vivo, o Criterio de
Saida deste spec fica completo em tudo que e testavel por
`pytest`, com esta unica pendencia registrada aqui, no mesmo espirito
da ressalva que SPEC-057 registrou pra SPEC-059, mas sem abrir spec
nova, exatamente como a secao Plano de testes item 7 desta spec ja
previu.
