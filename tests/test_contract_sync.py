import json
import re
import sys
from pathlib import Path

def test_contract_sync():
    repo_root = Path(__file__).resolve().parent.parent
    
    # 1. Lê o contract.json
    contract_path = repo_root / "scripts" / "contract.json"
    if not contract_path.exists():
        print(f"Erro: {contract_path} nao existe.")
        sys.exit(1)
        
    contract_data = json.loads(contract_path.read_text(encoding="utf-8"))
    contract_keys = set(contract_data.get("required_vars", []))
    
    # 2. Lê a skill squad-setup/SKILL.md
    skill_path = repo_root / "skills" / "squad-setup" / "SKILL.md"
    if not skill_path.exists():
        print(f"Erro: {skill_path} nao existe.")
        sys.exit(1)
        
    texto = skill_path.read_text(encoding="utf-8")
    m = re.search(r"```json\s*(\{.*?\})\s*```", texto, re.DOTALL)
    if not m:
        print("Erro: Nao foi possivel encontrar o bloco JSON na skill squad-setup.")
        sys.exit(1)
        
    skill_json = json.loads(m.group(1))
    skill_keys = set(skill_json.keys())
    
    # 3. Compara
    if contract_keys != skill_keys:
        print("FALHA DE SINCRONIA DO CONTRATO")
        missing_in_skill = contract_keys - skill_keys
        extra_in_skill = skill_keys - contract_keys
        if missing_in_skill:
            print(f"Chaves no contract.json mas faltando na skill: {missing_in_skill}")
        if extra_in_skill:
            print(f"Chaves na skill mas faltando no contract.json: {extra_in_skill}")
        sys.exit(1)
        
    print("Contrato sincronizado com sucesso.")

if __name__ == "__main__":
    test_contract_sync()
