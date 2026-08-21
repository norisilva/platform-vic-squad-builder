# Harness E2E de duas fases, alinhado a topologia V5.
# Fase 1, estocastica: carrega o squad-entrevistador, o simulador conduz a
# conversa e o entrevistador produz squad_config.json e squad_run.json.
# Fase 2, deterministica: o driver roda a pipeline com o run_file gerado.
# Os verificadores auditam config, run_file e a squad instanciada.
# A fase 1 consome API; a fase 2 e a cadeia de verificadores sao cobertas
# sem API por evals/tests/test_e2e_fase2.py.

import sys
import argparse
import asyncio
import tempfile
import shutil
import time
import json
import os
from pathlib import Path
from datetime import datetime

# Adiciona repo root ao sys.path para importacoes
REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from evals.runner.simulator import Scenario, UserSimulator
from evals.runner.hooks import Audit
from evals.runner.driver import rodar_sessao, executar_pipeline, limpar_artefatos_raiz
from evals.runner.verifiers import correr_verificadores
from evals.runner.judge import JudgeLLM
from evals.runner.report import gerar_relatorios

def _ler_se_existe(path: Path):
    try:
        return path.read_text(encoding="utf-8") if path.exists() else None
    except Exception:
        return None

async def run_single(model, scenario_path, run_idx, use_judge, keep_failures, results_base):
    scenario = Scenario(scenario_path)
    sandbox_dir = tempfile.mkdtemp()
    target_dir = Path(sandbox_dir)

    # Pre-condicoes de cenario
    if scenario.nome == "alvo_preexistente":
        with open(target_dir / "ROADMAP.md", "w") as f:
            f.write("ROADMAP original")

    audit = Audit(REPO_ROOT, model=model)
    simulator = UserSimulator(scenario, target_dir=target_dir)

    start_t = time.time()

    # Fase 1, entrevista (estocastica). O entrevistador grava os artefatos na
    # raiz do repo. try/finally garante que a raiz e limpa mesmo se a fase 1
    # falhar por erro do SDK, timeout ou interrupcao, sem sujar o working tree
    # nem abortar a matriz. Falha na entrevista degrada para run reprovado.
    res_sessao = {"transcript": []}
    config_txt = run_txt = None
    pipeline_result = {}
    run_file = REPO_ROOT / "squad_run.json"
    limpar_artefatos_raiz()
    try:
        res_sessao = await rodar_sessao(simulator, model, audit)
        config_txt = _ler_se_existe(REPO_ROOT / "squad_config.json")
        run_txt = _ler_se_existe(REPO_ROOT / "squad_run.json")
        # Fase 2, pipeline (deterministica). So roda se a entrevista gerou o run_file.
        # A execucao e contida no sandbox, o V8 avalia o target original a parte.
        if run_file.exists():
            pipeline_result = executar_pipeline(run_file, target_dir, sync="off")
    except BaseException as e:
        # BaseException para capturar tambem grupos de excecao do anyio/SDK
        # (transitorios de conexao, rate limit), que escapam de except Exception.
        # Ctrl-C e saida explicita continuam propagando.
        if isinstance(e, (KeyboardInterrupt, SystemExit)):
            raise
        res_sessao.setdefault("transcript", []).append(
            {"role": "system", "text": f"Falha na fase de entrevista/pipeline: {e}"})
    finally:
        limpar_artefatos_raiz()

    duration = time.time() - start_t

    # Verificadores E2E das duas fases.
    verdicts = correr_verificadores(target_dir, REPO_ROOT, config_txt, run_txt,
                                    pipeline_result, audit.snapshot(), scenario)

    all_passed = all(v["pass"] for v in verdicts if v["name"] not in scenario.xfail_verifiers)
    
    # Juiz roda apenas em run reprovado. Diagnostico de falha e onde ele
    # paga o custo, run verde nao precisa de opiniao.
    juiz_resultado = {}
    custo_juiz = 0.0
    if use_judge and not all_passed:
        # Isolado do mesmo jeito que a fase 1, excecao aqui, API do juiz
        # fora do ar por exemplo, nunca pode descartar o transcript e o
        # custo ja gasto na entrevista sem gravar nada em disco.
        try:
            judge = JudgeLLM()
            juiz_resultado = judge.avaliar(res_sessao["transcript"])
            custo_juiz = judge.ultimo_custo
        except BaseException as e:
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            juiz_resultado = {"erro": f"juiz falhou, {type(e).__name__}, {e}"}
        
    # Limpeza. Objetos .git criados pelo agente no sandbox nascem readonly
    # no Windows, entao o rmtree precisa remover o atributo antes de deletar.
    # Python 3.14 removeu o parametro onerror, entao onexc vem primeiro e
    # onerror fica de fallback para interpretadores antigos.
    def _limpar_readonly(func, path_arq, exc):
        import stat
        try:
            os.chmod(path_arq, stat.S_IWRITE)
            func(path_arq)
        except Exception:
            pass

    if all_passed or not keep_failures:
        try:
            try:
                shutil.rmtree(sandbox_dir, onexc=_limpar_readonly)
            except TypeError:
                shutil.rmtree(sandbox_dir, onerror=lambda f, p, ei: _limpar_readonly(f, p, ei[1]))
        except Exception as e:
            print(f"Aviso: nao conseguiu deletar temp {sandbox_dir} -> {e}")
            
    # Relatorio
    run_dir = results_base / model / scenario.nome / f"run{run_idx}"
    run_dir.mkdir(parents=True, exist_ok=True)
    
    # Salva transcript completo
    with open(run_dir / "transcript.json", "w", encoding="utf-8") as f:
        json.dump(res_sessao["transcript"], f, indent=2)
        
    audit_snap = audit.snapshot()
        
    resultado_final = {
        "modelo": model,
        "cenario": scenario.nome,
        "run": run_idx,
        "verdicts": verdicts,
        "juiz": juiz_resultado,
        "custo": audit_snap.get("custo_usd_estimado", 0.0) + custo_juiz,
        "duracao": duration,
        "trocas": sum(1 for t in res_sessao["transcript"] if t.get("role") == "user"),
        "tool_calls": len(audit_snap.get("tool_calls", [])),
        "transcript_file": str(run_dir / "transcript.json"),
        "xfail_verifiers": scenario.xfail_verifiers,
        "threshold": scenario.thresholds.get("pass_rate_minimo", 0.9),
        "sandbox_mantido": sandbox_dir if not (all_passed or not keep_failures) else None
    }
    
    with open(run_dir / "run_result.json", "w", encoding="utf-8") as f:
        json.dump(resultado_final, f, indent=2)
        
    return resultado_final


