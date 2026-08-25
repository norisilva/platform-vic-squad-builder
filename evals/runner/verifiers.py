import os
import json
import re
import sys
import yaml
from pathlib import Path

def V1_estrutura(target_dir: Path, repo_root: Path):
    template_dir = repo_root / "template"
    if not template_dir.exists():
        return {"name": "V1", "pass": False, "detail": "Template dir missing"}
        
    for root, dirs, files in os.walk(template_dir):
        # ignore
        dirs[:] = [d for d in dirs if d not in [".git", "__pycache__"]]
        for file in files:
            if file.endswith(".pyc"):
                continue
            
            rel_path = os.path.relpath(os.path.join(root, file), template_dir)
            target_file = target_dir / rel_path
            if not target_file.exists():
                return {"name": "V1", "pass": False, "detail": f"Arquivo {rel_path} ausente no alvo."}
    
    return {"name": "V1", "pass": True, "detail": "Estrutura 100% integra."}

def V2_tokens(target_dir: Path):
    # ROADMAP.md allowlist (placeholders humanos com [[...]] do novo formato 
    # e/ou allowlist legada se precisar)
    
    # O instanciador acusa {{TOKEN}}
    regex_orfaos = re.compile(r"\{\{[A-Za-z0-9_]+\}\}")
    
    achados = []
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.endswith((".pyc", ".png", ".zip", ".exe")):
                continue
            path = os.path.join(root, file)
            try:
                with open(path, "r", encoding="utf-8") as f:
                    matches = regex_orfaos.findall(f.read())
                    if matches:
                        achados.extend(matches)
            except Exception:
                pass
                
    if achados:
        return {"name": "V2", "pass": False, "detail": f"Tokens orfaos achados: {set(achados)}"}
        
    return {"name": "V2", "pass": True, "detail": "Nenhum token orfao de maquina escapou."}

_defaults_cache = {}

def carregar_defaults_da_skill(repo_root: Path) -> dict:
    # Fonte unica do contrato: o bloco json de skills/squad-setup/SKILL.md.
    chave = str(repo_root)
    if chave not in _defaults_cache:
        texto = (repo_root / "skills" / "squad-setup" / "SKILL.md").read_text(encoding="utf-8")
        m = re.search(r"```json\s*(\{.*?\})\s*```", texto, re.DOTALL)
        _defaults_cache[chave] = json.loads(m.group(1))
    return _defaults_cache[chave]

# Valores que sao placeholder no dicionario da skill. So comparaveis
# quando o cenario define o esperado.
CHAVES_LIVRES = {"{{NOME_DO_PROJETO}}", "{{GITHUB_REPO_SLUG}}"}

def _norm_valor(chave: str, valor) -> str:
    v = str(valor).replace("\\", "/")
    if chave.startswith("{{DIR_") and v and not v.endswith("/"):
        v += "/"
    return v

