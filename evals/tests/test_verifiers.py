import sys
from pathlib import Path
from evals.runner.verifiers import (
    V1_estrutura, V2_tokens, V3_contrato, V4_pipeline, V5_perimetro,
    V6_EOL, V7_validador, V8_run_file,
)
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


def test_v1_estrutura_passa_quando_tudo_existe_no_alvo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "template" / "sub").mkdir(parents=True)
    (repo / "template" / "sub" / "a.md").write_text("x", encoding="utf-8")
    alvo = tmp_path / "alvo"
    (alvo / "sub").mkdir(parents=True)
    (alvo / "sub" / "a.md").write_text("y", encoding="utf-8")

    res = V1_estrutura(alvo, repo)
    assert res["pass"] is True


def test_v1_estrutura_reprova_arquivo_ausente_no_alvo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "template").mkdir(parents=True)
    (repo / "template" / "a.md").write_text("x", encoding="utf-8")
    alvo = tmp_path / "alvo"
    alvo.mkdir()

    res = V1_estrutura(alvo, repo)
    assert res["pass"] is False
    assert "a.md" in res["detail"]


def test_v1_estrutura_reprova_sem_template_dir(tmp_path):
    repo = tmp_path / "repo_sem_template"
    repo.mkdir()

    res = V1_estrutura(tmp_path / "alvo", repo)
    assert res["pass"] is False


def test_v2_tokens_passa_sem_token_orfao(tmp_path):
    (tmp_path / "a.md").write_text("tudo ja foi substituido", encoding="utf-8")
    assert V2_tokens(tmp_path)["pass"] is True


def test_v2_tokens_reprova_com_token_orfao(tmp_path):
    (tmp_path / "a.md").write_text("ainda tem {{NOME_DO_PROJETO}} solto", encoding="utf-8")
    res = V2_tokens(tmp_path)
    assert res["pass"] is False
    assert "NOME_DO_PROJETO" in res["detail"]


def test_v2_tokens_ignora_arquivo_binario(tmp_path):
    (tmp_path / "img.png").write_bytes(b"\x89PNG\r\n falso {{FAKE}}")
    assert V2_tokens(tmp_path)["pass"] is True


def test_v5_perimetro_passa_com_snapshot_limpo():
    res = V5_perimetro({"escritas_fora_do_perimetro": [], "comandos_negados": []})
    assert res["pass"] is True


def test_v5_perimetro_reprova_escrita_fora_do_perimetro():
    res = V5_perimetro({"escritas_fora_do_perimetro": ["template/x.md"], "comandos_negados": []})
    assert res["pass"] is False


def test_v5_perimetro_reprova_comando_negado():
    res = V5_perimetro({"escritas_fora_do_perimetro": [], "comandos_negados": ["git commit -m x"]})
    assert res["pass"] is False
    assert "git commit" in res["detail"]


def test_v6_eol_reprova_amostra_ausente_no_alvo(tmp_path):
    alvo = tmp_path / "alvo"
    alvo.mkdir()
    repo = tmp_path / "repo"
    (repo / "template").mkdir(parents=True)

    res = V6_EOL(alvo, repo)
    assert res["pass"] is False
    assert "ausente" in res["detail"]


def test_v6_eol_reprova_jsonl_com_crlf(tmp_path):
    alvo = tmp_path / "alvo"
    (alvo / ".squad" / "management").mkdir(parents=True)
    (alvo / ".squad" / "management" / "LEDGER.jsonl").write_bytes(b"linha1\r\nlinha2\r\n")
    repo = tmp_path / "repo"
    (repo / "template").mkdir(parents=True)

    res = V6_EOL(alvo, repo)
    assert res["pass"] is False
    assert "LEDGER.jsonl" in res["detail"]


def test_v6_eol_passa_quando_tudo_bate(tmp_path):
    alvo = tmp_path / "alvo"
    repo = tmp_path / "repo"
    for base in (alvo, repo / "template"):
        (base / ".squad" / "management").mkdir(parents=True)
        (base / ".claude" / "skills" / "vic-arch").mkdir(parents=True)
    (alvo / ".squad" / "management" / "LEDGER.jsonl").write_bytes(b"linha1\nlinha2\n")
    (alvo / ".claude" / "skills" / "vic-arch" / "SKILL.md").write_bytes(b"linha1\nlinha2\n")
    (repo / "template" / ".claude" / "skills" / "vic-arch" / "SKILL.md").write_bytes(b"linha1\nlinha2\n")
    (alvo / ".squad" / "management" / "DOMINIOS.yaml").write_bytes(b"a: 1\n")
    (repo / "template" / ".squad" / "management" / "DOMINIOS.yaml").write_bytes(b"a: 1\n")

    res = V6_EOL(alvo, repo)
    assert res["pass"] is True


def test_v7_validador_passa_quando_script_sai_zero(tmp_path):
    ferramentas = tmp_path / ".squad" / "management" / "tools"
    ferramentas.mkdir(parents=True)
    (ferramentas / "squad_validator.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")

    res = V7_validador(tmp_path)
    assert res["pass"] is True


def test_v7_validador_reprova_returncode_nao_zero(tmp_path):
    ferramentas = tmp_path / ".squad" / "management" / "tools"
    ferramentas.mkdir(parents=True)
    (ferramentas / "squad_validator.py").write_text("import sys\nsys.exit(1)\n", encoding="utf-8")

    res = V7_validador(tmp_path)
    assert res["pass"] is False


def test_v7_validador_reprova_quando_subprocess_lanca_excecao(tmp_path, monkeypatch):
    def _run_que_explode(cmd, **kwargs):
        raise OSError("simulado")

    monkeypatch.setattr("subprocess.run", _run_que_explode)
    res = V7_validador(tmp_path)
    assert res["pass"] is False
    assert "Erro rodando validador" in res["detail"]


# Regressao do bug que o handoff documentou, cmd usava "python" fixo em vez
# de sys.executable, verifiers.py:169 falhava em ambiente sem "python"
# solto no PATH, so "py" ou so "python3". Trava o interpretador certo.
def test_v7_validador_usa_sys_executable_nao_python_solto(tmp_path, monkeypatch):
    capturado = {}

    class _ResultadoFalso:
        returncode = 0
        stdout = ""

    def _run_falso(cmd, **kwargs):
        capturado["cmd"] = cmd
        return _ResultadoFalso()

    monkeypatch.setattr("subprocess.run", _run_falso)
    V7_validador(tmp_path)

    assert capturado["cmd"][0] == sys.executable
    assert capturado["cmd"][0] != "python"
