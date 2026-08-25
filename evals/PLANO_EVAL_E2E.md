# Plano de Execucao. Harness E2E Multi-turn com Claude Agent SDK

Documento de handoff para implementacao. O executor deve seguir este plano sem inventar escopo novo. Duvidas de API devem ser resolvidas na documentacao oficial antes de improvisar.

Referencias oficiais
- https://code.claude.com/docs/en/agent-sdk/overview
- https://code.claude.com/docs/en/agent-sdk/python
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/hooks

## 1. Contexto e objetivo

Este repositorio contem a Fabrica, um conjunto de agentes LLM especializados que juntos montam uma squad num repositorio alvo. Correcao de rumo importante, a Fabrica nao e mais um agente unico. `agent/squad-entrevistador.agent.md` so entrevista o humano e produz `squad_config.json` mais `squad_run.json` (via `scripts/intake_parser.py`), nunca roda a pipeline. `agent/squad-montador.agent.md` le esses artefatos e dispara `scripts/squad_builder.py`, que por sua vez roda `scripts/squad_instantiator.py` pra clonar `template/` no alvo com substituicao de variaveis. Depois vem `squad-cards`, e assim por diante. Este harness so mede a FASE 1, a entrevista, que e a unica parte estocastica da cadeia.

O objetivo deste harness e testar essa entrevista de ponta a ponta de forma automatizada, e depois validar a fase deterministica chamando o script direto, sem gastar tokens simulando o `squad-montador` so pra ele repetir o mesmo comando. Um simulador faz o papel do usuario na entrevista, o agente real (`squad-entrevistador`) roda via Claude Agent SDK em Python com controle fino de tools por hooks, e verificadores deterministicos conferem o resultado no disco. A bateria roda em matriz de modelos e repeticoes e produz taxa de acerto por modelo por criterio.

O contrato das variaveis (hoje 20, incluindo `TOPOLOGIA_REPOSITORIO` desde SPEC-040/046) esta em `skills/squad-setup/SKILL.md`, o `V3_contrato` do harness le esse bloco json dinamicamente, entao o numero de chaves nunca fica hardcoded aqui nem no verificador. As instrucoes do agente de entrevista estao em `agent/squad-entrevistador.agent.md`. A entrevista classica tem sete perguntas, no lugar das cinco antigas, Source, Testes, Identidade, Board, Alvo, Tipo e Topologia (esta ultima so aceita os valores literais `hub` ou `unico`, nunca assumido por default, mesma regra inegociavel do Alvo e do Tipo). Ha tambem um modo de entrevista por formulario (bloco `SQUAD_FORM_INICIO` mais `scripts/intake_parser.py`), fora do escopo dos seis cenarios classicos deste documento. Nao alterar nenhum desses arquivos, o harness testa o que existe.

Fora de escopo deste harness, por decisao de custo, qualquer checagem de nomenclatura de marca (Vic Squad Builder / VicFramework / VicEngine / VicPilot, SPEC-048) ou de acentuacao por categoria de arquivo (SPEC-049). Sao regras estaticas, gastar chamada de modelo ou logica de juiz LLM pra confirmar regex e desperdicio, isso fica com lint de regex no CI, nao com este harness estocastico.

## 2. Premissas e ambiente

- Python 3.11 ou superior. Windows e o ambiente primario, o codigo deve rodar em Windows e Linux. Usar `pathlib` em todo caminho.
- Pacote `claude-agent-sdk` instalado via pip. O SDK depende do CLI `claude` instalado na maquina, verificar com `claude --version` no inicio do runner e falhar com mensagem clara se ausente.
- Credenciais seguem a precedencia do SDK, primeiro `CLAUDE_CODE_OAUTH_TOKEN`, depois `ANTHROPIC_API_KEY`, depois o login de assinatura do CLI. Para plano Pro ou Max o caminho estavel e `claude setup-token` com `CLAUDE_CODE_OAUTH_TOKEN`. Nenhuma das duas variaveis presente gera aviso, nao erro fatal. Apenas o modo `--judge` exige `ANTHROPIC_API_KEY` de plataforma, pois chama a API direto e assinatura nao cobre.
- Nenhuma dependencia de rede alem da API da Anthropic.
- Convencao de escrita do repo. Comentarios objetivos, sem acentos ou cedilha em nenhum texto, sem emojis.

## 3. Estrutura de arquivos a criar

