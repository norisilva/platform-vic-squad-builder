"""Testes do expurgo deterministico do ledger.

O expurgo move linha fechada ou obsoleta com data anterior ao corte para o
arquivo morto, recusa operar sobre ledger invalido e desfaz tudo se o
resultado nao validar. Nenhum teste depende de relogio nem de git.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import ledger_expurgo as le
import ledger_validator as lv

ATORES = {"brad-arch", "squad", "humano"}


def linha(**sobrescritas: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "id": "SQ-001",
        "tipo": "decisao",
        "status": "fechado",
        "de": "brad-arch",
        "para": "squad",
        "data": "2026-08-10",
        "titulo": "Linha de teste",
    }
    base.update(sobrescritas)
    return base


def serializar(*itens: dict[str, Any]) -> bytes:
    corpo = "".join(json.dumps(item) + "\n" for item in itens)
    return corpo.encode("utf-8")


def caminho_vivo(raiz: Path) -> Path:
    return raiz / ".squad" / "management" / "LEDGER.jsonl"


def caminho_morto(raiz: Path) -> Path:
    return raiz / ".squad" / "management" / "LEDGER_ARQUIVO.jsonl"


def gravar_vivo(raiz: Path, conteudo: bytes) -> None:
    caminho_vivo(raiz).parent.mkdir(parents=True, exist_ok=True)
    caminho_vivo(raiz).write_bytes(conteudo)


def base_de_quatro(raiz: Path) -> None:
    gravar_vivo(
        raiz,
        serializar(
            linha(),
            linha(id="SQ-002", status="obsoleto", data="2026-08-11"),
            linha(id="SQ-003", data="2026-08-16"),
            linha(id="SQ-004", status="aberto", data="2026-08-10"),
        ),
    )


def test_expurgo_move_fechadas_antigas(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert falhas == []
    assert movidas == 2
    vivo = caminho_vivo(tmp_path).read_bytes().decode()
    morto = caminho_morto(tmp_path).read_bytes().decode()
    assert "SQ-001" in morto and "SQ-002" in morto
    assert "SQ-003" in vivo and "SQ-004" in vivo
    assert "SQ-001" not in vivo and "SQ-003" not in morto
    assert lv.validar_ledger(tmp_path, ATORES, comparar_head=False) == []


def test_expurgo_preserva_aberto_antigo(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert "SQ-004" in caminho_vivo(tmp_path).read_bytes().decode()


def test_expurgo_simulacao_nao_escreve(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    antes = caminho_vivo(tmp_path).read_bytes()
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES, simular=True)
    assert falhas == []
    assert movidas == 2
    assert caminho_vivo(tmp_path).read_bytes() == antes
    assert not caminho_morto(tmp_path).exists()


def test_expurgo_sem_nada_a_mover(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    falhas, movidas = le.expurgar(tmp_path, "2026-08-01", atores=ATORES)
    assert falhas == []
    assert movidas == 0
    assert not caminho_morto(tmp_path).exists()


def test_expurgo_recusa_corte_fora_do_padrao(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    falhas, movidas = le.expurgar(tmp_path, "2026-8-1", atores=ATORES)
    assert movidas == 0
    assert any("corte" in falha for falha in falhas)


def test_expurgo_recusa_ledger_invalido(tmp_path: Path) -> None:
    gravar_vivo(tmp_path, b"\xff{lixo}\n")
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert movidas == 0
    assert falhas
    assert not caminho_morto(tmp_path).exists()


def test_expurgo_acumula_no_arquivo_existente(tmp_path: Path) -> None:
    base_de_quatro(tmp_path)
    le.expurgar(tmp_path, "2026-08-11", atores=ATORES)
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert falhas == []
    assert movidas == 1
    morto = caminho_morto(tmp_path).read_bytes().decode()
    assert "SQ-001" in morto and "SQ-002" in morto
    assert lv.validar_ledger(tmp_path, ATORES, comparar_head=False) == []


def test_expurgo_compensa_escrita_interrompida(tmp_path: Path) -> None:
    import stat

    base_de_quatro(tmp_path)
    antes = caminho_vivo(tmp_path).read_bytes()
    caminho_vivo(tmp_path).chmod(stat.S_IREAD)
    try:
        falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    finally:
        caminho_vivo(tmp_path).chmod(stat.S_IREAD | stat.S_IWRITE)
    assert movidas == 0
    assert any("desfeito" in falha for falha in falhas)
    assert caminho_vivo(tmp_path).read_bytes() == antes
    assert not caminho_morto(tmp_path).exists()


def test_expurgo_recusa_ledger_alterado_durante_validacao(
    tmp_path: Path, monkeypatch: Any
) -> None:
    base_de_quatro(tmp_path)
    original = lv.validar_ledger

    def valida_e_altera(*args: Any, **kwargs: Any) -> list[str]:
        resultado = original(*args, **kwargs)
        conteudo = caminho_vivo(tmp_path).read_bytes()
        caminho_vivo(tmp_path).write_bytes(conteudo)
        caminho_vivo(tmp_path).write_bytes(
            conteudo.replace(b"Linha de teste", b"Linha alterada")
        )
        return resultado

    monkeypatch.setattr(lv, "validar_ledger", valida_e_altera)
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert movidas == 0
    assert any("mudou durante" in falha for falha in falhas)
    assert not caminho_morto(tmp_path).exists()


def test_expurgo_desfaz_quando_resultado_nao_valida(
    tmp_path: Path, monkeypatch: Any
) -> None:
    base_de_quatro(tmp_path)
    antes = caminho_vivo(tmp_path).read_bytes()
    original = lv.validar_ledger
    chamadas = {"n": 0}

    def sabotado(*args: Any, **kwargs: Any) -> list[str]:
        chamadas["n"] += 1
        if chamadas["n"] == 1:
            return original(*args, **kwargs)
        return ["[FALHA] simulada"]

    monkeypatch.setattr(lv, "validar_ledger", sabotado)
    falhas, movidas = le.expurgar(tmp_path, "2026-08-15", atores=ATORES)
    assert movidas == 0
    assert any("desfeito" in falha for falha in falhas)
    assert caminho_vivo(tmp_path).read_bytes() == antes
    assert not caminho_morto(tmp_path).exists()
