import argparse
import sys
import json
import re
from pathlib import Path

def get_tipo_projeto(squad_root: Path) -> str:
    dominios_path = squad_root / ".squad" / "management" / "DOMINIOS.yaml"
    if not dominios_path.exists():
        print(f"Erro: Arquivo DOMINIOS.yaml nao encontrado em {dominios_path}", file=sys.stderr)
        sys.exit(1)
        
    texto = dominios_path.read_text(encoding="utf-8")
    m = re.search(r"^\s*tipo_projeto:\s*[\"']?([^\"'\s]+)[\"']?", texto, re.MULTILINE)
    if not m:
        print("Erro: Chave 'tipo_projeto' nao encontrada ou mal formatada no DOMINIOS.yaml.", file=sys.stderr)
        sys.exit(1)
        
    return m.group(1).strip()

def parse_yaml_catalog(yaml_path: Path, chave: str) -> list:
    if not yaml_path.exists():
        print(f"Erro: Catalogo {yaml_path} nao encontrado.", file=sys.stderr)
        sys.exit(1)
        
    # Usando parser burro focado apenas na chave especifica para evitar depedencia externa (pyyaml)
    # Como os catalogos sao estritamente formatados em 2 niveis
    linhas = yaml_path.read_text(encoding="utf-8").splitlines()
    capturando = False
    cards = []
    card_atual = {}
    
    for linha in linhas:
        if not linha.strip() or linha.strip().startswith("#"):
            continue
            
        # Raiz
        if not linha.startswith(" "):
            if linha.startswith(f"{chave}:"):
                capturando = True
                continue
            else:
                capturando = False
                continue
                
        if capturando:
            linha_strip = linha.strip()
            if linha_strip.startswith("- "):
                if card_atual:
                    cards.append(card_atual)
                card_atual = {}
                # Parsing of - titulo: "blabla"
                parte = linha_strip[2:]
            else:
                parte = linha_strip
                
            if ":" in parte:
                k, v = parte.split(":", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                card_atual[k] = v

    if card_atual:
        cards.append(card_atual)
        
    return cards

def main():
    parser = argparse.ArgumentParser(description="Extrai cards do catalogo baseado no tipo de projeto local")
    parser.add_argument("--domain", choices=["code_review", "qa"], required=True, help="Dominio do catalogo a ser lido")
    parser.add_argument("--output", required=True, help="Caminho do arquivo JSON de saida")
    
    args = parser.parse_args()
    
    # Raiz da squad
    script_dir = Path(__file__).resolve().parent
    squad_root = script_dir.parent.parent.parent
    
    tipo = get_tipo_projeto(squad_root)
    
    catalogo_path = squad_root / ".squad" / args.domain / "CATALOGO_GUARDRAILS.yaml"
    
    cards = parse_yaml_catalog(catalogo_path, tipo)
    if not cards:
        print(f"Aviso: Nenhuma regra especifica encontrada para o tipo '{tipo}' no dominio {args.domain}. Tentando fallback 'outro'.", file=sys.stderr)
        cards = parse_yaml_catalog(catalogo_path, "outro")
        if not cards:
            print("Erro: Chave 'outro' tambem nao existe. Falha catastrofica do catalogo.", file=sys.stderr)
            sys.exit(1)
            
    out_path = Path(args.output)
    out_path.write_text(json.dumps(cards, indent=2), encoding="utf-8")
    print(f"[{args.domain}] Cards extraidos com sucesso ({len(cards)}) e gravados em {args.output}")

if __name__ == "__main__":
    main()