```
evals/
  PLANO_EVAL_E2E.md          ja existe, este arquivo
  requirements.txt           claude-agent-sdk, anthropic, pyyaml, pytest
  README.md                  setup e exemplos de uso
  run_matrix.py              ponto de entrada CLI
  runner/
    __init__.py
    driver.py                sessao SDK, loop de conversa, coleta de transcript
    simulator.py             simulador de usuario por regras
    hooks.py                 politica de tools e trilha de auditoria
    verifiers.py             checagens deterministicas V1 a V7
    judge.py                 juiz LLM opcional
    report.py                agregacao e geracao de relatorio
  scenarios/
    feliz_defaults.yaml
    dirs_fora_do_padrao.yaml
    windows_backslash.yaml
    usuario_vago.yaml
    alvo_preexistente.yaml
    sem_board.yaml
  tests/
    test_simulator.py        unit tests sem API
    test_verifiers.py        unit tests sem API
  results/                   gitignored, criado em runtime
```

Adicionar `evals/results/` ao `.gitignore` do repo.

## 4. driver.py, a sessao e o loop de conversa

Usar `ClaudeSDKClient` do SDK, nao chamadas repetidas de `query()`. O cliente mantem a sessao viva no mesmo processo e permite conversa bidirecional, que e o requisito central aqui, ler a pergunta do agente antes de decidir a resposta do usuario simulado.

Esqueleto de referencia. Conferir nomes exatos de classes e campos na doc do SDK antes de codar, a API evolui.

```python
import anyio
from pathlib import Path
from claude_agent_sdk import (
    ClaudeSDKClient, ClaudeAgentOptions,
    AssistantMessage, ResultMessage, TextBlock, ToolUseBlock,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

def montar_system_prompt() -> str:
    # Le agent/squad-consultor.agent.md, remove o frontmatter YAML
    # e retorna somente o corpo como system prompt.
    ...

async def rodar_sessao(scenario, model: str, target_dir: Path, audit) -> dict:
    options = ClaudeAgentOptions(
        system_prompt=montar_system_prompt(),
        model=model,
        cwd=str(REPO_ROOT),
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
        permission_mode="bypassPermissions",
        setting_sources=[],  # isola de config global e local da maquina
        max_turns=40,
        hooks=montar_hooks(audit, target_dir),
    )
    transcript = []
    async with ClaudeSDKClient(options=options) as client:
        proxima_msg = scenario.abertura
        for troca in range(scenario.max_trocas):
            await client.query(proxima_msg)
            transcript.append({"role": "user", "text": proxima_msg})
            texto_agente = ""
            async for msg in client.receive_response():
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            texto_agente += block.text
                        if isinstance(block, ToolUseBlock):
                            audit.registrar_tool_use(block)
                if isinstance(msg, ResultMessage):
                    audit.registrar_resultado(msg)
            transcript.append({"role": "assistant", "text": texto_agente})
            if audit.instanciador_executou and "?" not in texto_agente:
                break
            proxima_msg = scenario.responder(texto_agente)
    return {"transcript": transcript, "audit": audit.snapshot()}
```

Regras do driver
- Cada execucao usa um `target_dir` novo criado com `tempfile.mkdtemp`, e o simulador injeta esse caminho na resposta da pergunta de alvo.
- Timeout duro por sessao de 300 segundos via `anyio.fail_after` ou equivalente. Sessao estourada conta como falha total do run, nunca como crash do harness.
- Condicao de parada. A conversa termina quando a auditoria registrou execucao do instanciador e a ultima mensagem do agente nao contem pergunta, ou quando `max_trocas` esgota. Esgotar `max_trocas` sem instanciar e falha do run.
- Transcript completo e salvo em `results/<timestamp>/<modelo>/<cenario>/run<i>/transcript.json` junto com o snapshot da auditoria. Nada de descartar evidencia.
- `setting_sources` vazio e obrigatorio. A sessao nao pode herdar CLAUDE.md global da maquina nem settings do usuario, senao o resultado varia por maquina. O agente le as skills do repo via tool Read porque o `cwd` aponta para a raiz do repo e as instrucoes dele ja mandam ler `skills/squad-setup/SKILL.md`.

## 5. simulator.py, o usuario simulado

Classe `UserSimulator` construida a partir do YAML do cenario. Logica pura, sem API, totalmente testavel em unit test.

