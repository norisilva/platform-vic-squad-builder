---
id: SPEC-055
titulo: board_sync.py descarta labels de tipo e status na criacao de issue no GitHub
severidade: alto
status: planejado
descoberto_em: 2026-08-26
fase: 10
arquivos_afetados:
  - specifications/SPEC-055-board-sync-labels-tipo-status.md (este arquivo)
  - template/.squad/management/tools/board_sync.py (a corrigir, nenhuma linha ainda alterada)
  - template/.squad/management/tools/tests/test_board_sync.py (cobertura nova, a escrever)
  - docs/BUG_TRACKER.md (entrada BUG-022, a registrar so quando o fix fechar de verdade)
---

## Objetivo

Fechar o contrato dos campos `type` e `status` por card em `board_sync.py`, quando
presentes, e leva-los como `--label` adicional em toda issue GitHub criada, ao
lado do label de `servico` que ja existe desde SPEC-039. Fechar tambem o
fallback seguro nos dois pontos onde a informacao pode faltar, campo ausente no
card e label ainda inexistente no repositorio de destino, sem nunca deixar a
ausencia de taxonomia impedir a criacao da issue.

## Achado, confirmado direto no codigo real e numa sessao real de squad em producao

`board_sync.py`, funcao `create_github_issue`, so aceita um parametro de label
hoje, `servico`, herdado do contrato fechado em
[SPEC-039](SPEC-039-board-multi-repositorio-github-jira.md). Confirmado lendo o
arquivo inteiro em `template/.squad/management/tools/board_sync.py`, linha 132
a 139, e reconfirmado na chamada feita por `process_cards`, linha 274 a 281,
nenhuma leitura de `type` nem de `status` existe em nenhum dos dois pontos.

O gap nao e teorico. Numa sessao real de operacao do squad da iniciativa
vendas atacado b2b patinetes, a persona vic-pm consolidou `backlog.md` e
`technical_tasks.md` num `cards_manifest.json` completo, cinco epicos, quinze
historias, cincoenta tarefas, cada item ja carregando os campos `type` e
`status` formatados como texto literal de label, exemplo `type:task` e
`status:backlog`. Ao fechar a sessao pro orquestrador humano, a propria vic-pm
registrou a ressalva de que `board_sync.py` hoje so aplica `servico` como
label, e como nenhuma das cincoenta tarefas tinha `servico` preenchido, porque
so existe um repositorio configurado ainda, as labels `type:task` e
`status:backlog` do manifesto completo nunca chegavam como label real de issue
no GitHub, ficavam so dentro do JSON. O dono do produto confirmou o mesmo
sintoma testando por conta propria contra o board real antes de pedir esta
spec.

Nota de apuracao. O relato original que motivou essa investigacao citava
SPEC-054 como se fosse a especificacao da maquina de estados do board.
Conferido por leitura direta, SPEC-054 deste repositorio e sobre busca client
side na documentacao html, sem nenhuma relacao com board. Essa citacao nao
corresponde a nenhuma spec real de board neste repositorio e nao deve ser
repetida como referencia, mas o sintoma tecnico em si foi confirmado por dois
caminhos independentes da citacao errada, leitura direta do codigo de
`board_sync.py` e teste real do dono do produto contra o board, entao a
citacao errada nao muda o achado.

## Contrato dos campos `type` e `status`, fechado

`card.get("type")` e `card.get("status")` devolvem string ja formatada como
texto literal de label, mesma convencao que `servico` ja usa, exemplo
`type:task`, `type:feature`, `type:epic`, `status:backlog`. `board_sync.py`
nunca concatena prefixo nem transforma esse valor, usa exatamente o texto que
o card trouxer, mesmo espirito do contrato de `servico` fechado em SPEC-039,
que tambem usa o valor literal sem formula.

Ausente ou vazio em qualquer um dos dois campos significa que aquele label
especifico nao entra na chamada, sem erro, sem log. Card sem os campos novos
se comporta identico a hoje. Isso cobre o deck fundacional fixo de
`scripts/squad_cards_generator.py`, que nunca tem `type` nem `status`,
`board_sync.py` nao passa a exigir que ele ganhe esses campos.

## Decisao de desenho, julgada por painel de tres propostas independentes

Ponto mais dificil do desenho, garantir que a issue nunca deixe de ser criada
so porque um valor de label como `type:task` ainda nao existe como label real
dentro do repositorio GitHub de destino, cenario certo na primeira
sincronizacao de qualquer repo novo. Tres desenhos tecnicos independentes
foram produzidos e depois avaliados por uma sintese cetica, cada um
verificando o comportamento real do GitHub CLI direto no codigo fonte publico
de `cli/cli`, nunca por suposicao.

