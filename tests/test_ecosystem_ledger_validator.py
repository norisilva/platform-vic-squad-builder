"""SPEC-021, testes de unidade e de contrato do validador do ledger do ecossistema."""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from ecosystem_ledger_validator import parse_ledger, validar  # noqa: E402


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _specs_dir():
    return _repo_root() / "specifications"


def test_ledger_real_do_repositorio_e_valido():
    texto = (_repo_root() / "ECOSYSTEM_LEDGER.md").read_text(encoding="utf-8")
    entradas = parse_ledger(texto)
    assert len(entradas) > 0
    assert validar(entradas, _specs_dir()) == []


def test_parse_ignora_prosa_fora_do_formato_de_linha():
    texto = "# Titulo\n\nProsa qualquer sem data no comeco.\n2026-08-18 | TIPO | ent | - | desc\n"
    entradas = parse_ledger(texto)
    assert len(entradas) == 1
    assert entradas[0]["tipo"] == "TIPO"


def test_linha_com_campos_faltando_gera_erro_de_parse():
    texto = "2026-08-18 | TIPO | so tres campos\n"
    entradas = parse_ledger(texto)
    assert "_erro" in entradas[0]
    erros = validar(entradas, _specs_dir())
    assert len(erros) == 1
    assert "5 campos" in erros[0]


def test_linha_valida_sem_erros():
    texto = "2026-08-18 | SPEC_CORRIGIDA | SPEC-001 | - | Descricao valida\n"
    entradas = parse_ledger(texto)
    assert validar(entradas, _specs_dir()) == []


def test_referencia_a_spec_inexistente_reprova():
    texto = "2026-08-18 | SPEC_CORRIGIDA | SPEC-999 | - | Descricao\n"
    entradas = parse_ledger(texto)
    erros = validar(entradas, _specs_dir())
    assert len(erros) == 1
    assert "SPEC-999" in erros[0]


def test_referencia_a_spec_inexistente_na_coluna_spec_ref_reprova():
    texto = "2026-08-18 | AGENTE_CRIADO | squad-x | SPEC-998 | Descricao\n"
    entradas = parse_ledger(texto)
    erros = validar(entradas, _specs_dir())
    assert any("SPEC-998" in e for e in erros)


def test_data_invalida_reprova():
    texto = "18-08-2026 | TIPO | ent | - | desc\n"
    entradas = parse_ledger(texto)
    # data em formato errado nao bate com RE_LINHA_LEDGER, entao a linha
    # nem entra como entrada de ledger, comportamento correto, formato
    # estrito AAAA-MM-DD e o unico reconhecido.
    assert entradas == []


def _script():
    return _repo_root() / "scripts" / "ecosystem_ledger_validator.py"


def test_cli_exit_0_para_ledger_real():
    ledger_path = _repo_root() / "ECOSYSTEM_LEDGER.md"
    res = subprocess.run([sys.executable, str(_script()), str(ledger_path)], capture_output=True, text=True)
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    assert "[OK]" in res.stdout


def test_cli_exit_1_para_ledger_com_referencia_invalida(tmp_path):
    ledger_path = tmp_path / "ECOSYSTEM_LEDGER.md"
    ledger_path.write_text("2026-08-18 | SPEC_CORRIGIDA | SPEC-999 | - | Descricao\n", encoding="utf-8")
    res = subprocess.run([sys.executable, str(_script()), str(ledger_path)], capture_output=True, text=True)
    assert res.returncode == 1


def test_cli_exit_1_para_ledger_ausente(tmp_path):
    res = subprocess.run([sys.executable, str(_script()), str(tmp_path / "nao_existe.md")], capture_output=True, text=True)
    assert res.returncode == 1
