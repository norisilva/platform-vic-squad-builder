import os
import sys
import json
import shutil
import argparse
import re

def main():
    parser = argparse.ArgumentParser(description="Instancia uma squad agentica a partir do template com variaveis.")
    parser.add_argument("--config", required=True, help="Caminho para o JSON com as variaveis Handlebars.")
    parser.add_argument("--target", required=True, help="Caminho do diretorio onde o repositorio alvo sera gerado.")
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    target_dir = os.path.abspath(args.target)

    if not os.path.exists(config_path):
        print(f"Erro: Arquivo de configuracao {config_path} nao encontrado.", file=sys.stderr)
        sys.exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            variables = json.load(f)
    except Exception as e:
        print(f"Erro ao ler JSON: {e}", file=sys.stderr)
        sys.exit(1)

    contract_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contract.json")
    try:
        with open(contract_path, "r", encoding="utf-8") as f:
            contract_data = json.load(f)
            required_vars = contract_data.get("required_vars", [])
    except Exception as e:
        print(f"Erro ao ler contract.json: {e}", file=sys.stderr)
        sys.exit(1)
    
    missing = [v for v in required_vars if v not in variables]
    if missing:
        print(f"Erro: O JSON de configuracao precisa conter todas as variaveis padrao. Faltam: {missing}", file=sys.stderr)
        sys.exit(1)

    # Limpeza e formatacao de variaveis
    for k, v in variables.items():
        if isinstance(v, str):
            # Converte backslash do windows para barra normal no JSON
            v = v.replace("\\", "/")
            # Garante que as variaveis DIR_ terminem com barra para nao criar src/src/tests/
            if k.startswith("{{DIR_") and not v.endswith("/"):
                v = v + "/"
            variables[k] = v

    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    template_dir = os.path.abspath(os.path.join(scripts_dir, "..", "template"))

    if not os.path.exists(template_dir):
        print(f"Erro: Pasta template nao encontrada em {template_dir}.", file=sys.stderr)
        sys.exit(1)

    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    norm_target = os.path.normcase(target_dir)
    norm_template = os.path.normcase(template_dir)
    if norm_target == norm_template or norm_template.startswith(norm_target + os.sep):
        # Protecao: Nao podemos varrer o target_dir se o template_dir estiver dentro dele!
        # Isso destruiria o proprio template.
        print("Erro de seguranca: O diretorio target nao pode conter a pasta template da propria ferramenta.", file=sys.stderr)
        sys.exit(1)

    print(f"Copiando de {template_dir} para {target_dir}...")
    
    arquivos_copiados = []
    erros_permissao = []

    def ignore_files(dir_path, contents):
        # Ignora lixo de python compilado e git
        return [c for c in contents if c == "__pycache__" or c.endswith(".pyc") or c == ".git"]
    
    # Copia customizada registrando o que foi tocado para o os.walk() restrito
    for src_root, dirs, files in os.walk(template_dir):
        ignored = ignore_files(src_root, dirs + files)
        dirs[:] = [d for d in dirs if d not in ignored]
        
        rel_dir = os.path.relpath(src_root, template_dir)
        target_root = os.path.join(target_dir, rel_dir)
        
        if not os.path.exists(target_root):
            os.makedirs(target_root)
            
        for file in files:
            if file in ignored:
                continue
            src_file = os.path.join(src_root, file)
            dst_file = os.path.normpath(os.path.join(target_root, file))
            # O alvo pode existir, copiamos por cima
            try:
                shutil.copy2(src_file, dst_file)
                arquivos_copiados.append(dst_file)
            except PermissionError:
                erros_permissao.append(dst_file)

    print("Substituindo variaveis...")
    count = 0

    for path in arquivos_copiados:
        if path.endswith((".pyc", ".png", ".jpg", ".exe", ".dll", ".zip")):
            continue
            
        try:
            # Preserva os LF originais usando newline=''
            with open(path, "r", encoding="utf-8", newline='') as f:
                content = f.read()
        except UnicodeDecodeError:
            continue
        except PermissionError:
            erros_permissao.append(path)
            continue
        
        new_content = content
        for old_var, new_val in variables.items():
            new_content = new_content.replace(old_var, new_val)
        
        if new_content != content or path.endswith(".jsonl"):
            if path.endswith(".jsonl"):
                # Regra de EOL: arquivos .jsonl sao sempre normalizados para LF puro,
                # independente do estilo do fonte, pois o ledger_validator rejeita CRLF.
                # Demais arquivos preservam o estilo de newline do arquivo original.
                new_content = new_content.replace('\r\n', '\n')
            # Escrita atomica com os.replace
            tmp_path = path + ".tmp"
            try:
                with open(tmp_path, "w", encoding="utf-8", newline='\n') as f:
                    f.write(new_content)
                os.replace(tmp_path, path)
                if new_content != content:
                    count += 1
            except PermissionError:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                erros_permissao.append(path)

    if erros_permissao:
        print("\nAVISO: Os seguintes arquivos nao puderam ser alterados (PermissionError / Bloqueados):", file=sys.stderr)
        for e in erros_permissao:
            print(f" - {e}", file=sys.stderr)

    # Cria os diretorios customizados apontados no json (evita quebrar validadores)
    for chave in ["{{DIR_SRC}}", "{{DIR_TESTS}}"]:
        if chave in variables:
            dir_path = os.path.join(target_dir, variables[chave])
            os.makedirs(dir_path, exist_ok=True)

    # Pos check: Procura por tokens orfaos Handlebars
    regex_orfaos = re.compile(r"\{\{[A-Z_0-9]+\}\}")
    achados = 0
    arquivos_nao_verificados = []
    for path in arquivos_copiados:
        if not path.endswith((".pyc", ".png", ".exe", ".zip")):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    texto = f.read()
                    matches = regex_orfaos.findall(texto)
                    if matches:
                        print(f"AVISO: Tokens remanescentes encontrados em {path}: {set(matches)}", file=sys.stderr)
                        achados += len(matches)
            except (UnicodeDecodeError, PermissionError, OSError):
                # Arquivo binario, ilegivel ou bloqueado, nunca verificado de
                # verdade, registrado em vez de tratado como aprovado em
                # silencio, a falha de leitura nao prova ausencia de token.
                arquivos_nao_verificados.append(path)

    if arquivos_nao_verificados:
        print("\nAVISO: os arquivos abaixo nao puderam ser lidos na checagem de token orfao, confirme manualmente:", file=sys.stderr)
        for e in arquivos_nao_verificados:
            print(f" - {e}", file=sys.stderr)

    if achados > 0:
        print(f"\nERRO: {achados} ocorrencias de tokens orfaos encontradas. O template base ou o config JSON estao furados. Instanciacao abortada para proteger a integridade.", file=sys.stderr)
        sys.exit(1)

    print(f"\nSucesso! Squad instanciada no alvo. {count} arquivos sofreram injecao dinamica de variaveis.")

if __name__ == "__main__":
    main()
