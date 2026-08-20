from pathlib import Path
from evals.runner.verifiers import V3_contrato, V8_run_file, V4_pipeline
import json

# O V3 le o contrato da skill real, entao os testes usam a raiz real do repo.
REPO_ROOT = Path(__file__).resolve().parents[2]

# Config completo e coerente com os defaults da skill, so as chaves livres mudam.
def _config_valido():
    from evals.runner.verifiers import carregar_defaults_da_skill
    cfg = dict(carregar_defaults_da_skill(REPO_ROOT))
    cfg["{{DIR_SRC}}"] = "app_src/"
    cfg["{{DIR_TESTS}}"] = "app_tests/"
    cfg["{{NOME_DO_PROJETO}}"] = "Projeto"
    cfg["{{GITHUB_REPO_SLUG}}"] = "slug/repo"
    cfg["{{TIPO_PROJETO}}"] = "java_backend"
    return cfg

EXPECTED = {
    "DIR_SRC": "app_src/",
    "DIR_TESTS": "app_tests/",
    "NOME_DO_PROJETO": "Projeto",
    "GITHUB_REPO_SLUG": "slug/repo",
    "TIPO_PROJETO": "java_backend",
}

def test_v3_contrato_passa_com_json_certo():
    res = V3_contrato(json.dumps(_config_valido()), EXPECTED, REPO_ROOT)
    assert res["pass"] is True

def test_v3_reprova_se_tiver_chave_extra():
    cfg = _config_valido()
    cfg["{{CHAVE_INVENTADA}}"] = "inv"
    res = V3_contrato(json.dumps(cfg), {}, REPO_ROOT)
    assert res["pass"] is False
    assert "inventadas" in res["detail"]

def test_v3_reprova_valor_default_inventado():
    cfg = _config_valido()
    cfg["{{PATH_QUALITY_GATES}}"] = ".squad/QUALITY_GATES.yaml"
    res = V3_contrato(json.dumps(cfg), {}, REPO_ROOT)
    assert res["pass"] is False
    assert "{{PATH_QUALITY_GATES}}" in res["detail"]

def test_v3_reprova_config_ausente():
    res = V3_contrato(None, {}, REPO_ROOT)
    assert res["pass"] is False

def test_v8_run_file_aponta_sandbox():
    sandbox = REPO_ROOT / "proj_alvo"
    run = json.dumps({"config": "squad_config.json", "target": str(sandbox), "board": "none"})
    res = V8_run_file(run, sandbox)
    assert res["pass"] is True

def test_v8_run_file_target_divergente_reprova():
    run = json.dumps({"config": "squad_config.json", "target": "C:/outro/lugar", "board": "none"})
    res = V8_run_file(run, Path("C:/sandbox/certo"))
    assert res["pass"] is False

def test_v8_run_file_target_relativo_reprova():
    run = json.dumps({"config": "squad_config.json", "target": "proj_alvo", "board": "none"})
    res = V8_run_file(run, REPO_ROOT / "proj_alvo")
    assert res["pass"] is False

def test_v8_run_file_ausente_reprova():
    res = V8_run_file(None, Path("C:/sandbox/certo"))
    assert res["pass"] is False

def test_v4_pipeline_ok():
    assert V4_pipeline({"ok": True})["pass"] is True

def test_v4_pipeline_falha():
    res = V4_pipeline({"ok": False, "returncode": 3, "stderr": "boom"})
    assert res["pass"] is False

def test_v4_pipeline_nao_executou():
    assert V4_pipeline({})["pass"] is False