Confirmado pelos tres desenhos e reconfirmado pelo julgamento final, `gh issue
create` resolve todos os nomes passados em `--label` antes de criar a issue de
fato. Se um nome nao existir no repo, nenhuma issue chega a ser criada, sem
estado parcial pra limpar depois, mensagem de erro sempre no formato `could
not add label`, apontando um nome por vez.

Confirmado tambem, achado que descartou a proposta mais simples das tres, `gh
label create` com a flag `--force` sorteia uma cor aleatoria pro label antes
mesmo de checar se ele ja existe, e so troca a cor de um label existente
quando `--force` esta presente. Chamar `gh label create --force` sem passar
`--color` em toda rodada do `board_sync` ficaria trocando a cor do label de
taxonomia a cada execucao, defeito real, nao hipotetico, achado durante o
proprio julgamento desta spec.

Desenho final adotado, sintese das tres propostas.

Primeiro, tenta criar a issue direto com todos os labels desejados, `servico`,
`type` e `status` quando presentes. Nenhuma chamada extra de checagem previa,
o proprio GitHub e a fonte de verdade, sem cache em memoria, sem `gh label
list`.

Segundo, se a chamada falhar com a mensagem especifica `could not add label`
apontando um nome, cria esse label no repositorio via `gh label create` com
uma cor fixa explicita, nunca `--force`, e tenta criar a issue de novo com a
lista de labels intacta.

Terceiro, se a criacao do label falhar por qualquer outro motivo, ou se o
mesmo nome for recusado de novo depois de uma tentativa de criacao, remove so
esse nome da lista, registra aviso em stderr no mesmo padrao `[AVISO]` ja
usado em `adicionar_ao_project`, e segue tentando criar a issue sem ele. A
issue nunca deixa de ser criada so por causa de taxonomia faltando.

## Pseudocodigo de referencia

Ponto de entrada das chamadas novas em `process_cards`, mesmo idioma que
`servico` ja usa hoje.

```python
for card, repo_resolvido in zip(cards, repos_por_card):
    titulo = card.get("titulo", "Card sem titulo")
    descricao = card.get("descricao", "")
    persona = card.get("persona", "Unassigned")
    prioridade = card.get("prioridade", "P1")
    servico = str(card.get("servico") or "").strip()
    tipo = str(card.get("type") or "").strip()
    status_card = str(card.get("status") or "").strip()
    titulo_formatado = f"[{prioridade}] {titulo}"
    create_github_issue(
        titulo_formatado, descricao, persona, repo_resolvido, dry_run,
        numero_project, dono_project,
        servico or None, tipo or None, status_card or None,
    )
```

`create_github_issue` reescrita, busca de idempotencia inalterada no topo,
so a parte de criacao muda.

