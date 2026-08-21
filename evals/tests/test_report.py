import json

from evals.runner.report import gerar_relatorios


def _escrever_run(pasta, modelo, cenario, verdicts, xfail=None, juiz=None, threshold=0.9):
    pasta.mkdir(parents=True, exist_ok=True)
    dados = {
        "modelo": modelo,
        "cenario": cenario,
        "verdicts": verdicts,
        "xfail_verifiers": xfail or [],
        "threshold": threshold,
    }
    if juiz is not None:
        dados["juiz"] = juiz
    (pasta / "run_result.json").write_text(json.dumps(dados), encoding="utf-8")


def test_sem_nenhum_run_valido_retorna_1(tmp_path):
    assert gerar_relatorios(tmp_path) == 1


# Regressao, except generico descartava run_result.json corrompido em
# silencio, report.py:46-50 hoje loga aviso no stderr e segue o relatorio
# com os runs que conseguiu ler.
def test_run_result_corrompido_e_ignorado_com_aviso_no_stderr(tmp_path, capsys):
    boa = tmp_path / "haiku" / "cenario_a" / "run1"
    _escrever_run(boa, "haiku", "cenario_a", [{"name": "V1", "pass": True, "detail": "ok"}])

    corrompida = tmp_path / "haiku" / "cenario_a" / "run2"
    corrompida.mkdir(parents=True, exist_ok=True)
    (corrompida / "run_result.json").write_text("{isto nao fecha json", encoding="utf-8")

    codigo = gerar_relatorios(tmp_path)

    capturado = capsys.readouterr()
    assert "corrompido" in capturado.err
    assert (tmp_path / "REPORT.md").exists()
    assert codigo in (0, 1)


def test_xfail_verifier_nao_entra_no_denominador(tmp_path):
    pasta = tmp_path / "haiku" / "cenario_a" / "run1"
    _escrever_run(pasta, "haiku", "cenario_a",
                  [{"name": "V7", "pass": False, "detail": "falhou"}],
                  xfail=["V7"])

    gerar_relatorios(tmp_path)

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert "V7" not in summary["criterio"]["haiku"]["pass"]


# Regressao, veredito _erro_juiz de infraestrutura nao pode contaminar a
# taxa de aprovacao, report.py:100-101 exclui do denominador.
def test_veredito_de_juiz_inconclusivo_nao_entra_no_denominador(tmp_path):
    pasta = tmp_path / "haiku" / "cenario_a" / "run1"
    _escrever_run(pasta, "haiku", "cenario_a",
                  [{"name": "V1", "pass": True, "detail": "ok"}],
                  juiz={"_erro_juiz": "RuntimeError: rate limit simulado"})

    gerar_relatorios(tmp_path)

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert "J1" not in summary["criterio"]["haiku"]["pass"]


def test_veredito_de_juiz_valido_entra_no_denominador(tmp_path):
    pasta = tmp_path / "haiku" / "cenario_a" / "run1"
    _escrever_run(pasta, "haiku", "cenario_a",
                  [{"name": "V1", "pass": True, "detail": "ok"}],
                  juiz={"J1": {"pass": True, "justificativa": "ok"}})

    gerar_relatorios(tmp_path)

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["criterio"]["haiku"]["pass"]["J1"] == {"pass": 1, "eligible": 1}


def test_pass_rate_por_cenario_conta_certo(tmp_path):
    base = tmp_path / "haiku" / "cenario_a"
    _escrever_run(base / "run1", "haiku", "cenario_a", [{"name": "V1", "pass": True, "detail": "ok"}])
    _escrever_run(base / "run2", "haiku", "cenario_a", [{"name": "V1", "pass": False, "detail": "falhou"}])

    gerar_relatorios(tmp_path)

    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    dados = summary["cenario"]["haiku"]["cenario_a"]
    assert dados["runs"] == 2
    assert dados["pass"] == 1