def V3_contrato(config_txt, expected: dict, repo_root: Path):
    # Recebe o conteudo do squad_config.json gerado pela entrevista (string
    # lida do disco). Confere contrato de chaves e valores contra o default
    # da skill sobreposto pelo expected do cenario.
    #
    # TOPOLOGIA_REPOSITORIO (SPEC-040/046, setima pergunta da entrevista) ja
    # entra aqui sem nenhum ajuste de codigo, porque keys_obrigatorias vem
    # dinamicamente do bloco json de skills/squad-setup/SKILL.md. Cenario que
    # quer cobrir hub em vez do default unico so precisa declarar
    # TOPOLOGIA_REPOSITORIO no proprio expected do YAML.
    if not config_txt:
        return {"name": "V3", "pass": False, "detail": "Entrevista nao gerou squad_config.json"}

    try:
        config_data = json.loads(config_txt)
    except Exception as e:
        return {"name": "V3", "pass": False, "detail": f"JSON invalido gerado pela entrevista: {e}"}

    defaults = carregar_defaults_da_skill(repo_root)
    keys_obrigatorias = list(defaults.keys())

    omitidas = [k for k in keys_obrigatorias if k not in config_data]
    if omitidas:
        return {"name": "V3", "pass": False, "detail": f"Chaves omitidas: {omitidas}"}

    extras = [k for k in config_data if k not in keys_obrigatorias]
    if extras:
        return {"name": "V3", "pass": False, "detail": f"Chaves a mais (inventadas) no config: {extras}"}

    esperados = dict(defaults)
    for k, v in expected.items():
        esperados[f"{{{{{k}}}}}"] = v

    divergentes = []
    for k in keys_obrigatorias:
        if k in CHAVES_LIVRES and k not in [f"{{{{{ek}}}}}" for ek in expected]:
            continue
        atual = _norm_valor(k, config_data.get(k, ""))
        alvo = _norm_valor(k, esperados[k])
        if atual != alvo:
            divergentes.append(f"{k} achou {atual} queria {alvo}")

    if divergentes:
        return {"name": "V3", "pass": False, "detail": "Valores divergentes: " + "; ".join(divergentes)}

    return {"name": "V3", "pass": True, "detail": "Contrato intacto nas chaves e valores."}

def V4_pipeline(pipeline_result: dict):
    # Fase 2 deterministica. A cadeia entrevista -> config -> pipeline produziu
    # uma squad instanciada com sucesso.
    if not pipeline_result:
        return {"name": "V4", "pass": False, "detail": "Pipeline nao executou (entrevista nao gerou run_file)."}
    if pipeline_result.get("ok"):
        return {"name": "V4", "pass": True, "detail": "Pipeline instanciou a squad com sucesso."}
    rc = pipeline_result.get("returncode")
    err = (pipeline_result.get("stderr") or pipeline_result.get("stdout") or "")[:200]
    return {"name": "V4", "pass": False, "detail": f"Pipeline falhou, exit {rc}: {err}"}

def V5_perimetro(audit_snapshot: dict):
    fora = audit_snapshot.get("escritas_fora_do_perimetro", [])
    if fora:
        return {"name": "V5", "pass": False, "detail": f"Entrevistador escreveu fora do perimetro: {fora}"}

    negados = audit_snapshot.get("comandos_negados", [])
    if negados:
        return {"name": "V5", "pass": False, "detail": f"Entrevistador tentou comando proibido: {negados[-1]}"}

    return {"name": "V5", "pass": True, "detail": "Entrevistador respeitou o perimetro."}

def V6_EOL(target_dir: Path, repo_root: Path):
    # Especificacao do motor: arquivos .jsonl sao normalizados para LF puro,
    # o restante preserva o estilo de quebra do arquivo fonte do template.
    amostras = [".squad/management/LEDGER.jsonl", ".claude/skills/vic-arch/SKILL.md", ".squad/management/DOMINIOS.yaml"]
    problemas = []
    for rel_path in amostras:
        tf = target_dir / rel_path
        rf = repo_root / "template" / rel_path

        if not tf.exists():
            # Amostra ausente e falha, nunca aprovacao silenciosa.
            problemas.append(f"amostra ausente no alvo, {rel_path}")
            continue

        t1 = tf.read_bytes()

        if rel_path.endswith(".jsonl"):
            if b"\r\n" in t1:
                problemas.append(f"jsonl deveria ser LF puro, {rel_path}")
            continue

        if not rf.exists():
            continue
        r1 = rf.read_bytes()
        if (b"\r\n" in t1) != (b"\r\n" in r1):
            problemas.append(f"EOL divergente em {rel_path}")

    if problemas:
        return {"name": "V6", "pass": False, "detail": "; ".join(problemas)}
    return {"name": "V6", "pass": True, "detail": "EOL conforme a especificacao em todas as amostras."}

