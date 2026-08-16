import os
import shutil
import pathlib

def instalar():
    base_dir = pathlib.Path(__file__).parent.resolve()
    target_base = pathlib.Path.home() / ".claude"

    print("Instalando squad-consultor na camada pessoal...")

    # Copiar agente
    agent_src = base_dir / "agent" / "squad-consultor.agent.md"
    agent_dest_dir = target_base / "agents"
    agent_dest_dir.mkdir(parents=True, exist_ok=True)
    
    if agent_src.exists():
        shutil.copy2(agent_src, agent_dest_dir / agent_src.name)
        print(f"Agente copiado para {agent_dest_dir}")

    # Copiar skills
    skills_src_dir = base_dir / "skills"
    skills_dest_dir = target_base / "skills"
    
    if skills_src_dir.exists():
        for skill_dir in skills_src_dir.iterdir():
            if skill_dir.is_dir():
                dest = skills_dest_dir / skill_dir.name
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(skill_dir, dest)
                print(f"Skill {skill_dir.name} copiada para {skills_dest_dir}")

    print("Instalacao concluida com sucesso!")

if __name__ == "__main__":
    instalar()
