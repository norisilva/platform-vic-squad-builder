"""SPEC-018.

Cobre o parser novo contra o catalogo real do template, nao um fixture
inventado, o mesmo arquivo que sai copiado para toda squad instanciada.
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from qa_guardrails_catalog import parse_catalogo_qa, validar_catalogo  # noqa: E402


def _catalogo_path():
    return Path(__file__).resolve().parent.parent / "template" / ".squad" / "qa" / "CATALOGO_GUARDRAILS_QA.yaml"


def test_parse_catalogo_qa_le_os_dois_guardrails_do_template():
    guardrails = parse_catalogo_qa(_catalogo_path())
    assert len(guardrails) == 2

    k6 = next(g for g in guardrails if g["id"] == "k6_load_test")
    assert k6["skill"] == "guardrails-qa-k6"
    assert k6["severidade_falha"] == "bloqueante"
    assert k6["tipo_projeto_aplicavel"] == ["java_backend", "python_backend", "node_backend"]
    assert "status" not in k6

    playwright = next(g for g in guardrails if g["id"] == "playwright_e2e")
    assert playwright["status"] == "catalogo_apenas"
    assert playwright["tipo_projeto_aplicavel"] == ["frontend", "fullstack"]


def test_catalogo_do_template_e_valido():
    guardrails = parse_catalogo_qa(_catalogo_path())
    assert validar_catalogo(guardrails) == []


def test_validar_catalogo_detecta_campo_obrigatorio_ausente():
    erros = validar_catalogo([{"id": "x", "nome": "X"}])
    assert len(erros) == 1
    assert "x" in erros[0]


def test_validar_catalogo_detecta_id_duplicado():
    item = {
        "id": "dup", "nome": "Dup", "skill": "guardrails-qa-dup",
        "escopo": "x", "severidade_falha": "alto", "tipo_projeto_aplicavel": ["java_backend"],
    }
    erros = validar_catalogo([dict(item), dict(item)])
    assert any("duplicado" in e for e in erros)


def test_cli_valida_catalogo_do_template_com_exit_0():
    repo_root = Path(__file__).resolve().parent.parent
    script = repo_root / "scripts" / "qa_guardrails_catalog.py"
    res = subprocess.run([sys.executable, str(script), str(_catalogo_path())], capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    assert "[OK]" in res.stdout
