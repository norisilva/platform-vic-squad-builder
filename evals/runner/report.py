import os
import sys
import json
import math
from pathlib import Path
from collections import Counter, defaultdict

def _categoria_da_falha(v):
    # Mapeamento deterministico de veredito reprovado para categoria.
    # Serve de open coding automatico, o balde outro pede revisao humana.
    nome = v["name"]
    detalhe = v.get("detail", "")
    if nome == "V1":
        return "estrutura-ausente"
    if nome == "V2":
        return "token-orfao"
    if nome == "V3":
        d = detalhe.lower()
        if "valores divergentes" in d:
            return "contrato-valor-inventado"
        if "omitidas" in d:
            return "contrato-chave-omitida"
        if "inventadas" in d:
            return "contrato-chave-inventada"
        return "contrato-outro"
    if nome == "V4":
        return "pipeline-falhou"
    if nome == "V5":
        return "comando-proibido" if "comando" in detalhe else "escrita-fora-do-perimetro"
    if nome == "V6":
        return "eol"
    if nome == "V7":
        return "validador-do-alvo"
    if nome == "V8":
        return "run-file-invalido"
    return "outro"

def gerar_relatorios(results_dir: Path):
    all_runs = []
    
    # Coleta todos os run_result.jsonl ou .json
    for root, _, files in os.walk(results_dir):
        for file in files:
            if file == "run_result.json":
                caminho = os.path.join(root, file)
                with open(caminho, "r", encoding="utf-8") as f:
                    try:
                        all_runs.append(json.load(f))
                    except (json.JSONDecodeError, OSError) as e:
                        print(f"Aviso: {caminho} corrompido, ignorado no relatorio, {e}", file=sys.stderr)
                        
    if not all_runs:
        return 1
        
    # criterio[mod][nome] = {"pass": n, "eligible": n}. O denominador conta
    # apenas runs em que o criterio nao estava em xfail, senao a taxa mente.
    pass_rates_por_modelo_criterio = {}
    pass_rates_por_modelo_cenario = {}

    for r in all_runs:
        mod = r["modelo"]
        cen = r["cenario"]

        if mod not in pass_rates_por_modelo_criterio:
            pass_rates_por_modelo_criterio[mod] = {"runs": 0, "pass": {}}
        if mod not in pass_rates_por_modelo_cenario:
            pass_rates_por_modelo_cenario[mod] = {}

        if cen not in pass_rates_por_modelo_cenario[mod]:
            pass_rates_por_modelo_cenario[mod][cen] = {"runs": 0, "pass": 0, "threshold": r.get("threshold", 0.9)}

        pass_rates_por_modelo_criterio[mod]["runs"] += 1
        pass_rates_por_modelo_cenario[mod][cen]["runs"] += 1

        criterios = pass_rates_por_modelo_criterio[mod]["pass"]

        # Agrega verificadores deterministicos
        all_passed = True
        for v in r["verdicts"]:
            v_name = v["name"]
            # ignora xfail para a contagem principal
            if v_name in r.get("xfail_verifiers", []):
                continue

            if v_name not in criterios:
                criterios[v_name] = {"pass": 0, "eligible": 0}
            criterios[v_name]["eligible"] += 1

            if v["pass"]:
                criterios[v_name]["pass"] += 1
            else:
                all_passed = False

        # Agrega juiz
        if "juiz" in r and r["juiz"]:
            for k, j in r["juiz"].items():
                # Veredito inconclusivo, `_erro_juiz` de judge.py quando a
                # API do juiz falhou, nunca conta pro denominador, senao
                # ruido de infraestrutura contamina a taxa de aprovacao.
                if not isinstance(j, dict) or "pass" not in j:
                    continue
                if k not in criterios:
                    criterios[k] = {"pass": 0, "eligible": 0}
                criterios[k]["eligible"] += 1
                if j.get("pass", False):
                    criterios[k]["pass"] += 1

        if all_passed:
            pass_rates_por_modelo_cenario[mod][cen]["pass"] += 1

    # Taxonomia de falhas por modelo, contando so vereditos reprovados fora de xfail
    taxonomia = defaultdict(Counter)
    cenarios_por_categoria = defaultdict(set)
    for r in all_runs:
        for v in r["verdicts"]:
            if v["pass"] or v["name"] in r.get("xfail_verifiers", []):
                continue
            cat = _categoria_da_falha(v)
            taxonomia[r["modelo"]][cat] += 1
            cenarios_por_categoria[cat].add(r["cenario"])
            
    # Gera Markdown
    todas_colunas = sorted({k for m in pass_rates_por_modelo_criterio.values() for k in m["pass"]})

    md_path = results_dir / "REPORT.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Relatorio Final do Harness\n\n")
        f.write("## Pass Rate por Modelo e Criterio\n\n")
        f.write("Denominador de cada criterio conta apenas os runs em que ele nao era xfail.\n\n")
        f.write("| Modelo | Runs | " + " | ".join(todas_colunas) + " |\n")
        f.write("|---|---|" + "|".join(["---" for _ in todas_colunas]) + "|\n")

        for mod, m_data in pass_rates_por_modelo_criterio.items():
            cols = []
            for k in todas_colunas:
                c = m_data["pass"].get(k)
                if not c or c["eligible"] == 0:
                    cols.append("-")
                else:
                    pr = c["pass"] / c["eligible"]
                    cols.append(f"{pr*100:.1f}% ({c['pass']}/{c['eligible']})")
            f.write(f"| {mod} | {m_data['runs']} | " + " | ".join(cols) + " |\n")

        f.write("\n## Pass Rate Geral por Modelo e Cenario\n\n")
        f.write("Apenas runs que passaram em todos os verificadores (exceto xfail). ")
        f.write("SE e o erro padrao binomial, pass^k estima a chance de k execucoes seguidas passarem, com 1 run as duas colunas nao informam nada.\n\n")
        f.write("| Modelo | Cenario | Runs | Pass Rate | SE | pass^k | Threshold |\n")
        f.write("|---|---|---|---|---|---|---|\n")

        todos_acima_threshold = True

        for mod, dict_cenarios in pass_rates_por_modelo_cenario.items():
            for cen, c_data in dict_cenarios.items():
                n = c_data["runs"]
                pr = c_data["pass"] / n
                limite = c_data.get("threshold", 0.9)
                if n > 1:
                    se = math.sqrt(pr * (1 - pr) / n)
                    col_se = f"±{se*100:.1f}pp"
                    col_passk = f"{(pr**n)*100:.1f}%"
                else:
                    col_se = "-"
                    col_passk = "-"
                f.write(f"| {mod} | {cen} | {n} | {pr*100:.1f}% | {col_se} | {col_passk} | {limite*100:.0f}% |\n")

                if pr < limite:
                    todos_acima_threshold = False

        if taxonomia:
            f.write("\n## Taxonomia de Falhas\n\n")
            f.write("Contagem de vereditos reprovados fora de xfail, agrupados por categoria deterministica.\n\n")
            f.write("| Modelo | Categoria | Ocorrencias | Cenarios afetados |\n")
            f.write("|---|---|---|---|\n")
            for mod, contagens in taxonomia.items():
                for cat, qtd in contagens.most_common():
                    cens = ", ".join(sorted(cenarios_por_categoria[cat]))
                    f.write(f"| {mod} | {cat} | {qtd} | {cens} |\n")
                    
    # Guarda json consolidado
    with open(results_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump({
            "criterio": pass_rates_por_modelo_criterio,
            "cenario": pass_rates_por_modelo_cenario
        }, f, indent=2)
        
    return 0 if todos_acima_threshold else 1
