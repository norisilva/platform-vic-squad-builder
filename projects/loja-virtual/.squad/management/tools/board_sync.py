import argparse
import base64
import sys
import json
import subprocess
import os
from pathlib import Path

def check_gh_auth():
    try:
        subprocess.run(["gh", "auth", "status"], capture_output=True, check=True)
    except subprocess.CalledProcessError:
        print("[ERRO] GitHub CLI (gh) nao autenticado. Rode 'gh auth login' e tente novamente.", file=sys.stderr)
        sys.exit(6)
    except FileNotFoundError:
        print("[ERRO] Comando 'gh' nao encontrado. Instale o GitHub CLI.", file=sys.stderr)
        sys.exit(6)

def create_github_issue(titulo: str, descricao: str, persona: str, repo: str, dry_run: bool):
    if dry_run:
        print(f"[DRY] gh issue create -R {repo} --title \"{titulo}\" (Persona: {persona})")
        return

    # Idempotencia: checa se a issue ja existe
    search_cmd = ["gh", "issue", "list", "-R", repo, "--search", f"in:title {titulo}", "--state", "all", "--json", "number"]
    try:
        res = subprocess.run(search_cmd, capture_output=True, text=True, check=True)
        issues = json.loads(res.stdout)
        if issues:
            print(f"[-] Ignorando: Issue '{titulo}' ja existe (ID: {issues[0].get('number')}) no repo {repo}")
            return
    except Exception as e:
        print(f"Aviso: Nao foi possivel buscar issues existentes. Erro: {e}")
        
    body = f"{descricao}\n\n**Responsavel (Persona):** {persona}"
    create_cmd = ["gh", "issue", "create", "-R", repo, "--title", titulo, "--body", body]
    
    try:
        subprocess.run(create_cmd, check=True)
        print(f"[+] Issue criada: {titulo} em {repo}")
    except subprocess.CalledProcessError as e:
        print(f"Erro ao criar issue '{titulo}': {e}", file=sys.stderr)
        sys.exit(6)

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
        linhas.append(f'echo "Criando issue: $TITULO_{i}"')
        linhas.append(f'jira issue create -tTask -s"$TITULO_{i}" -b"$BODY_{i}" --no-input')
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
        
    for card in cards:
        titulo = card.get("titulo", "Card sem titulo")
        descricao = card.get("descricao", "")
        persona = card.get("persona", "Unassigned")
        prioridade = card.get("prioridade", "P1")
        
        titulo_formatado = f"[{prioridade}] {titulo}"
        
        if provider == "github":
            create_github_issue(titulo_formatado, descricao, persona, repo, dry_run)
            
    if provider == "jira":
        if dry_run:
            print(f"[DRY] Script jira_sync.sh seria gerado com {len(cards)} cards.")
        else:
            generate_jira_script(cards, input_file.parent)

def main():
    parser = argparse.ArgumentParser(description="Submete cards (JSON) para o board correspondente, de forma idempotente e segura.")
    parser.add_argument("--provider", choices=["github", "jira"], required=True, help="Gerenciador de tarefas (github ou jira)")
    parser.add_argument("--input", required=True, help="Caminho do JSON com os cards extraidos")
    parser.add_argument("--repo", help="Slug do repositorio GitHub alvo (Obrigatorio se provider=github)")
    parser.add_argument("--dry-run", action="store_true", help="Apenas imprime o que faria")
    
    args = parser.parse_args()
    
    if args.provider == "github" and not args.repo:
        parser.error("--repo e obrigatorio quando --provider e github")
        
    process_cards(Path(args.input), args.provider, args.repo, args.dry_run)

if __name__ == "__main__":
    main()
