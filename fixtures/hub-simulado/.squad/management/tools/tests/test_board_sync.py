"""BUG-002. board_sync.py deve engolir o erro cru de GraphQL do gh quando
o repositorio remoto informado ainda nao existe no GitHub, e sair com
mensagem amigavel em vez de vazar stack trace/GraphQL pro usuario final."""

from __future__ import annotations

import subprocess

import pytest

import board_sync


def _erro_repo_inexistente(cmd):
    return subprocess.CalledProcessError(
        returncode=1,
        cmd=cmd,
        output="",
        stderr=(
            "GraphQL: Could not resolve to a Repository with the name "
            "'norisilva/vendas'. (repository)"
        ),
    )


def test_create_github_issue_aborta_gracioso_quando_repo_nao_existe(monkeypatch, capsys):
    def fake_run(cmd, **kwargs):
        raise _erro_repo_inexistente(cmd)

    monkeypatch.setattr(board_sync.subprocess, "run", fake_run)

    with pytest.raises(SystemExit) as excinfo:
        board_sync.create_github_issue(
            titulo="[P1] Card de teste",
            descricao="descricao",
            persona="Unassigned",
            repo="norisilva/vendas",
            dry_run=False,
        )

    assert excinfo.value.code == 6
    saida = capsys.readouterr()
    mensagem = saida.err
    assert "norisilva/vendas" in mensagem
    assert "nao foi encontrado no GitHub" in mensagem
    # o erro cru de GraphQL nunca deve vazar pro usuario final
    assert "GraphQL" not in mensagem
    assert "Could not resolve" not in mensagem


def test_abortar_se_repo_inexistente_ignora_outros_erros():
    # Erro de gh que nao tem nada a ver com repo inexistente, ex.: rate
    # limit, nao deve ser interceptado por essa funcao especifica.
    board_sync.abortar_se_repo_inexistente("API rate limit exceeded", "norisilva/vendas")