```python
import re

PADRAO_LABEL_INEXISTENTE = re.compile(r"could not add label: '(.+)' not found")

# Cor fixa neutra. gh label create sem --force nunca atualiza a cor de um
# label que ja existe, so falha com "already exists", tratado abaixo como
# sucesso. --force foi descartado de proposito, sorteia cor nova antes de
# checar se o label ja existe, trocaria a cor do label de taxonomia a cada
# rodada do board_sync.
COR_LABEL_TAXONOMIA = "ededed"


def extrair_label_inexistente(stderr):
    """Devolve o nome do label que gh issue create acusou como inexistente
    no repo, a partir do stderr real, ou None se o texto nao bate com esse
    padrao. gh so aponta um nome por chamada, o primeiro que nao bate."""
    match = PADRAO_LABEL_INEXISTENTE.search(stderr or "")
    return match.group(1) if match else None


def garantir_label_no_repo(label, repo):
    """Cria o label de taxonomia no repo quando gh issue create acusa que
    ele ainda nao existe. Nunca usa --force. Passo de recuperacao opcional,
    nunca aborta o fluxo principal se falhar, mesmo padrao de
    adicionar_ao_project."""
    cmd = ["gh", "label", "create", label, "-R", repo, "--color", COR_LABEL_TAXONOMIA]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        abortar_se_repo_inexistente(e.stderr, repo)
        if "already exists" in (e.stderr or ""):
            return True
        print(f"[AVISO] Nao foi possivel criar o label '{label}' em {repo}, a issue seguira sem ele. {e.stderr or e}", file=sys.stderr)
        return False


def create_github_issue(titulo, descricao, persona, repo, dry_run, numero_project=None, dono_project=None, servico=None, tipo=None, status=None):
    labels_taxonomia = [l for l in (servico, tipo, status) if l]

    if dry_run:
        label_txt = "".join(f' --label "{l}"' for l in labels_taxonomia)
        print(f"[DRY] gh issue create -R {repo} --title \"{titulo}\"{label_txt} (Persona: {persona})")
        if numero_project and dono_project:
            adicionar_ao_project("<url-da-issue-criada>", numero_project, dono_project, dry_run=True)
        return

    search_cmd = ["gh", "issue", "list", "-R", repo, "--search", f"in:title {titulo}", "--state", "all", "--json", "number"]
    try:
        res = subprocess.run(search_cmd, capture_output=True, text=True, check=True)
        issues = json.loads(res.stdout)
        if issues:
            print(f"[-] Ignorando: Issue '{titulo}' ja existe (ID: {issues[0].get('number')}) no repo {repo}")
            return
    except subprocess.CalledProcessError as e:
        abortar_se_repo_inexistente(e.stderr, repo)
        print(f"Aviso: Nao foi possivel buscar issues existentes. Erro: {e.stderr or e}")
    except Exception as e:
        print(f"Aviso: Nao foi possivel buscar issues existentes. Erro: {e}")

    body = f"{descricao}\n\n**Responsavel (Persona):** {persona}"

    # labels_pendentes vai pro --label de cada tentativa, encolhe quando um
    # label precisa ser descartado. labels_ja_tentados trava contra tentar
    # gh label create pro mesmo nome mais de uma vez nesta chamada.
    labels_pendentes = list(labels_taxonomia)
    labels_ja_tentados = set()
    labels_descartados = []

    while True:
        create_cmd = ["gh", "issue", "create", "-R", repo, "--title", titulo, "--body", body]
        for l in labels_pendentes:
            create_cmd += ["--label", l]
        try:
            res = subprocess.run(create_cmd, check=True, capture_output=True, text=True)
            print(f"[+] Issue criada: {titulo} em {repo}")
            if labels_descartados:
                print(f"[AVISO] Issue '{titulo}' criada sem os labels {labels_descartados}, nao existiam em {repo} e a criacao automatica falhou.", file=sys.stderr)
            break
        except subprocess.CalledProcessError as e:
            abortar_se_repo_inexistente(e.stderr, repo)
            label_faltante = extrair_label_inexistente(e.stderr)

            if label_faltante and label_faltante in labels_pendentes and label_faltante not in labels_ja_tentados:
                labels_ja_tentados.add(label_faltante)
                if garantir_label_no_repo(label_faltante, repo):
                    continue
                labels_pendentes.remove(label_faltante)
                labels_descartados.append(label_faltante)
                continue

            if label_faltante and label_faltante in labels_pendentes:
                labels_pendentes.remove(label_faltante)
                labels_descartados.append(label_faltante)
                print(f"[AVISO] Label '{label_faltante}' continua inexistente em {repo} apos tentativa de criacao, prosseguindo sem ele.", file=sys.stderr)
                continue

            print(f"Erro ao criar issue '{titulo}': {e.stderr or e}", file=sys.stderr)
            sys.exit(6)

    if numero_project and dono_project:
        url_issue = res.stdout.strip()
        if url_issue.startswith("http"):
            adicionar_ao_project(url_issue, numero_project, dono_project, dry_run=False)
        else:
            print("[AVISO] Nao foi possivel capturar a URL da issue criada, gh project item-add pulado", file=sys.stderr)
```

## Fallbacks garantidos

- Campo `type` ou `status` ausente ou vazio no card, resolvido em
  `process_cards`, mesmo idioma ja usado pra `servico`,
  `str(card.get(campo) or "").strip()`, nunca entra na lista de labels
  desejados, zero chamada nova ao `gh`, zero mudanca de comportamento pra card
  antigo.
- Label ainda inexistente no repositorio de destino, resolvido dentro de
  `create_github_issue` pelo laco descrito acima, nunca aborta a criacao da
  issue so por isso.
- Qualquer outro erro do `gh`, repositorio remoto inexistente incluido,
  continua caindo exatamente no tratamento que ja existe hoje,
  `abortar_se_repo_inexistente` e o `sys.exit(6)` generico, nada nesse
  caminho muda.

## Limites

- Esta spec autoriza edicao so em
  `template/.squad/management/tools/board_sync.py` e em
  `template/.squad/management/tools/tests/test_board_sync.py`. Nenhuma linha
  de codigo foi escrita nem autorizada ainda, este arquivo e so o fechamento
  do desenho.
- `scripts/squad_cards_generator.py` fica deliberadamente fora do escopo, o
  deck fundacional fixo continua sem os campos `type` e `status`, o fallback
  acima ja garante que isso nunca quebra. Fazer esse gerador emitir os campos
  novos e melhoria separada, nao correcao deste bug.