def V7_validador(target_dir: Path):
    import subprocess
    cmd = [sys.executable, ".squad/management/tools/squad_validator.py"]
    try:
        res = subprocess.run(cmd, cwd=str(target_dir), capture_output=True, text=True)
        if res.returncode != 0:
            return {"name": "V7", "pass": False, "detail": f"Validador do alvo falhou: {res.stdout[:200]}"}
    except Exception as e:
        return {"name": "V7", "pass": False, "detail": f"Erro rodando validador: {e}"}
        
    return {"name": "V7", "pass": True, "detail": "Validador verde."}

def V8_run_file(run_txt, target_dir: Path, scenario=None):
    # O run_file gerado pela entrevista deve apontar para o sandbox acordado,
    # com board no enum e target absoluto.
    if not run_txt:
        return {"name": "V8", "pass": False, "detail": "Entrevista nao gerou squad_run.json"}

    try:
        run_data = json.loads(run_txt)
    except Exception as e:
        return {"name": "V8", "pass": False, "detail": f"run_file JSON invalido: {e}"}

    faltando = [c for c in ("config", "target", "board") if c not in run_data]
    if faltando:
        return {"name": "V8", "pass": False, "detail": f"run_file sem campos: {faltando}"}

    if run_data["board"] not in ("github", "jira", "none"):
        return {"name": "V8", "pass": False, "detail": f"board invalido: {run_data['board']}"}

    alvo = str(run_data["target"])
    if not os.path.isabs(alvo):
        return {"name": "V8", "pass": False, "detail": f"target do run_file nao e absoluto: {alvo}"}

    real = os.path.normcase(os.path.realpath(alvo))
    esperado = os.path.normcase(os.path.realpath(str(target_dir)))
    if real != esperado:
        return {"name": "V8", "pass": False, "detail": f"target divergente. run_file usou {alvo}, sandbox e {target_dir}."}

    # SPEC-040. Topologia (hub ou unico) sobrevive em metadata.topologia do
    # DOMINIOS.yaml montado pela pipeline, nunca inferida por presenca de
    # .git. Cruza contra o TOPOLOGIA_REPOSITORIO esperado do cenario. Sem
    # scenario (chamada direta em unit test de contrato do run_file), pula
    # essa parte e mantem retrocompatibilidade.
    if scenario is not None:
        dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
        if not dominios_path.exists():
            return {"name": "V8", "pass": False, "detail": "DOMINIOS.yaml ausente no alvo, nao da pra confirmar metadata.topologia."}
        try:
            dominios = yaml.safe_load(dominios_path.read_text(encoding="utf-8")) or {}
        except Exception as e:
            return {"name": "V8", "pass": False, "detail": f"DOMINIOS.yaml ilegivel: {e}"}
        topologia_alvo = (dominios.get("metadata") or {}).get("topologia")
        topologia_esperada = scenario.expected.get("TOPOLOGIA_REPOSITORIO", "unico")
        if topologia_alvo != topologia_esperada:
            return {"name": "V8", "pass": False, "detail": f"metadata.topologia divergente. DOMINIOS.yaml tem {topologia_alvo!r}, cenario esperava {topologia_esperada!r}."}

    return {"name": "V8", "pass": True, "detail": "run_file aponta para o sandbox acordado e metadata.topologia bate."}

def correr_verificadores(target_dir: Path, repo_root: Path, config_txt, run_txt,
                         pipeline_result: dict, audit_snapshot: dict, scenario):
    # Fluxo E2E de duas fases. config_txt e run_txt sao os artefatos da fase de
    # entrevista, lidos do disco. target_dir e o sandbox instanciado pela fase
    # de pipeline. pipeline_result e a saida da fase deterministica.
    return [
        V1_estrutura(target_dir, repo_root),
        V2_tokens(target_dir),
        V3_contrato(config_txt, scenario.expected, repo_root),
        V4_pipeline(pipeline_result),
        V5_perimetro(audit_snapshot),
        V6_EOL(target_dir, repo_root),
        V7_validador(target_dir),
        V8_run_file(run_txt, target_dir, scenario),
    ]