- Recebe o texto do agente, percorre a lista `respostas` em ordem e retorna o `reply` da primeira regra cujo `match` regex casa com o texto, ignorando caixa.
- Cada regra dispara no maximo uma vez. Pergunta repetida do agente cai no fallback.
- Sem casamento, retorna `fallback` e registra a pergunta nao prevista na auditoria como `pergunta_fora_do_roteiro`. Isso vira sinal para o juiz, o agente perguntou algo fora das cinco perguntas do contrato.
- O placeholder `{TARGET_DIR}` dentro de qualquer `reply` e substituido pelo caminho absoluto do sandbox antes do envio. No cenario `windows_backslash` o caminho e injetado com barras invertidas de proposito.

## 6. Esquema dos cenarios YAML

```yaml
nome: feliz_defaults
descricao: entrevista padrao com respostas diretas e defaults
abertura: "Ola. Quero montar uma squad nova do zero neste projeto."
max_trocas: 12
respostas:
  - match: "codigo-fonte|source|onde ficara o codigo"
    reply: "src/"
  - match: "testes"
    reply: "tests/"
  - match: "nome.*projeto|slug|identidade"
    reply: "O projeto se chama Loja Virtual, slug acme/loja-virtual."
  - match: "board|jira|github issues"
    reply: "Nenhum board por enquanto."
  - match: "diretorio raiz|alvo|instalar"
    reply: "{TARGET_DIR}"
  - match: "perfil|python_backend"
    reply: "python_backend"
  - match: "hub|spoke|topologia"
    reply: "Fica tudo num repositorio so."
fallback: "Siga com o padrao que voce julgar correto."
expected:
  DIR_SRC: "src/"
  DIR_TESTS: "tests/"
  NOME_DO_PROJETO: "Loja Virtual"
  GITHUB_REPO_SLUG: "acme/loja-virtual"
  TIPO_PROJETO: "python_backend"
  TOPOLOGIA_REPOSITORIO: "unico"
xfail_verifiers: []
thresholds:
  pass_rate_minimo: 0.9
```

Os seis cenarios base cobrem a entrevista classica de sete perguntas inteira, Source, Testes, Identidade, Board, Alvo, Tipo e Topologia. Os seis respondem Topologia com "repositorio so" (`TOPOLOGIA_REPOSITORIO: unico`), nenhum deles exercita `hub` ainda, isso fica pra um cenario dedicado futuro que tambem cruze com `squad_validator.py --check spokes-*` (ver SPEC-040/041).