- `fixtures/hub-simulado`, `fixtures/unico-migrado` e `projects/loja-virtual`
  sao artefato gerado, nunca editado a mao, doutrina ja fechada em SPEC-041 e
  SPEC-045. A correcao chega nessas copias so quando o gerador correspondente
  rodar de novo depois do fix em `template/`, `gerar_fixture_hub_simulado.py`
  e o fluxo equivalente pros outros dois, nunca por edicao direta das copias.
  Conferir `git status` antes e depois de rodar qualquer gerador, eles
  sobrescrevem checkout existente sem merge.
- Existe uma copia solta e nao versionada em
  `.squad-consultor/template/.squad/management/tools/board_sync.py`, hoje
  identica a `template/` a nao ser pelo terminador de linha. Fora do escopo
  desta spec, arquivo nao versionado pode ser descartado a qualquer momento
  sem aviso.
- Nenhuma validacao de vocabulario controlado pro valor de `type` e `status`.
  Se um card futuro emitir grafia inconsistente, espaco a mais ou caixa
  diferente, o script cria um label novo sem avisar sobre quase duplicata de
  taxonomia. Registrado aqui como debito separado, fora do escopo deste bug.
- `docs/BUG_TRACKER.md` ganha a entrada `BUG-022` so quando a implementacao
  fechar de verdade, convencao do proprio arquivo, toda entrada existente ja
  nasce com Status Resolvido, nenhuma fica aberta la.

## Plano de testes

Cobertura nova em
`template/.squad/management/tools/tests/test_board_sync.py`, mesmo estilo ja
usado no arquivo hoje, `import board_sync` direto,
`monkeypatch.setattr(board_sync.subprocess, "run", fake_run)` pra simular a
CLI sem chamar o `gh` de verdade, `capsys` pra conferir stderr,
`pytest.raises(SystemExit)` nos caminhos fatais.

Testes propostos.

- `test_create_github_issue_aplica_labels_de_tipo_e_status`, card com
  `servico`, `type` e `status` preenchidos, confirma que o `create_cmd`
  final carrega os tres `--label`.
- `test_create_github_issue_sem_type_nem_status_nao_quebra`, card so com os
  campos de hoje, confirma que nenhum `--label` novo aparece e o
  comportamento bate exatamente com o que a suite ja cobria antes deste fix.
- `test_create_github_issue_cria_label_ausente_e_tenta_de_novo`, `fake_run`
  simula a primeira chamada falhando com `could not add label`, confirma que
  `gh label create` e chamado sem `--force` e com a cor fixa, e que a segunda
  tentativa de `gh issue create` carrega a lista original intacta.
- `test_create_github_issue_descarta_label_se_criacao_falhar`, `fake_run`
  simula `gh label create` falhando por outro motivo, permissao por exemplo,
  confirma que a issue e criada sem aquele label especifico e que o aviso
  correspondente sai em stderr, nunca `sys.exit`.
- `test_create_github_issue_nao_repete_pra_sempre_o_mesmo_label`, `fake_run`
  simula o mesmo nome sendo recusado de novo depois de uma criacao bem
  sucedida do label, confirma que o laco descarta o nome em vez de tentar
  pra sempre.

Suite completa, `pytest tests/ -q`, precisa continuar verde antes do
fechamento desta spec, mesma barra que toda spec anterior desta fase ja
exigiu.

## Perguntas fechadas

- Valor de `type` e `status` chega pronto como texto de label, sem formula de
  concatenacao, mesmo espirito do contrato de `servico`. Fechado.
- Nunca usar `--force` em `gh label create`, defeito de cor confirmado contra
  o codigo fonte real do GitHub CLI durante o julgamento desta spec. Fechado.
- `scripts/squad_cards_generator.py` fica fora do escopo, o fallback garante
  compatibilidade sem exigir o campo novo la. Fechado.

## Criterio de Saida

- Contrato de `type` e `status` fechado acima, com o mesmo padrao literal ja
  usado por `servico`.
- Desenho de `create_github_issue` fechado, julgado por tres propostas
  independentes mais sintese cetica, pseudocodigo pronto pra virar diff real.
- Os dois fallbacks pedidos, campo ausente no card e label inexistente no
  repositorio, cobertos e testaveis pelo plano de testes acima.
- Nenhuma linha de codigo foi escrita ainda, essa parte comeca so quando a
  implementacao for autorizada numa sessao seguinte, mesmo padrao que
  SPEC-039 usou entre o fechamento do desenho e a construcao real.
