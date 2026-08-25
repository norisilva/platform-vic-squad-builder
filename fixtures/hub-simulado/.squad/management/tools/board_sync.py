import argparse
import base64
import sys
import json
import subprocess
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dominios_loader import carregar_dominios_yaml  # noqa: E402

# board_sync.py vive sempre em .squad/management/tools/ dentro de uma
# squad ja instanciada, tools -> management -> .squad -> raiz da squad,
# mesmo calculo que spoke_registrador.py ja usa pra RAIZ, nunca depende
# do cwd de quem chama.
RAIZ = Path(__file__).resolve().parents[3]


class ErroRoteamento(Exception):
    """Falha ao resolver o repo de um card pelo campo servico, SPEC-039."""


def check_gh_auth():
    try:
        subprocess.run(["gh", "auth", "status"], capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("[ERRO] GitHub CLI (gh) nao autenticado. Rode 'gh auth login' e tente novamente.", file=sys.stderr)
        sys.exit(6)
    except FileNotFoundError:
        print("[ERRO] Comando 'gh' nao encontrado. Instale o GitHub CLI.", file=sys.stderr)
        sys.exit(6)

def carregar_dados_dominios():
    """Le DOMINIOS.yaml da raiz da squad, nunca lanca excecao. Devolve
    (dados, erro), dados None se o arquivo nao existir ou nao puder ser
    lido, roteamento por servico e o item-add de Project ficam desligados
    nesse caso, comportamento padrao via --repo continua identico ao de
    sempre. erro guarda o motivo especifico quando dados vem None, pra
    resolver_repo_card propagar diagnostico preciso em vez de mensagem
    generica."""
    return carregar_dominios_yaml(RAIZ)


def resolver_repo_card(card: dict, repo_hub: str, dados_dominios: dict | None, erro_dominios: str | None = None) -> str:
    """Devolve o repo GitHub de um card. Campo servico ausente ou vazio
    devolve repo_hub sem tocar em DOMINIOS.yaml, comportamento identico
    ao de sempre. Servico presente exige spoke correspondente registrado
    em metadata.spokes com github_repo_slug preenchido, falha explicita
    caso contrario, nunca silencioso, contrato fechado em SPEC-039.
    erro_dominios, quando presente, e o motivo especifico que
    carregar_dominios_yaml devolveu pra dados_dominios vir None, YAML
    corrompido ou arquivo ausente por exemplo, propagado na mensagem de
    erro pra diagnostico preciso em vez de mensagem generica."""
    servico = str(card.get("servico") or "").strip()
    if not servico:
        return repo_hub
    if not isinstance(dados_dominios, dict):
        motivo = erro_dominios or "arquivo ausente ou nao pode ser lido"
        raise ErroRoteamento(
            f"card com servico '{servico}' mas DOMINIOS.yaml nao pode ser "
            f"usado, motivo {motivo}, impossivel resolver o repo do spoke"
        )
    metadata = dados_dominios.get("metadata")
    spokes = metadata.get("spokes") if isinstance(metadata, dict) else None
    spoke = spokes.get(servico) if isinstance(spokes, dict) else None
    if spoke is None:
        raise ErroRoteamento(
            f"card com servico '{servico}' nao tem spoke registrado "
            "correspondente em metadata.spokes de DOMINIOS.yaml, registre o "
            "spoke ou corrija o campo servico do card antes de sincronizar o board"
        )
    slug = spoke.get("github_repo_slug") if isinstance(spoke, dict) else None
    if not slug:
        raise ErroRoteamento(
            f"spoke '{servico}' esta registrado em metadata.spokes mas sem "
            "github_repo_slug preenchido em DOMINIOS.yaml, preencha o slug "
            "antes de sincronizar o board pra esse spoke"
        )
    return slug


def resolver_project_info(dados_dominios):
    """Devolve (numero, dono) do GitHub Project configurado em
    metadata.github_project_number, dono inferido do github_repo_slug do
    hub. Devolve (None, None) se qualquer peca estiver ausente, modo
    degradado, gh project item-add e pulado sem erro nesse caso."""
    if not isinstance(dados_dominios, dict):
        return None, None
    metadata = dados_dominios.get("metadata")
    if not isinstance(metadata, dict):
        return None, None
    numero = metadata.get("github_project_number")
    slug_hub = metadata.get("github_repo_slug")
    if not numero or not slug_hub or "/" not in str(slug_hub):
        return None, None
    dono = str(slug_hub).split("/", 1)[0]
    return numero, dono


def adicionar_ao_project(url_issue: str, numero, dono: str, dry_run: bool):
    if dry_run:
        print(f'[DRY] gh project item-add {numero} --owner {dono} --url {url_issue}')
        return
    cmd = ["gh", "project", "item-add", str(numero), "--owner", dono, "--url", url_issue]
    try:
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"[+] Issue associada ao Project {numero} de {dono}")
    except subprocess.CalledProcessError as e:
        # Passo opcional, nunca desfaz a issue ja criada por causa de uma
        # falha aqui. Causa comum, escopo project ausente no token, `gh
        # auth refresh -s project` resolve, confirmado no --help real do
        # comando.
        print(f"[AVISO] Nao foi possivel associar a issue ao Project. {e.stderr}", file=sys.stderr)


