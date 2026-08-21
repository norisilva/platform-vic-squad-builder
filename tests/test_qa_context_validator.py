"""SPEC-019, testes de unidade e de contrato do validador de qa_context.json."""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from qa_context_validator import validar  # noqa: E402


def _valido():
    return {
        "squad_root": "/caminho/para/a/squad",
        "tipo_projeto": "java_backend",
        "guardrails_qa_selecionados": ["k6"],
        "contexto_infra": {"base_url": "http://localhost:8080"},
    }


def test_contexto_valido_sem_erros():
    assert validar(_valido()) == []


def test_contexto_valido_sem_contexto_infra_opcional():
    contexto = _valido()
    del contexto["contexto_infra"]
    assert validar(contexto) == []


def test_campo_obrigatorio_ausente():
    contexto = _valido()
    del contexto["tipo_projeto"]
    erros = validar(contexto)
    assert len(erros) == 1
    assert "tipo_projeto" in erros[0]


def test_tipo_projeto_invalido():
    contexto = _valido()
    contexto["tipo_projeto"] = "cobol_mainframe"
    erros = validar(contexto)
    assert any("tipo_projeto invalido" in e for e in erros)


def test_guardrails_qa_selecionados_tipo_errado():
    contexto = _valido()
    contexto["guardrails_qa_selecionados"] = "k6"  # deveria ser lista
    erros = validar(contexto)
    assert any("guardrails_qa_selecionados" in e for e in erros)


def test_contexto_infra_tipo_errado():
    contexto = _valido()
    contexto["contexto_infra"] = "nao e objeto"
    erros = validar(contexto)
    assert any("contexto_infra" in e for e in erros)


def test_campo_desconhecido_reprova():
    contexto = _valido()
    contexto["campo_nunca_visto"] = 1
    erros = validar(contexto)
    assert any("desconhecidos" in e for e in erros)


def test_raiz_nao_objeto_reprova():
    assert validar(["nao", "e", "objeto"]) == ["raiz do contexto precisa ser um objeto"]


def _script():
    return Path(__file__).resolve().parent.parent / "scripts" / "qa_context_validator.py"


def test_cli_exit_0_para_contexto_valido(tmp_path):
    context_path = tmp_path / "qa_context.json"
    context_path.write_text(json.dumps(_valido()), encoding="utf-8")
    res = subprocess.run([sys.executable, str(_script()), str(context_path)], capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    assert "[OK]" in res.stdout


def test_cli_exit_1_para_contexto_invalido(tmp_path):
    contexto = _valido()
    del contexto["squad_root"]
    context_path = tmp_path / "qa_context.json"
    context_path.write_text(json.dumps(contexto), encoding="utf-8")
    res = subprocess.run([sys.executable, str(_script()), str(context_path)], capture_output=True, text=True)
    assert res.returncode == 1


def test_cli_exit_1_para_arquivo_ausente(tmp_path):
    res = subprocess.run([sys.executable, str(_script()), str(tmp_path / "nao_existe.json")], capture_output=True, text=True)
    assert res.returncode == 1
