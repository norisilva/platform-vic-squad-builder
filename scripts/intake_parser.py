import sys
import os
import re
import json
import subprocess
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from squad_config_constants import BOARDS_VALIDOS, CHAVES_INJETADAS, TIPOS_PROJETO_VALIDOS, TOPOLOGIA_VALIDOS  # noqa: E402

def get_defaults():
    repo_root = Path(__file__).resolve().parent.parent
    contract_path = repo_root / "scripts" / "contract.json"
    skill_path = repo_root / "skills" / "squad-setup" / "SKILL.md"
    
    defaults = {}
    required_vars = []
    if contract_path.exists():
        try:
            contract_data = json.loads(contract_path.read_text(encoding="utf-8"))
            required_vars = contract_data.get("required_vars", [])
            if "defaults" in contract_data and contract_data["defaults"]:
                defaults.update(contract_data["defaults"])
        except Exception:
            pass
            
    if skill_path.exists() and not defaults:
        try:
            texto = skill_path.read_text(encoding="utf-8")
            m = re.search(r"```json\s*(\{.*?\})\s*```", texto, re.DOTALL)
            if m:
                defaults = json.loads(m.group(1))
        except Exception:
            pass
            
    if not defaults:
        print("[ERRO FATAL] Nao foi possivel carregar os defaults de contract.json ou SKILL.md. O pipeline base esta corrompido.", file=sys.stderr)
        sys.exit(2)
        
    if not required_vars:
        print("[ERRO FATAL] contract.json nao definiu required_vars ou esta vazio.", file=sys.stderr)
        sys.exit(2)
        
    faltando = [k for k in required_vars if k not in defaults and k not in CHAVES_INJETADAS]
    if faltando:
        print(f"[ERRO FATAL] Defaults incompletos. Faltam as chaves estruturais: {faltando}", file=sys.stderr)
        sys.exit(2)
        
    return defaults