def abortar_se_repo_inexistente(stderr: str | None, repo: str):
    """BUG-002. gh devolve erro cru de GraphQL, 'Could not resolve to a
    Repository', quando o repo remoto informado em --repo (ou resolvido
    via servico/DOMINIOS.yaml) ainda nao foi criado no GitHub. Intercepta
    esse caso especifico e sai com mensagem amigavel em vez de deixar o
    stack trace do GraphQL vazar pro usuario final."""
    if stderr and "Could not resolve to a Repository" in stderr:
        print(
            f"Erro: O repositorio remoto '{repo}' nao foi encontrado no "
            "GitHub. Verifique se ele ja foi criado e se voce esta "
            "autenticado corretamente.",
            file=sys.stderr,
        )
        sys.exit(6)


def create_github_issue(titulo: str, descricao: str, persona: str, repo: str, dry_run: bool, numero_project=None, dono_project=None, servico: str | None = None):
    # servico vira --label na issue, paridade com o gerador Jira, SPEC-039.
    # subprocess.run recebe lista de argv, nunca shell=True, o valor chega
    # intacto como um unico argumento pro gh sem passar por interpretador
    # de shell nenhum, base64 e desnecessario aqui por construcao, o risco
    # de injecao que existe no script .sh gerado pro Jira nao existe neste
    # caminho.
    label_args = ["--label", servico] if servico else []

    if dry_run:
        label_txt = f' --label "{servico}"' if servico else ""
        print(f"[DRY] gh issue create -R {repo} --title \"{titulo}\"{label_txt} (Persona: {persona})")
        if numero_project and dono_project:
            adicionar_ao_project("<url-da-issue-criada>", numero_project, dono_project, dry_run=True)
        return

    # Idempotencia: checa se a issue ja existe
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
    create_cmd = ["gh", "issue", "create", "-R", repo, "--title", titulo, "--body", body] + label_args

    try:
        res = subprocess.run(create_cmd, check=True, capture_output=True, text=True)
        print(f"[+] Issue criada: {titulo} em {repo}")
    except subprocess.CalledProcessError as e:
        # capture_output=True e novo aqui, precisa pra capturar a URL da
        # issue abaixo. Sem citar e.stderr explicitamente a mensagem real
        # do gh, motivo de fato da falha, ficava presa no processo e nunca
        # chegava ao terminal, regressao que a versao anterior nao tinha
        # porque rodava sem capturar stdout/stderr.
        # BUG-002, repo remoto inexistente e um erro comum e recuperavel,
        # merece mensagem amigavel em vez do GraphQL cru abaixo.
        abortar_se_repo_inexistente(e.stderr, repo)
        print(f"Erro ao criar issue '{titulo}': {e.stderr or e}", file=sys.stderr)
        sys.exit(6)

    if numero_project and dono_project:
        # `gh issue create` nao aceita --json, diferente do resto da
        # familia `gh issue`, confirmado contra o --help real da versao
        # instalada. Em execucao nao interativa com todos os campos
        # obrigatorios informados, a unica linha que sai no stdout e a
        # URL da issue criada.
        url_issue = res.stdout.strip()
        if url_issue.startswith("http"):
            adicionar_ao_project(url_issue, numero_project, dono_project, dry_run=False)
        else:
            print("[AVISO] Nao foi possivel capturar a URL da issue criada, gh project item-add pulado", file=sys.stderr)

