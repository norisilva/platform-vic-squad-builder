import os
import shutil
import pathlib
import argparse

def instalar(cliente, repo_destino=None):
    base_dir = pathlib.Path(__file__).parent.resolve()
    
    if cliente == 'claude':
        target_base = pathlib.Path.home() / ".claude"
        src_dir = base_dir / "targets" / "claude"
    elif cliente == 'copilot':
        if not repo_destino:
            print("Erro: --repo-destino e obrigatorio ao instalar para o copilot.")
            return
        target_base = pathlib.Path(repo_destino).resolve() / ".github"
        src_dir = base_dir / "targets" / "copilot"
    else:
        print(f"Cliente desconhecido: {cliente}")
        return

    print(f"Instalando squad-consultor para o cliente '{cliente}'...")
    print(f"Destino: {target_base}")

    # Copiar agente
    agent_src = src_dir / "agents" / "squad-consultor.agent.md"
    agent_dest_dir = target_base / "agents"
    agent_dest_dir.mkdir(parents=True, exist_ok=True)
    
    if agent_src.exists():
        shutil.copy2(agent_src, agent_dest_dir / agent_src.name)
        print(f"Agente copiado para {agent_dest_dir}")

    # Copiar skills
    skills_src_dir = src_dir / "skills"
    skills_dest_dir = target_base / "skills"
    
    if skills_src_dir.exists():
        for skill_dir in skills_src_dir.iterdir():
            if skill_dir.is_dir():
                dest = skills_dest_dir / skill_dir.name
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(skill_dir, dest)
                print(f"Skill {skill_dir.name} copiada para {skills_dest_dir}")

    # Copilot instructions (se existir)
    copilot_instructions_src = src_dir / "copilot-instructions.md"
    if copilot_instructions_src.exists():
        target_base.mkdir(parents=True, exist_ok=True)
        shutil.copy2(copilot_instructions_src, target_base / "copilot-instructions.md")
        print(f"copilot-instructions.md copiado para {target_base}")

    print("Instalacao concluida com sucesso!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Instalador do squad-consultor para diferentes clientes de IA.")
    parser.add_argument("--cliente", choices=['claude', 'copilot'], help="Cliente de IA alvo da instalacao.", required=False)
    parser.add_argument("--repo-destino", help="Caminho do repositorio de destino (obrigatorio para copilot).", required=False)
    
    args = parser.parse_args()
    
    if args.cliente:
        instalar(args.cliente, args.repo_destino)
    else:
        # Padrao: instala ambos (se repo_destino for fornecido, instala copilot la, senao da erro para copilot)
        instalar('claude')
        if args.repo_destino:
            instalar('copilot', args.repo_destino)
        else:
            print("Pulo: instalacao copilot ignorada pois --repo-destino nao foi fornecido.")
