import os
import pathlib
import json
import argparse

def extract_agent_info(file_path):
    """
    Le arquivo markdown e extrai os campos name e description do frontmatter YAML.
    Evita carregar o corpo inteiro do arquivo, respeitando o invariante de seguranca.
    """
    info = {"file": str(file_path), "name": None, "description": None}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        in_frontmatter = False
        frontmatter_lines = []
        
        for line in lines:
            if line.strip() == '---':
                if not in_frontmatter:
                    in_frontmatter = True
                    continue
                else:
                    break
            
            if in_frontmatter:
                frontmatter_lines.append(line)
                
        # Parse rudimentar do yaml frontmatter para name e description
        # sem depender de bibliotecas externas complexas como pyyaml
        desc_lines = []
        in_desc = False
        
        for line in frontmatter_lines:
            if line.startswith('name:'):
                info['name'] = line.split('name:', 1)[1].strip().strip('"\'')
                in_desc = False
            elif line.startswith('description:'):
                in_desc = True
                val = line.split('description:', 1)[1].strip()
                if val:
                    desc_lines.append(val.strip('"\''))
            elif in_desc:
                # Trata descriptions multilinha
                if line.startswith(' ') or line.startswith('\t'):
                    desc_lines.append(line.strip().strip('"\''))
                else:
                    in_desc = False
                    
        if desc_lines:
            info['description'] = ' '.join(desc_lines)
            
    except Exception as e:
        info['error'] = str(e)
        
    return info

def scan_directories(directories):
    agents = []
    for dir_path in directories:
        path = pathlib.Path(dir_path).expanduser()
        if not path.exists() or not path.is_dir():
            continue
            
        for file_path in path.glob('**/*.md'):
            # Arquivos de agente normalmente terminam em .agent.md ou ficam em pastas de agents/copilot
            if '.agent' in file_path.name or 'agents' in str(file_path.parent).lower() or 'copilot' in str(file_path.parent).lower():
                info = extract_agent_info(file_path)
                if info.get('name'):
                    agents.append(info)
                    
    return agents

def main():
    parser = argparse.ArgumentParser(description="Escaneia diretorios em busca de agentes e extrai nome e descricao.")
    parser.add_argument('--dirs', nargs='+', default=['~/.claude/agents', '~/.copilot/agents', './.agents', './agent', './.github/copilot'], help="Diretorios para escanear.")
    args = parser.parse_args()
    
    agents = scan_directories(args.dirs)
    
    print(json.dumps(agents, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
