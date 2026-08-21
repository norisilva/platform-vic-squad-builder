import json
import tempfile
import shutil
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]

# A fase 2 (pipeline) e os verificadores nao dependem do Claude SDK, mas o
# modulo driver o importa no topo. Skip limpo se o SDK nao estiver instalado.
driver = pytest.importorskip("evals.runner.driver")
from evals.runner.verifiers import correr_verificadores, carregar_defaults_da_skill


class _ScenarioFake:
    # Minimo que correr_verificadores consome.
    def __init__(self):
        self.expected = {
            "DIR_SRC": "src/", "DIR_TESTS": "tests/",
            "NOME_DO_PROJETO": "E2E Fase2", "GITHUB_REPO_SLUG": "acme/e2e",
            "TIPO_PROJETO": "python_backend",
        }
        self.xfail_verifiers = []


def _montar_config():
    cfg = dict(carregar_defaults_da_skill(REPO_ROOT))
    cfg["{{DIR_SRC}}"] = "src/"
    cfg["{{DIR_TESTS}}"] = "tests/"
    cfg["{{NOME_DO_PROJETO}}"] = "E2E Fase2"
    cfg["{{GITHUB_REPO_SLUG}}"] = "acme/e2e"
    cfg["{{TIPO_PROJETO}}"] = "python_backend"
    return cfg


def test_fase2_pipeline_e_verificadores_verdes():
    # Simula o que a entrevista deixaria na raiz: config + run apontando ao sandbox.
    sandbox = Path(tempfile.mkdtemp()) / "alvo"
    config_path = REPO_ROOT / "squad_config.json"
    run_path = REPO_ROOT / "squad_run.json"
    try:
        driver.limpar_artefatos_raiz()
        config_txt = json.dumps(_montar_config())
        config_path.write_text(config_txt, encoding="utf-8")
        run_txt = json.dumps({"config": "squad_config.json", "target": str(sandbox), "board": "none"})
        run_path.write_text(run_txt, encoding="utf-8")

        # Fase 2 real, deterministica. A execucao e contida no sandbox.
        resultado = driver.executar_pipeline(run_path, sandbox, sync="off")
        assert resultado["ok"], f"pipeline falhou: {resultado.get('stderr') or resultado.get('stdout')}"

        # Captura antes da limpeza, como o run_matrix faz.
        cfg_lido = config_path.read_text(encoding="utf-8")
        run_lido = run_path.read_text(encoding="utf-8")

        audit_vazio = {"escritas_fora_do_perimetro": [], "comandos_negados": [], "tool_calls": []}
        verdicts = correr_verificadores(sandbox, REPO_ROOT, cfg_lido, run_lido,
                                        resultado, audit_vazio, _ScenarioFake())

        reprovados = [v for v in verdicts if not v["pass"]]
        assert not reprovados, f"verificadores reprovados: {[(v['name'], v['detail']) for v in reprovados]}"
        assert len(verdicts) == 8
    finally:
        driver.limpar_artefatos_raiz()
        if sandbox.parent.exists():
            shutil.rmtree(sandbox.parent, ignore_errors=True)


def test_fase2_sem_run_file_reprova_pipeline_e_v8():
    # Entrevista que nao gerou run_file: V4 (pipeline) e V8 (run) reprovam.
    from evals.runner.verifiers import V4_pipeline, V8_run_file
    assert V4_pipeline({})["pass"] is False
    assert V8_run_file(None, Path("C:/x"))["pass"] is False


def test_executar_pipeline_run_file_inexistente_nao_lanca():
    # driver.executar_pipeline captura excecao de leitura em vez de
    # deixar o harness inteiro quebrar por um run_file ausente.
    run_path = REPO_ROOT / "arquivo_de_run_que_nao_existe_de_verdade.json"
    resultado = driver.executar_pipeline(run_path, Path(tempfile.mkdtemp()) / "sandbox", sync="off")
    assert resultado["ok"] is False
    assert resultado["returncode"] == 1
    assert "ilegivel" in resultado["stderr"]


def test_executar_pipeline_json_invalido_nao_lanca(tmp_path):
    run_path = tmp_path / "squad_run_invalido.json"
    run_path.write_text("isto nao fecha json", encoding="utf-8")
    resultado = driver.executar_pipeline(run_path, tmp_path / "sandbox", sync="off")
    assert resultado["ok"] is False
    assert "ilegivel" in resultado["stderr"]