def main():
    if len(sys.argv) < 2:
        print("Uso: python scripts/intake_parser.py <arquivo>", file=sys.stderr)
        sys.exit(1)
        
    arquivo = Path(sys.argv[1])
    if not arquivo.exists():
        print(f"Erro: arquivo {arquivo} nao existe.", file=sys.stderr)
        sys.exit(1)
        
    texto = arquivo.read_text(encoding="utf-8")
    
    inicio_match = re.search(r"^SQUAD_FORM_INICIO\s*$", texto, re.MULTILINE)
    fim_match = re.search(r"^SQUAD_FORM_FIM\s*$", texto, re.MULTILINE)
    
    if not inicio_match or not fim_match or inicio_match.start() >= fim_match.start():
        print("Erro: Bloco SQUAD_FORM_INICIO e SQUAD_FORM_FIM nao encontrado.", file=sys.stderr)
        sys.exit(1)
        
    # (B2) Pega o primeiro bloco se tiver mais de um
    bloco = texto[inicio_match.end():fim_match.start()].strip()
    linhas = bloco.splitlines()
    
    dados = {}
    for linha in linhas:
        # (B1) Corte apenas em espaco seguido de cerquilha
        partes = re.split(r'\s+#', linha)
        linha_util = partes[0].strip()
        if not linha_util or ":" not in linha_util:
            continue
        chave, valor = linha_util.split(":", 1)
        chave = chave.strip()
        
        # (B2) Aviso se houver labels repetidos
        if chave in dados:
            print(f"Aviso: label duplicado encontrado: {chave}, mantendo o ultimo valor.", file=sys.stderr)
            
        dados[chave] = valor.strip()
        
    campos_form = ["source_dir", "tests_dir", "nome_do_projeto", "github_repo_slug", "board", "alvo_absoluto", "tipo_projeto", "topologia_repositorio"]
    
    pendentes = []
    
    for campo in campos_form:
        if campo not in dados or not dados[campo]:
            pendentes.append(f"PENDENTE: {campo} (vazio)")
            continue
            
        valor = dados[campo]
        
        # (A3) Normalizacao dos caminhos source_dir e tests_dir
        if campo in ("source_dir", "tests_dir"):
            valor = valor.replace("\\", "/")
            if valor and not valor.endswith("/"):
                valor += "/"
            dados[campo] = valor
        
        if campo == "board":
            if valor not in BOARDS_VALIDOS:
                pendentes.append(f"PENDENTE: {campo} (invalido, use github, jira ou none)")
        elif campo == "alvo_absoluto":
            if not Path(valor).is_absolute():
                pendentes.append(f"PENDENTE: {campo} (deve ser caminho absoluto)")
        elif campo == "tipo_projeto":
            if valor not in TIPOS_PROJETO_VALIDOS:
                pendentes.append(f"PENDENTE: {campo} (invalido, use um dos permitidos)")
        elif campo == "topologia_repositorio":
            if valor not in TOPOLOGIA_VALIDOS:
                pendentes.append(f"PENDENTE: {campo} (invalido, use hub ou unico)")
                
    if pendentes:
        for p in pendentes:
            print(p)
        sys.exit(1)
        
    # Tudo valido mecanicamente, carregar defaults (M1 check) e gerar tmp config
    defaults = get_defaults()
    
    defaults["{{DIR_SRC}}"] = dados["source_dir"]
    defaults["{{DIR_TESTS}}"] = dados["tests_dir"]
    defaults["{{NOME_DO_PROJETO}}"] = dados["nome_do_projeto"]
    defaults["{{GITHUB_REPO_SLUG}}"] = dados["github_repo_slug"]
    defaults["{{TIPO_PROJETO}}"] = dados["tipo_projeto"]
    defaults["{{TOPOLOGIA_REPOSITORIO}}"] = dados["topologia_repositorio"]
    # SPEC-046. Antes desta correcao, board so ia para squad_run.json e
    # nunca sobrevivia a instanciacao. Agora tambem entra em
    # squad_config.json, a mesma chave que squad_instantiator.py usa para
    # substituir {{BOARD}} dentro de DOMINIOS.yaml.
    defaults["{{BOARD}}"] = dados["board"]
    
    repo_root = Path(__file__).resolve().parent.parent
    config_tmp_path = repo_root / "squad_config.tmp.json"
    
    config_tmp_path.write_text(json.dumps(defaults, indent=2), encoding="utf-8")
    
    # (A1) Rodar o validador no arquivo temporario
    validator_script = repo_root / "scripts" / "squad_config_validator.py"
    res = subprocess.run([sys.executable, str(validator_script), str(config_tmp_path)], capture_output=True, text=True)
    
    if res.returncode != 0:
        config_tmp_path.unlink(missing_ok=True)
        # Parse erro do validador para linhas PENDENTE
        # Ex: "A chave {{DIR_SRC}} ('../src') falhou..." -> "PENDENTE: source_dir (validador: ...)"
        mapping = {
            "{{DIR_SRC}}": "source_dir",
            "{{DIR_TESTS}}": "tests_dir",
            "{{NOME_DO_PROJETO}}": "nome_do_projeto",
            "{{GITHUB_REPO_SLUG}}": "github_repo_slug",
            "{{TIPO_PROJETO}}": "tipo_projeto",
            "{{BOARD}}": "board",
            "{{TOPOLOGIA_REPOSITORIO}}": "topologia_repositorio"
        }
        
        # Output as pendencias baseadas nos erros
        has_pendente = False
        for line in res.stdout.splitlines():
            if line.startswith("- "):
                erro_msg = line[2:]
                for key_template, field_name in mapping.items():
                    if key_template in erro_msg:
                        print(f"PENDENTE: {field_name} (validador rejeitou: {erro_msg})")
                        has_pendente = True
                        
        if not has_pendente:
            print(f"PENDENTE: erro_geral (validador rejeitou: {res.stdout.strip()})")
            
        sys.exit(1)
        
    # Validou no temporario, gerar defintivos
    config_path = repo_root / "squad_config.json"
    run_file_path = repo_root / "squad_run.json"
    
    config_tmp_path.replace(config_path)
    
    run_file = {
        "config": "squad_config.json",
        "target": dados["alvo_absoluto"],
        "board": dados["board"]
    }
    
    run_file_path.write_text(json.dumps(run_file, indent=2), encoding="utf-8")
    
    # (M3) Apagar temporario do form se for o pre-determinado
    if arquivo.name == "intake_form.tmp":
        arquivo.unlink(missing_ok=True)
        
    print("[OK]")
    sys.exit(0)

if __name__ == "__main__":
    main()
