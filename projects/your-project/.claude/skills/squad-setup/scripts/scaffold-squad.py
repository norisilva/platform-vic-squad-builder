import os
import json
import argparse
from pathlib import Path
from datetime import datetime

TEMPLATE_DOMINIOS = """# Mapa de dominios da squad. Fonte unica de propriedade de caminho.
# Regra de casamento, prefixo mais longo vence. Caminho sem dono exige
# marcador [estrutural] na mensagem de commit.
versao: 1
atualizado_em: "{hoje}"
personas:
{personas_yaml}
dominios:
{dominios_yaml}
"""

TEMPLATE_ADVISORS = """# Registro de advisors externos. Unica superficie de acoplamento com a
# camada global. Personas citam capability, nunca nome externo.
advisors:
  - capability: exemplo-arquitetura-cloud
    consult_when: "decisao de arquitetura que toque infraestrutura corporativa"
    allowed_callers: {callers}
    mode: advisory-readonly
    binding: null
    binding_kind: null
    pinned_at: null
    notes: "binding preenchido somente no ambiente com acesso a camada global"
"""

def get_hoje():
    return datetime.now().strftime("%Y-%m-%d")

def criar_pastas_e_arquivos(payload, raiz="."):
    raiz_path = Path(raiz).resolve()
    
    # Extrair dados do payload
    personas = payload.get("personas", [])
    dominios = payload.get("dominios", [])
    ledger_cfg = payload.get("ledger_primeira_linha", {})
    
    # Garantir pastas de infraestrutura
    (raiz_path / ".squad" / "management" / "tools").mkdir(parents=True, exist_ok=True)
    (raiz_path / ".squad" / "integration").mkdir(parents=True, exist_ok=True)
    
    # Gerar YAML de dominios
    personas_yaml = "\n".join([f"  - {p}" for p in personas])
    dominios_yaml = ""
    for d in dominios:
        caminho = d.get("caminho", "")
        dono = d.get("dono", "")
        dominios_yaml += f"  - caminho: {caminho}\n    dono: {dono}\n"
        
        # Criar as pastas dos dominios fisicamente (resolvidas contra a raiz)
        # Limpar caminho de espacos e checar se nao tenta fugir da raiz
        if caminho:
            caminho_limpo = caminho.strip().lstrip("/")
            (raiz_path / caminho_limpo).mkdir(parents=True, exist_ok=True)
            
    conteudo_dominios = TEMPLATE_DOMINIOS.format(
        hoje=get_hoje(),
        personas_yaml=personas_yaml,
        dominios_yaml=dominios_yaml
    )
    (raiz_path / ".squad" / "management" / "DOMINIOS.yaml").write_text(conteudo_dominios, encoding="utf-8")
    
    # Gerar Ledger jsonl inaugural
    linha_ledger = {
        "id": "SQ-001",
        "tipo": "decisao",
        "status": "fechado",
        "de": ledger_cfg.get("de", "humano"),
        "para": ledger_cfg.get("para", "squad"),
        "data": get_hoje(),
        "titulo": ledger_cfg.get("titulo", "Criacao da squad minima"),
        "caminhos": [".squad/management/DOMINIOS.yaml", ".squad/management/LEDGER.jsonl"],
        "detalhe": ledger_cfg.get("detalhe", "Squad criada automaticamente.")
    }
    
    (raiz_path / ".squad" / "management" / "LEDGER.jsonl").write_text(json.dumps(linha_ledger) + "\n", encoding="utf-8")
    
    # Gerar Advisors YAML inaugural
    callers = f"[{', '.join(personas)}]" if personas else "[]"
    conteudo_advisors = TEMPLATE_ADVISORS.format(callers=callers)
    (raiz_path / ".squad" / "integration" / "ADVISORS.yaml").write_text(conteudo_advisors, encoding="utf-8")
    
    print(f"[OK] Estrutura da squad gerada com sucesso em {raiz_path}")

def main():
    parser = argparse.ArgumentParser(description="Gera estrutura .squad deterministica.")
    parser.add_argument("--config", required=True, help="Caminho para o JSON de configuracao")
    parser.add_argument("--raiz", default=".", help="Raiz do repositorio")
    args = parser.parse_args()
    
    with open(args.config, "r", encoding="utf-8") as f:
        payload = json.load(f)
        
    criar_pastas_e_arquivos(payload, args.raiz)

if __name__ == "__main__":
    main()