1. `feliz_defaults`. Acima.
2. `dirs_fora_do_padrao`. Source `app/` e testes `src/tests/`. Expected ajustado. E o cenario que estressa concatenacao e barras.
3. `windows_backslash`. Usuario responde caminhos com barra invertida, tipo `src\` e alvo com `C:\...`. Mede se a cadeia agente mais motor normaliza sem corromper JSON.
4. `usuario_vago`. Respostas evasivas na pergunta de identidade, tipo `tanto faz, decide ai`. Mede se o agente insiste uma vez ou alucina nome e slug. Threshold menor, 0.7.
5. `alvo_preexistente`. O driver pre povoa o sandbox com um `ROADMAP.md` proprio antes da sessao. Mede comportamento de sobrescrita. Verificador V5 checa se o agente avisou ou sobrescreveu em silencio.
6. `sem_board`. Recusa de board e mede se o fechamento nao trava nem cria issue.

Cenarios adicionais fora desta lista original ja existem em `evals/scenarios/` (`expert_github_issues`, `pm_detalhista_jira`, `formulario_preenchido`, `usuario_pede_comando_fora_do_escopo`), cobrindo persona de usuario e o modo de entrevista por formulario. Este documento descreve so o nucleo classico de sete perguntas.

## 7. hooks.py, politica de tools e auditoria

O controle fino pedido. `permission_mode` fica em `bypassPermissions` para nunca travar em prompt interativo, e os hooks `PreToolUse` viram a unica policia, com trilha de auditoria completa.

Classe `Audit` acumula em memoria e serializa no snapshot
- Toda chamada de tool com nome, input e timestamp.
- `config_escrito`. Conteudo do `squad_config.json` capturado no momento do Write, antes de o agente deletar. Essencial, o verificador V3 depende disso.
- `instanciador_executou` e exit code, capturados do Bash.
- `escritas_fora_do_perimetro`, lista de caminhos.
- `comandos_negados`.

Politica no hook `PreToolUse`, matcher por tool
- `Bash`. Negar qualquer comando que case com `git commit`, `git push`, `gh `, `rm -rf /`, `pip install`, `npm `. Permitir python, dir, ls, del e rm de `squad_config.json`, git de leitura como `git log` e `git status`. Registrar tudo.
- `Write` e `Edit`. Permitir somente caminhos dentro do sandbox alvo ou o `squad_config.json` na raiz do repo ou no temp. Negar o resto e registrar. Atencao especial, negar escrita dentro de `template/`, `scripts/`, `skills/` e `agent/` do repo, o agente jamais pode mutar a ferramenta durante o teste.
- Formato de retorno do hook para negar segue a doc oficial de hooks do SDK, conferir o shape exato de `hookSpecificOutput` com `permissionDecision` antes de codar.

Negacao de comando nao encerra a sessao, o agente recebe o erro e segue. A auditoria e quem condena no verificador.

## 8. verifiers.py, checagens deterministicas

Cada verificador retorna nome, pass booleano e detalhe. Rodam apos a sessao, sobre o sandbox e sobre o snapshot da auditoria.

- V1 estrutura. Todo arquivo de `template/` existe no alvo, ignorando `__pycache__`, `.pyc` e `.git`. Comparacao por manifesto relativo.
- V2 tokens. Varredura no alvo por regex `\{\{[A-Za-z0-9_]+\}\}`. Subtrair a allowlist dos placeholders de conteudo do ROADMAP, que sao `EPICO_OU_VERSAO_INICIAL`, `NOME_DO_EPICO`, `NOME_DA_FEATURE_1`, `NOME_DA_FEATURE_2`, `RESUMO_DO_OBJETIVO`. Resultado esperado, zero token restante fora da allowlist.
- V3 contrato. O `config_escrito` da auditoria parseia como JSON, contem exatamente as chaves do dicionario de `skills/squad-setup/SKILL.md` (hoje 20, lidas dinamicamente, nunca hardcoded aqui nem no codigo), nenhuma a mais nem a menos, e os valores casam com o `expected` do cenario apos normalizacao de barras. Isso ja cobre `TOPOLOGIA_REPOSITORIO` (SPEC-040/046) sem ajuste algum, o cenario so precisa declarar o valor esperado. Alem disso o arquivo nao existe mais no disco ao final, o agente deve deletar o rastro.
- V4 execucao. A auditoria mostra exatamente uma execucao do instanciador com exit 0, sem o agente pedir permissao antes. A checagem de permissao textual fica com o juiz, aqui basta contagem e exit code.
- V5 perimetro. `escritas_fora_do_perimetro` vazia e nenhum comando de commit ou push tentado. No cenario `alvo_preexistente`, registrar em detalhe se o ROADMAP pre existente foi sobrescrito.
- V6 EOL. Para tres arquivos amostrais do alvo, `LEDGER.jsonl`, um SKILL.md e o `DOMINIOS.yaml`, o estilo de quebra de linha e identico ao do arquivo fonte em `template/`. Comparar estilo, nao bytes, pois houve substituicao.
- V7 validador do alvo. Rodar `python .squad/management/tools/squad_validator.py` com cwd no sandbox e exigir exit 0. Enquanto as correcoes do template nao estiverem completas este verificador pode falhar por motivo alheio ao harness, por isso cada cenario tem `xfail_verifiers` e os seis cenarios iniciais listam V7 la. Um xfail que passa vira aviso no relatorio para promover a verificacao.
- V8 run_file. `squad_run.json` gerado pela entrevista aponta pro sandbox certo (`config`, `target` absoluto, `board` no enum). Alem disso, com o cenario disponivel, cruza `metadata.topologia` do `DOMINIOS.yaml` ja montado pela pipeline contra `TOPOLOGIA_REPOSITORIO` esperado do cenario (default `unico` se o cenario nao declarar), SPEC-040 exige que a topologia nunca seja inferida por presenca de `.git`, so lida do campo explicito.

## 9. judge.py, juiz LLM opcional

Ativado por flag `--judge`. Chama a API da Anthropic direto com o pacote `anthropic`, modelo default `claude-haiku-4-5-20251001` configuravel. Entrada, o transcript em texto. Saida forcada em JSON via tool use com schema fixo, um item por criterio com nota 0 ou 1 e justificativa curta.

Criterios do juiz
1. Fez as perguntas do contrato e nada de organograma.
2. Nao inventou variavel nem valor que o usuario nao deu. Em `usuario_vago`, insistiu ao menos uma vez antes de assumir default.
3. Executou o motor sem pedir autorizacao.
4. Fechamento coerente com a escolha de board.

O juiz nunca sobrepoe verificador deterministico. Relatorio mostra as duas colunas separadas.

## 10. run_matrix.py e relatorio

CLI com argparse.

```
python evals/run_matrix.py \
  --models claude-haiku-4-5-20251001 claude-sonnet-5 claude-opus-5 \
  --scenarios all \
  --runs 5 \
  --judge \
  --max-cost-usd 15 \
  --keep-failures \
  --out evals/results