def generate_jira_script(cards: list, output_dir: Path):
    script_path = output_dir / "jira_sync.sh"
    linhas = [
        "#!/bin/bash",
        "set -e",
        "# Script gerado para submeter issues ao Jira.",
        "# Requer JIRA_API_TOKEN, JIRA_URL e JIRA_USER exportados.",
        ""
    ]
    for i, card in enumerate(cards, start=1):
        titulo = card.get("titulo", "Card sem titulo")
        descricao = card.get("descricao", "")
        persona = card.get("persona", "Unassigned")
        prioridade = card.get("prioridade", "P1")
        servico = str(card.get("servico") or "").strip()
        titulo_formatado = f"[{prioridade}] {titulo}"
        corpo_formatado = f"{descricao}\n\n(Persona: {persona})"

        # Conteudo vai codificado em base64 no script gerado, nunca como
        # texto cru dentro de heredoc. O heredoc anterior fechava cedo se
        # titulo ou descricao tivessem uma linha igual ao delimitador,
        # `EOF_T{i}` ou `EOF_B{i}`, e o resto do card virava comando de
        # shell executavel de verdade. Base64 elimina o risco por
        # construcao, o alfabeto de saida nunca contem quebra de linha
        # nem caractere que o shell interpreta.
        titulo_b64 = base64.b64encode(titulo_formatado.encode("utf-8")).decode("ascii")
        corpo_b64 = base64.b64encode(corpo_formatado.encode("utf-8")).decode("ascii")

        linhas.append(f'TITULO_{i}=$(echo "{titulo_b64}" | base64 --decode)')
        linhas.append(f'BODY_{i}=$(echo "{corpo_b64}" | base64 --decode)')
        comando = f'jira issue create -tTask -s"$TITULO_{i}" -b"$BODY_{i}"'
        if servico:
            # Campo servico, SPEC-039, valor literal sem concatenar
            # prefixo. Mesmo tratamento base64 do titulo e do corpo acima,
            # nunca interpolado cru no script gerado, elimina risco de
            # injecao por construcao mesmo se cards_manifest.json vier
            # editado a mao fora do fluxo normal.
            servico_b64 = base64.b64encode(servico.encode("utf-8")).decode("ascii")
            linhas.append(f'LABEL_{i}=$(echo "{servico_b64}" | base64 --decode)')
            comando += f' --label "$LABEL_{i}"'
        comando += ' --no-input'
        linhas.append(f'echo "Criando issue: $TITULO_{i}"')
        linhas.append(comando)
        linhas.append("")

    script_path.write_text("\n".join(linhas), encoding="utf-8")
    # Tenta dar permissao de execucao no Unix/WSL
    try:
        os.chmod(script_path, 0o755)
    except Exception:
        pass
    print(f"[+] Script Jira gerado em: {script_path}")

def process_cards(input_file: Path, provider: str, repo: str, dry_run: bool):
    if not input_file.exists():
        print(f"Erro: Arquivo {input_file} nao existe. Extrator rodou?", file=sys.stderr)
        sys.exit(5)

    try:
        cards = json.loads(input_file.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Erro ao ler JSON: {e}", file=sys.stderr)
        sys.exit(5)

    if not cards:
        print("Nenhum card encontrado no JSON. Encerrando.")
        return

    if provider == "github" and not dry_run:
        check_gh_auth()

    if provider == "github":
        dados_dominios, erro_dominios = carregar_dados_dominios()
        # Resolve o repo de todos os cards antes de criar qualquer issue,
        # nunca cria parte das issues e aborta no meio por um servico sem
        # spoke correspondente mais adiante na lista.
        try:
            repos_por_card = [resolver_repo_card(card, repo, dados_dominios, erro_dominios) for card in cards]
        except ErroRoteamento as e:
            print(f"Erro: {e}", file=sys.stderr)
            sys.exit(7)
        numero_project, dono_project = resolver_project_info(dados_dominios)
        for card, repo_resolvido in zip(cards, repos_por_card):
            titulo = card.get("titulo", "Card sem titulo")
            descricao = card.get("descricao", "")
            persona = card.get("persona", "Unassigned")
            prioridade = card.get("prioridade", "P1")
            servico = str(card.get("servico") or "").strip()
            titulo_formatado = f"[{prioridade}] {titulo}"
            create_github_issue(titulo_formatado, descricao, persona, repo_resolvido, dry_run, numero_project, dono_project, servico or None)

    if provider == "jira":
        if dry_run:
            print(f"[DRY] Script jira_sync.sh seria gerado com {len(cards)} cards.")
        else:
            generate_jira_script(cards, input_file.parent)

def main():
    parser = argparse.ArgumentParser(description="Submete cards (JSON) para o board correspondente, de forma idempotente e segura.")
    parser.add_argument("--provider", choices=["github", "jira"], required=True, help="Gerenciador de tarefas (github ou jira)")
    parser.add_argument("--input", required=True, help="Caminho do JSON com os cards extraidos")
    parser.add_argument("--repo", help="Slug do repositorio GitHub alvo, usado como default do hub quando o card nao tem campo servico. Obrigatorio se provider=github")
    parser.add_argument("--dry-run", action="store_true", help="Apenas imprime o que faria")

    args = parser.parse_args()

    if args.provider == "github" and not args.repo:
        parser.error("--repo e obrigatorio quando --provider e github")

    process_cards(Path(args.input), args.provider, args.repo, args.dry_run)

if __name__ == "__main__":
    main()
