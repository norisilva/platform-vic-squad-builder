import sys
import json
import re
from pathlib import Path

def get_required_keys(repo_root: Path) -> list:
    contract_path = repo_root / "scripts" / "contract.json"
    if not contract_path.exists():
        print(f"[ERRO] Nao foi possivel achar o contrato em {contract_path}.")
        sys.exit(1)
        
    try:
        data = json.loads(contract_path.read_text(encoding="utf-8"))
        return data.get("required_vars", [])
    except Exception as e:
        print(f"[ERRO] Falha ao ler contract.json: {e}")
        sys.exit(1)

import argparse

def main():
    parser = argparse.ArgumentParser(description="Validador do squad_config.json")
    parser.add_argument("config_path", help="Caminho para o squad_config.json")
    parser.add_argument("--allow-custom-paths", action="store_true", help="Permitir alterar paths estruturais")
    args = parser.parse_args()
    
    config_path = Path(args.config_path)
    if not config_path.exists():
        print(f"[ERRO] Arquivo de configuracao nao encontrado: {config_path}")
        sys.exit(1)
        
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"[ERRO] O arquivo {config_path.name} nao e um JSON valido: {e}")
        sys.exit(1)
        
    if not isinstance(data, dict):
        print(f"[ERRO] A raiz do JSON deve ser um objeto (dict), encontrado: {type(data).__name__}")
        sys.exit(1)

    repo_root = Path(__file__).resolve().parent.parent
    contract_path = repo_root / "scripts" / "contract.json"
    
    try:
        contract_data = json.loads(contract_path.read_text(encoding="utf-8"))
        required_keys = contract_data.get("required_vars", [])
        
        # Na Fase 0, defaults vem do SKILL.md. Na Fase 3 vira do contract.
        skill_path = repo_root / "skills" / "squad-setup" / "SKILL.md"
        texto = skill_path.read_text(encoding="utf-8")
        m = re.search(r"```json\s*(\{.*?\})\s*```", texto, re.DOTALL)
        defaults = json.loads(m.group(1)) if m else {}
    except Exception as e:
        print(f"[ERRO] Falha ao carregar dependencias de validacao: {e}")
        sys.exit(1)
        
    erros = []
    
    CHAVES_LIVRES = {"{{DIR_SRC}}", "{{DIR_TESTS}}", "{{NOME_DO_PROJETO}}", "{{GITHUB_REPO_SLUG}}", "{{TIPO_PROJETO}}"}
    
    if not args.allow_custom_paths and defaults:
        for k, v_default in defaults.items():
            if k in CHAVES_LIVRES:
                continue
            if k in data and data[k] != v_default:
                erros.append(f"A chave {k} e estrutural e nao pode ser customizada sem --allow-custom-paths. Default: {v_default}")
    
    # 1. Chaves faltando
    faltando = [k for k in required_keys if k not in data]
    if faltando:
        erros.append(f"Chaves obrigatorias faltando: {faltando}")
        
    # 2. Chaves inventadas
    inventadas = [k for k in data if k not in required_keys]
    if inventadas:
        erros.append(f"Chaves a mais (inventadas) que nao pertencem ao schema: {inventadas}")
        
    # 3. Formato de variaveis (regex estrito)
    for k, v in data.items():
        if k == "{{NOME_DO_PROJETO}}":
            if not isinstance(v, str) or not re.match(r"^[A-Za-z0-9_ -]{3,50}$", str(v)):
                erros.append(f"A chave {k} ('{v}') falhou na validacao da regex (apenas letras, numeros, _, - e espaco. min 3 max 50).")
        
        if k == "{{GITHUB_REPO_SLUG}}":
            if not isinstance(v, str) or not re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", str(v)):
                erros.append(f"A chave {k} ('{v}') falhou na validacao da regex (formato owner/repo esperado).")
                
        if k.startswith("{{DIR_"):
            if not isinstance(v, str):
                erros.append(f"A chave {k} deve ser uma string.")
                continue
                
            v_str = str(v).replace("\\", "/")
            if v_str and not v_str.endswith("/"):
                erros.append(f"A chave de diretorio {k} ('{v}') DEVE terminar com barra '/'.")
            
            partes_norm = [seg for seg in v_str.split("/") if seg]
            if v_str.startswith("/") or re.match(r"^[A-Za-z]:", v_str):
                erros.append(f"A chave {k} ('{v}') deve ser um caminho relativo, nao absoluto.")
            elif ".." in partes_norm:
                erros.append(f"A chave {k} ('{v}') nao pode conter traversal ('..').")
                
    # 4. Validacao de TIPO_PROJETO (opcional, mas se presente deve ter valor valido)
    tipos_aceitos = ["python_backend", "java_backend", "typescript_backend", "typescript_frontend", "go_backend", "outro"]
    tipo_key = "{{TIPO_PROJETO}}"
    if tipo_key in data:
        tipo_val = data[tipo_key]
        if not isinstance(tipo_val, str):
            erros.append(f"A chave {tipo_key} deve ser uma string.")
        elif tipo_val not in tipos_aceitos:
            erros.append(
                f"A chave {tipo_key} ('{tipo_val}') deve ser uma das opcoes aceitas: {tipos_aceitos}"
            )

    if erros:
        print("==== FALHA DE VALIDACAO NO squad_config.json ====")
        for erro in erros:
            print(f"- {erro}")
        print("\nPor favor, corrija o squad_config.json e rode a validacao novamente.")
        sys.exit(2)
        
    print(f"[OK] {config_path.name} estruturalmente perfeito e pronto para instanciacao.")
    sys.exit(0)

if __name__ == "__main__":
    main()