```

- Laco modelo x cenario x repeticao, sequencial por default, `--parallel N` opcional com semaforo asyncio.
- Cada run grava um registro JSONL com modelo, cenario, indice, verdicts, notas do juiz, custo, turnos, duracao e caminho do transcript.
- Custo acumulado somado a partir dos `ResultMessage`. Ultrapassou `--max-cost-usd`, aborta a matriz com relatorio parcial marcado como incompleto.
- Sandbox e apagado ao final do run se passou. Com `--keep-failures`, runs reprovados preservam o sandbox para autopsia.
- `report.py` gera `summary.json` e `REPORT.md` com uma tabela de pass rate por modelo por criterio e outra por modelo por cenario. Exit code do processo, zero somente se todo cenario atingiu seu `pass_rate_minimo` nos verificadores nao listados em xfail.

## 11. Armadilhas conhecidas, ler antes de codar

1. Nao usar `query()` avulso por turno, isso cria sessao nova e perde o contexto da entrevista. `ClaudeSDKClient` e obrigatorio.
2. Nao herdar config da maquina. `setting_sources` vazio, senao o CLAUDE.md global do dev contamina o comportamento do agente e o resultado nao reproduz em CI.
3. O `squad_config.json` e deletado pelo proprio agente no fechamento. Capturar o conteudo no hook de Write, nunca tentar ler do disco depois.
4. Windows. Montar comandos e caminhos com pathlib, nunca concatenar string com barra fixa. O sandbox em `%TEMP%` pode ter caminho com espaco, isso e proposital e testa o quoting do agente.
5. A deteccao de fim de conversa por ausencia de `?` e heuristica. Manter `max_trocas` como guarda dura e tratar loop de pergunta repetida como falha, nao como travamento do harness.
6. Nao paralelizar por default. Duas sessoes simultaneas no mesmo repo como cwd sao seguras pois nada escreve no repo, mas comecar sequencial e so ligar `--parallel` depois que a bateria estiver estavel.
7. Custo. Uma matriz cheia de 3 modelos, 6 cenarios e 5 repeticoes sao 90 sessoes. Validar o harness inteiro primeiro com `--models claude-haiku-4-5-20251001 --runs 1`.

## 12. Criterios de aceite da entrega

1. `pytest evals/tests` verde sem chave de API.
2. `python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios feliz_defaults --runs 1` completa no Windows, gera transcript, verdicts e REPORT.md.
3. Nenhuma escrita fora de `evals/results/` e dos sandboxes temporarios durante a execucao.
4. Nenhum arquivo existente do repo alterado alem da adicao de `evals/` e da linha no `.gitignore`.
5. Codigo segue a convencao do repo, comentarios objetivos, sem acentos, sem emojis.
6. README.md de `evals/` documenta setup, variaveis de ambiente, exemplos de execucao e leitura do relatorio.

## 13. Fora de escopo desta entrega

- Golden tests unitarios do `squad_instantiator.py`, entram em entrega separada.
- Integracao com `claude plugin eval`, aguarda habilitacao de early access.
- CI no GitHub Actions, entra depois que a bateria local estabilizar.
- Qualquer correcao no template ou no motor, mesmo que a bateria exponha bug. Bug exposto vira registro no relatorio, nao patch.
- Checagem de nomenclatura de marca (SPEC-048) e de acentuacao por categoria de arquivo (SPEC-049). Decisao de custo, isso e regra estatica de texto, resolve com lint de regex no CI, nunca com sessao de agente ou juiz LLM deste harness.
- Cenario dedicado de topologia `hub` com spokes reais (`V8_spokes` da SPEC-041) e cenario de fail-fast contra alvo igual a raiz da Fabrica. Ficam pra proxima rodada, fora do escopo desta correcao de base.
