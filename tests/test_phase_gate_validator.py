"""SPEC-022, testes do validador de catracas de fase."""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import phase_gate_validator as pgv  # noqa: E402


def test_status_da_spec_le_status_real():
    assert pgv.status_da_spec("SPEC-001") == "corrigido"


def test_status_da_spec_spec_inexistente_retorna_none():
    assert pgv.status_da_spec("SPEC-999") is None


def test_checar_gate_todas_specs_corrigidas_sem_problema():
    gate = pgv.checar_gate("teste", ["SPEC-001"], [])
    assert gate["aberta"] is True
    assert gate["problemas"] == []


def test_checar_gate_spec_pendente_bloqueia():
    # SPEC-999 nao existe, status_da_spec devolve None, nunca bate com
    # nenhum status aceito, mesmo efeito de uma SPEC pendente sem
    # depender do status mutavel de uma SPEC real que pode fechar depois.
    gate = pgv.checar_gate("teste", ["SPEC-999"], [])
    assert gate["aberta"] is False
    assert "SPEC-999" in gate["problemas"][0]


def test_checar_gate_aceita_prefixo_de_status_com_texto_extra():
    # SPEC-007 tem status "risco aceito, nao corrigido por decisao..."
    gate = pgv.checar_gate("teste", ["SPEC-007"], [], status_aceitos=("risco aceito",))
    assert gate["aberta"] is True


def test_checar_gate_artefato_ausente_bloqueia():
    gate = pgv.checar_gate("teste", [], ["arquivo/que/nao/existe.txt"])
    assert gate["aberta"] is False
    assert "artefato ausente" in gate["problemas"][0]


def test_checar_gate_artefato_existente_nao_bloqueia():
    gate = pgv.checar_gate("teste", [], ["scripts/squad_builder.py"])
    assert gate["aberta"] is True


def test_sem_referencia_viva_a_squad_operador_ignora_arquivos_de_meta_checagem():
    # Os quatro arquivos permitidos mencionam squad-operador de proposito,
    # sentido historico ou de meta-checagem, o check nao pode se
    # autodenunciar nem denunciar a doc que explica a aposentadoria.
    ok, motivo = pgv.sem_referencia_viva_a_squad_operador()
    assert ok is True, motivo


def test_fase_1_para_2_nao_bloqueia_por_squad_operador():
    gate = pgv.checar_gate(
        "Fase 1 -> Fase 2 isolada",
        [],
        [],
        checks_extra=[("check", pgv.sem_referencia_viva_a_squad_operador)],
    )
    assert gate["aberta"] is True


def test_cli_roda_e_reporta_catracas():
    repo_root = Path(__file__).resolve().parent.parent
    script = repo_root / "scripts" / "phase_gate_validator.py"
    res = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert res.returncode in (0, 1)
    assert "Fase 0 -> Fase 1" in res.stdout
    assert "Fase 3 -> Fase 4" in res.stdout