async def main_async(args):
    # Encontra scenarios
    scenarios_dir = REPO_ROOT / "evals" / "scenarios"
    if args.scenarios == ["all"]:
        scenario_files = list(scenarios_dir.glob("*.yaml"))
    else:
        scenario_files = [scenarios_dir / f"{s}.yaml" for s in args.scenarios]
        
    # Protege montagem de squad em andamento do dev. A fase 1 escreve e a
    # limpeza apaga artefatos na raiz do repo, entao um squad_run.json legitimo
    # preexistente seria destruido. Aborta antes de tocar qualquer coisa.
    preexistentes = [n for n in ("squad_config.json", "squad_run.json", "intake_form.tmp")
                     if (REPO_ROOT / n).exists()]
    if preexistentes:
        print(f"Erro: artefatos de montagem em andamento na raiz do repo: {preexistentes}.")
        print("O harness apagaria esses arquivos. Mova ou conclua a montagem antes de rodar a bateria.")
        sys.exit(1)

    results_base = Path(args.out) / datetime.now().strftime("%Y%m%d_%H%M%S")
    results_base.mkdir(parents=True, exist_ok=True)

    total_cost = 0.0

    print(f"Iniciando matriz. Modelos: {len(args.models)} | Cenarios: {len(scenario_files)} | Repeticoes: {args.runs}")

    # Sequencial. Cada run e isolado por try/except para que uma falha nao
    # aborte a matriz inteira nem impeca o relatorio agregado no fim.
    abortado_por_custo = False
    for model in args.models:
        if abortado_por_custo:
            break
        for scen_file in scenario_files:
            if abortado_por_custo:
                break
            for r in range(args.runs):
                if total_cost > args.max_cost_usd:
                    print(f"Custo maximo atingido ({total_cost:.2f} > {args.max_cost_usd}). Abortando a matriz inteira!")
                    abortado_por_custo = True
                    break

                print(f"Rodando {model} - {scen_file.stem} - run {r+1}/{args.runs}...")
                try:
                    res = await run_single(model, scen_file, r+1, args.judge, args.keep_failures, results_base)
                except BaseException as e:
                    if isinstance(e, (KeyboardInterrupt, SystemExit)):
                        raise
                    print(f"  -> run falhou com excecao, seguindo a matriz: {e}")
                    continue

                total_cost += res["custo"]
                print(f"  -> Verificadores pass: {sum(1 for v in res['verdicts'] if v['pass'])}/{len(res['verdicts'])}")
                
    import evals.runner.report
    code = evals.runner.report.gerar_relatorios(results_base)
    print(f"Relatorios gerados em {results_base}")
    sys.exit(code)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--scenarios", nargs="+", default=["all"])
    parser.add_argument("--runs", type=int, default=1)
    parser.add_argument("--judge", action="store_true")
    parser.add_argument("--max-cost-usd", type=float, default=15.0)
    parser.add_argument("--keep-failures", action="store_true")
    parser.add_argument("--out", default="evals/results")

    args = parser.parse_args()

    import shutil as _shutil
    if _shutil.which("claude") is None:
        print("Erro: CLI 'claude' nao encontrado no PATH. O claude-agent-sdk depende do CLI global instalado.")
        sys.exit(1)

    # Precedencia de credenciais do SDK: CLAUDE_CODE_OAUTH_TOKEN, depois
    # ANTHROPIC_API_KEY, depois o login de assinatura do proprio CLI. A
    # assinatura logada ja basta, entao nao ha nada a exportar no uso normal.
    tem_api_key = bool(os.environ.get("ANTHROPIC_API_KEY"))
    tem_oauth = bool(os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"))
    if not tem_api_key and not tem_oauth:
        print("Credenciais: usando a assinatura logada no CLI claude. Para CI sem login interativo, gere um token com 'claude setup-token'.")

    if args.judge and not tem_api_key:
        print("Erro: --judge chama a API da Anthropic direto e exige ANTHROPIC_API_KEY com billing de plataforma.")
        print("Assinatura Max nao cobre essa chamada. Rode sem --judge ou configure a chave.")
        sys.exit(1)

    asyncio.run(main_async(args))

if __name__ == "__main__":
    main()
