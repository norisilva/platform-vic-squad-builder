import sys
import json
import re
from pathlib import Path

def test_catalogs():
    repo_root = Path(__file__).resolve().parent.parent
    
    # Load accepted keys from contract.json
    contract_path = repo_root / "scripts" / "contract.json"
    if not contract_path.exists():
        print(f"Erro: {contract_path} nao existe.")
        sys.exit(1)
        
    try:
        data = json.loads(contract_path.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"Erro no parsing do contract: {e}")
        sys.exit(1)
        
    tipos_conhecidos = ["python_backend", "java_backend", "typescript_backend", "typescript_frontend", "go_backend", "outro"]
    personas_conhecidas = ["brad-pm", "brad-arch", "brad-dev", "brad-reviewer", "brad-qa"]
    prioridades_conhecidas = ["P0", "P1", "P2"]
    
    catalogs = [
        repo_root / "template" / ".squad" / "code_review" / "CATALOGO_GUARDRAILS.yaml",
        repo_root / "template" / ".squad" / "qa" / "CATALOGO_GUARDRAILS.yaml"
    ]
    
    erros = []
    
    for cat in catalogs:
        if not cat.exists():
            erros.append(f"Catalogo nao encontrado: {cat}")
            continue
            
        texto = cat.read_text(encoding="utf-8")
        linhas = texto.splitlines()
        
        chaves_lidas = set()
        
        # Validacao estrutural burra mas estrita para bater com o parser do extractor
        card_atual = {}
        chave_atual = None
        
        for i, linha in enumerate(linhas):
            num = i + 1
            if not linha.strip() or linha.strip().startswith("#"):
                continue
                
            # Identificacao de chave raiz (sem espacos no inicio)
            if not linha.startswith(" "):
                if not linha.endswith(":"):
                    erros.append(f"{cat.name}:{num} Chave raiz invalida (falta dois-pontos): '{linha}'")
                chave_atual = linha.split(":")[0].strip()
                chaves_lidas.add(chave_atual)
                continue
            
            # Aninhamento profundo (mais de 4 espacos) reprovado
            if linha.startswith("      "):
                erros.append(f"{cat.name}:{num} Aninhamento alem de 2 niveis (mais de 4 espacos indentados) detectado.")
                
            linha_strip = linha.strip()
            
            # Novo card
            if linha_strip.startswith("- "):
                if card_atual:
                    # Validar completude do card anterior
                    for k in ["titulo", "descricao", "persona", "prioridade"]:
                        if k not in card_atual:
                            erros.append(f"{cat.name} Em '{chave_atual}', card faltando '{k}': {card_atual}")
                            
                    if card_atual.get("titulo", "").startswith("-"):
                        erros.append(f"{cat.name} Em '{chave_atual}', titulo invalido (nao pode comecar com hifen): '{card_atual.get('titulo')}'")
                    if any(c in card_atual.get("titulo", "") for c in ['$', '`', '"', "'"]):
                        erros.append(f"{cat.name} Em '{chave_atual}', titulo invalido (caracteres proibidos $, `, \", '): '{card_atual.get('titulo')}'")
                    if card_atual.get("persona") not in personas_conhecidas:
                        erros.append(f"{cat.name} Em '{chave_atual}', persona invalida: {card_atual.get('persona')}")
                    if card_atual.get("prioridade") not in prioridades_conhecidas:
                        erros.append(f"{cat.name} Em '{chave_atual}', prioridade invalida: {card_atual.get('prioridade')}")
                        
                card_atual = {}
                parte = linha_strip[2:]
            else:
                parte = linha_strip
                
            if ":" not in parte:
                erros.append(f"{cat.name}:{num} Linha sem dois-pontos (possivel quebra de linha ou valor multilinha): '{linha_strip}'")
                continue
                
            k, v = parte.split(":", 1)
            card_atual[k.strip()] = v.strip().strip('"').strip("'")
            
        # Validar o ultimo card
        if card_atual:
            for k in ["titulo", "descricao", "persona", "prioridade"]:
                if k not in card_atual:
                    erros.append(f"{cat.name} Em '{chave_atual}', card faltando '{k}': {card_atual}")
            if card_atual.get("titulo", "").startswith("-"):
                erros.append(f"{cat.name} Em '{chave_atual}', titulo invalido (nao pode comecar com hifen): '{card_atual.get('titulo')}'")
            if any(c in card_atual.get("titulo", "") for c in ['$', '`', '"', "'"]):
                erros.append(f"{cat.name} Em '{chave_atual}', titulo invalido (caracteres proibidos $, `, \", '): '{card_atual.get('titulo')}'")
            if card_atual.get("persona") not in personas_conhecidas:
                erros.append(f"{cat.name} Em '{chave_atual}', persona invalida: {card_atual.get('persona')}")
            if card_atual.get("prioridade") not in prioridades_conhecidas:
                erros.append(f"{cat.name} Em '{chave_atual}', prioridade invalida: {card_atual.get('prioridade')}")

        for k in tipos_conhecidos:
            if k not in chaves_lidas:
                erros.append(f"Catalogo {cat.name} nao tem a chave obrigatoria '{k}'")
                
        for k in chaves_lidas:
            if k not in tipos_conhecidos:
                erros.append(f"Catalogo {cat.name} possui chave '{k}' que nao esta na lista de tipos conhecidos")

    if erros:
        print("FALHAS DE VALIDACAO NOS CATALOGOS:")
        for erro in erros:
            print(f"- {erro}")
        sys.exit(1)
        
    print("Catalogos validados com sucesso (V4 estrito).")

if __name__ == "__main__":
    test_catalogs()
