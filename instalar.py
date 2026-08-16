import os
import shutil
import pathlib
import argparse
import re

def instalar(clientes, is_global=False):
    base_dir = pathlib.Path(__file__).parent.resolve()
    
    print("Instalando squad-consultor...")
    
    agent_src = base_dir / "agent" / "squad-consultor.agent.md"
    skills_src_dir = base_dir / "skills"
    
    if not agent_src.exists():
        print(f"Erro: Agente base nao encontrado em {agent_src}")
        return
        
    with open(agent_src, 'r', encoding='utf-8') as f:
        agent_content = f.read()
    
    for cliente, target_base in clientes:
        print(f"\n--- Configurando para {cliente} em {target_base} ---")
        
        # Preparar conteudo do agente
        content = agent_content
        
        if cliente == 'claude':
            # Claude: ferramentas padrao e remover infer
            content = re.sub(r"tools:\s*\[.*\]", "tools: ['Read', 'Grep', 'Glob', 'Bash', 'Write']", content)
            content = re.sub(r"infer:\s*(true|false)\n?", "", content)
        elif cliente == 'copilot':
            # Copilot: ferramentas do vscode e manter infer
            content = re.sub(r"tools:\s*\[.*\]", "tools: ['vscode', 'execute', 'read']", content)
            if 'infer:' not in content:
                # Caso o original nao tenha infer, adiciona antes do final do frontmatter
                content = re.sub(r"\n---\n", "\ninfer: false\n---\n", content, count=1)
        
        agent_dest_dir = target_base / "agents"
        agent_dest_dir.mkdir(parents=True, exist_ok=True)
        
        dest_file = agent_dest_dir / agent_src.name
        with open(dest_file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Agente gerado e salvo em {dest_file}")

        # Copiar skills
        skills_dest_dir = target_base / "skills"
        
        if skills_src_dir.exists():
            for skill_dir in skills_src_dir.iterdir():
                if skill_dir.is_dir():
                    dest = skills_dest_dir / skill_dir.name
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(skill_dir, dest)
                    print(f"Skill {skill_dir.name} copiada para {skills_dest_dir}")

        # Copilot instructions (Ignorado na instalacao global)
        if cliente == 'copilot' and not is_global:
            copilot_instructions_src = base_dir / "copilot-instructions.md"
            if copilot_instructions_src.exists():
                target_base.mkdir(parents=True, exist_ok=True)
                shutil.copy2(copilot_instructions_src, target_base / "copilot-instructions.md")
                print(f"copilot-instructions.md copiado para {target_base}")

    print("\nInstalacao concluida com sucesso!")

def desinstalar(clientes, is_global=False):
    base_dir = pathlib.Path(__file__).parent.resolve()
    print("Desinstalando squad-consultor...")
    agent_name = "squad-consultor.agent.md"
    
    for cliente, target_base in clientes:
        print(f"\n--- Removendo de {cliente} em {target_base} ---")
        
        agent_dest_dir = target_base / "agents"
        dest_file = agent_dest_dir / agent_name
        if dest_file.exists():
            dest_file.unlink()
            print(f"Agente removido: {dest_file}")
            
        skills_dest_dir = target_base / "skills"
        if skills_dest_dir.exists():
            for skill_dir in skills_dest_dir.iterdir():
                if skill_dir.is_dir() and skill_dir.name.startswith("squad-"):
                    shutil.rmtree(skill_dir)
                    print(f"Skill {skill_dir.name} removida de {skills_dest_dir}")
                    
        if cliente == 'copilot' and not is_global:
            copilot_instructions_dest = target_base / "copilot-instructions.md"
            if copilot_instructions_dest.exists():
                copilot_instructions_dest.unlink()
                print(f"copilot-instructions.md removido de {target_base}")

    print("\nDesinstalacao concluida com sucesso!")

import urllib.request
import zipfile
import io

def atualizar(repo_url):
    print("Buscando atualizacoes...")
    version_url = f"{repo_url.rstrip('/')}/raw/main/.version"
    try:
        req = urllib.request.Request(version_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            remote_version = response.read().decode('utf-8').strip()
    except Exception as e:
        print(f"Erro ao checar versao remota: {e}")
        return
        
    local_version = "0.0.0"
    version_file = pathlib.Path(__file__).parent / ".version"
    if version_file.exists():
        with open(version_file, "r") as f:
            local_version = f.read().strip()
            
    print(f"Versao local: {local_version} | Versao remota: {remote_version}")
    
    if remote_version != local_version:
        print("Baixando e instalando nova versao...")
        zip_url = f"{repo_url.rstrip('/')}/archive/refs/heads/main.zip"
        try:
            req = urllib.request.Request(zip_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                with zipfile.ZipFile(io.BytesIO(response.read())) as zip_ref:
                    for zip_info in zip_ref.infolist():
                        if zip_info.is_dir():
                            continue
                        parts = zip_info.filename.split('/', 1)
                        if len(parts) > 1:
                            target_path = pathlib.Path(__file__).parent / parts[1]
                            target_path.parent.mkdir(parents=True, exist_ok=True)
                            with zip_ref.open(zip_info) as source, open(target_path, "wb") as target:
                                shutil.copyfileobj(source, target)
            print("Atualizacao concluida com sucesso!")
        except Exception as e:
            print(f"Erro ao atualizar: {e}")
    else:
        print("O consultor ja esta na versao mais recente.")

class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

# Habilita cores no terminal do Windows
if os.name == 'nt':
    os.system("")

def obter_clientes(base_dir, is_global, escolha=None):
    if escolha is None:
        print(f"\n{Colors.RED}{Colors.BOLD}ATENCAO:{Colors.RESET} As IDEs (como o VS Code) estao avancadas e podem ler configuracoes tanto do Claude quanto do Copilot.")
        print(f"Se voce instalar nos dois formatos, o chat do VS Code pode ler ambos simultaneamente e gerar conflitos.")
        print(f"\n{Colors.YELLOW}{Colors.BOLD}Recomendacoes:{Colors.RESET}")
        print(f"- {Colors.CYAN}Se voce usa Claude E Copilot no VS Code, a opcao 1 (Formato Claude) funcionara para ambos.{Colors.RESET}")
        print(f"- {Colors.CYAN}Se voce usa apenas o Claude no VS Code, instale SOMENTE no Formato Claude (Opcao 1).{Colors.RESET}")
        print(f"- {Colors.CYAN}Se voce usa apenas o Copilot, instale SOMENTE no Formato Copilot (Opcao 2).{Colors.RESET}")
        print(f"- {Colors.RED}Instale ambos apenas se tiver certeza do que esta fazendo (Opcao 3).{Colors.RESET}\n")
        
        print(f"{Colors.BOLD}Para qual formato (IDE) voce deseja instalar o Agente Consultor e suas skills?{Colors.RESET}")
        print(f"{Colors.GREEN}1 - Formato Claude (Recomendado para quem usa Claude ou ambos){Colors.RESET}")
        print(f"{Colors.GREEN}2 - Formato Copilot{Colors.RESET}")
        print(f"{Colors.YELLOW}3 - Ambos{Colors.RESET}")
        
        try:
            while True:
                escolha = input("Escolha uma opcao [1/2/3] (padrao: 1): ").strip()
                if not escolha:
                    escolha = '1'
                if escolha in ['1', '2', '3']:
                    break
                print("Opcao invalida. Tente novamente.")
        except (KeyboardInterrupt, EOFError):
            print("\nInstalacao cancelada.")
            exit(1)
            
    clientes = []
    if is_global:
        if escolha in ['1', '3']:
            clientes.append(('claude', base_dir / ".claude"))
        if escolha in ['2', '3']:
            clientes.append(('copilot', base_dir / ".copilot"))
    else:
        if escolha in ['1', '3']:
            clientes.append(('claude', base_dir / ".claude"))
        if escolha in ['2', '3']:
            clientes.append(('copilot', base_dir / ".github"))
            
    return clientes

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Instala, desinstala ou atualiza o squad-consultor.")
    parser.add_argument("--destino", default=None, help="Caminho do repositorio alvo (se nao preenchido, pergunta interativamente).")
    parser.add_argument("--global-install", action="store_true", help="Instala no perfil global em vez de um projeto especifico.")
    parser.add_argument("--uninstall", action="store_true", help="Desinstala o consultor dos clientes.")
    parser.add_argument("--update", action="store_true", help="Atualiza o consultor a partir do repositorio remoto.")
    parser.add_argument("--repo-url", default="https://github.com/norisilva/squad-consultor", help="URL base do repositorio GitHub para update.")
    
    args = parser.parse_args()
    
    if args.update:
        atualizar(args.repo_url)
        exit(0)
        
    if args.global_install:
        home = pathlib.Path.home()
        if args.uninstall:
            clientes = [('claude', home / ".claude"), ('copilot', home / ".copilot")]
            desinstalar(clientes, is_global=True)
        else:
            clientes = obter_clientes(home, is_global=True)
            instalar(clientes, is_global=True)
    else:
        destino = args.destino
        if destino is None:
            try:
                print("Operacao no perfil Global (recomendado) ou em um Projeto especifico?")
                escolha_tipo = input("Digite G para Global ou P para Projeto [G/p]: ").strip().lower()
                
                if escolha_tipo == 'p':
                    entrada = input("Digite o caminho do repositorio alvo (ou aperte Enter para usar 'projects/your-project'): ").strip()
                    destino = entrada if entrada else "projects/your-project"
                else:
                    home = pathlib.Path.home()
                    if args.uninstall:
                        clientes = [('claude', home / ".claude"), ('copilot', home / ".copilot")]
                        desinstalar(clientes, is_global=True)
                    else:
                        clientes = obter_clientes(home, is_global=True)
                        instalar(clientes, is_global=True)
                    exit(0)
            except (KeyboardInterrupt, EOFError):
                print("\nOperacao cancelada.")
                exit(1)
                
        target_repo = pathlib.Path(destino).resolve()
        if args.uninstall:
            clientes = [('claude', target_repo / ".claude"), ('copilot', target_repo / ".github")]
            desinstalar(clientes, is_global=False)
        else:
            clientes = obter_clientes(target_repo, is_global=False)
            instalar(clientes, is_global=False)

