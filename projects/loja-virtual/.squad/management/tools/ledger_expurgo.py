"""Expurgo deterministico do LEDGER.jsonl.

Move linha fechada ou obsoleta com data anterior a uma data de corte para o
arquivo morto LEDGER_ARQUIVO.jsonl, mantendo o ledger vivo curto. A uniao
dos dois arquivos preserva a sequencia completa de ids e o validador
dedicado cobra as duas metades, o expurgo nunca vira brecha de delecao.

O corte e parametro obrigatorio, nao ha relogio ambiente. A ferramenta nao
escreve linha de registro no ledger, quem roda e o orquestrador da sessao e
o registro da operacao e uma linha de decisao gravada por ele em seguida.

Recusa operar sobre ledger invalido e desfaz a operacao inteira se a
escrita falhar no meio ou se o resultado nao validar, avisando quando a
propria restauracao precisar de socorro manual. Nunca estoura excecao,
toda anomalia vira linha FALHA e codigo de saida 1.

Uso:
    python .squad/management/tools/ledger_expurgo.py --corte 2026-08-01
    python .squad/management/tools/ledger_expurgo.py --corte 2026-08-01 --simular
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import ledger_validator

RAIZ = Path(__file__).resolve().parents[3]

STATUS_EXPURGAVEIS = {"fechado", "obsoleto"}


def _falha_expurgo(mensagem: str) -> str:
    return f"[FALHA] {ledger_validator.ARQUIVO_LEDGER}:1 {mensagem}"


def _corte_valido(corte: str) -> bool:
    if not ledger_validator.RE_DATA.match(corte):
        return False
    try:
        datetime.strptime(corte, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def _particionar(linhas: list[str], corte: str) -> tuple[list[str], list[str]]:
    """Separa as linhas do ledger vivo em mantidas e expurgaveis."""
    mantidas: list[str] = []
    movidas: list[str] = []
    for linha in linhas:
        item = json.loads(linha)
        expurgavel = (
            item.get("status") in STATUS_EXPURGAVEIS and item.get("data", "") < corte
        )
        if expurgavel:
            movidas.append(linha)
        else:
            mantidas.append(linha)
    return mantidas, movidas


def expurgar(
    raiz: Path | None = None,
    corte: str = "",
    atores: set[str] | None = None,
    simular: bool = False,
) -> tuple[list[str], int]:
    """Executa o expurgo e devolve as falhas e a quantidade de linhas movidas.

    Contrato de nunca estourar. Bug interno vira falha reportada e nenhum
    arquivo fica em estado intermediario.
    """
    base = raiz if raiz is not None else RAIZ
    try:
        return _expurgar(base, corte, atores or set(), simular)
    except Exception as erro:
        return [
            _falha_expurgo(f"erro interno do expurgo, {type(erro).__name__}, {erro}")
        ], 0


def _restaurar(
    vivo: Path, bytes_vivo: bytes, morto: Path, bytes_morto: bytes | None
) -> list[str]:
    """Devolve os dois arquivos ao snapshot. Problema vira aviso, nunca excecao."""
    problemas: list[str] = []
    try:
        if vivo.read_bytes() != bytes_vivo:
            vivo.write_bytes(bytes_vivo)
    except Exception as erro:
        problemas.append(
            _falha_expurgo(
                f"ledger vivo nao restaurado, {type(erro).__name__}, "
                "restaure manualmente da versao de HEAD"
            )
        )
    try:
        if bytes_morto is None:
            if morto.is_file():
                morto.unlink()
        elif not morto.is_file() or morto.read_bytes() != bytes_morto:
            morto.write_bytes(bytes_morto)
    except Exception as erro:
        problemas.append(
            _falha_expurgo(
                f"arquivo morto nao restaurado, {type(erro).__name__}, "
                "restaure manualmente da versao de HEAD"
            )
        )
    return problemas


def _expurgar(
    raiz: Path, corte: str, atores: set[str], simular: bool
) -> tuple[list[str], int]:
    if not _corte_valido(corte):
        return [_falha_expurgo(f"corte fora do padrao AAAA-MM-DD, {corte}")], 0

    vivo = raiz / ledger_validator.ARQUIVO_LEDGER
    morto = raiz / ledger_validator.ARQUIVO_MORTO
    if not vivo.is_file():
        return [_falha_expurgo("ledger ausente")], 0
    # Snapshot antes da validacao. A particao e a escrita operam somente
    # sobre estes bytes, e a validacao precisa ter visto exatamente eles.
    bytes_vivo = vivo.read_bytes()
    bytes_morto = morto.read_bytes() if morto.is_file() else None

    falhas_pre = ledger_validator.validar_ledger(raiz, atores)
    if falhas_pre:
        return [
            *falhas_pre,
            _falha_expurgo("expurgo recusado, corrija o ledger antes"),
        ], 0
    if vivo.read_bytes() != bytes_vivo:
        return [_falha_expurgo("ledger mudou durante a validacao, expurgo recusado")], 0

    linhas = bytes_vivo.decode("utf-8").splitlines()
    mantidas, movidas = _particionar(linhas, corte)
    if not movidas:
        return [], 0
    if simular:
        return [], len(movidas)

    # Mesma checagem de mudanca concorrente de novo, agora rente a escrita.
    # A janela entre o snapshot e aqui ja passou por validacao e particao,
    # tempo o bastante pra uma escrita concorrente acontecer e ser
    # descartada em silencio se a gente escrevesse por cima sem checar de novo.
    if vivo.read_bytes() != bytes_vivo:
        return [_falha_expurgo("ledger mudou entre a validacao e a escrita, expurgo recusado")], 0

    corpo_movidas = "".join(linha + "\n" for linha in movidas).encode("utf-8")
    try:
        morto.write_bytes((bytes_morto or b"") + corpo_movidas)
        vivo.write_bytes("".join(linha + "\n" for linha in mantidas).encode("utf-8"))
    except Exception as erro:
        problemas = _restaurar(vivo, bytes_vivo, morto, bytes_morto)
        return [
            _falha_expurgo(
                f"escrita interrompida, {type(erro).__name__}, "
                "expurgo desfeito por inteiro"
            ),
            *problemas,
        ], 0

    falhas_pos = ledger_validator.validar_ledger(raiz, atores)
    if falhas_pos:
        problemas = _restaurar(vivo, bytes_vivo, morto, bytes_morto)
        return [
            *falhas_pos,
            _falha_expurgo("resultado nao validou, expurgo desfeito por inteiro"),
            *problemas,
        ], 0
    return [], len(movidas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Expurgo deterministico do ledger")
    parser.add_argument(
        "--corte",
        required=True,
        help="data AAAA-MM-DD, move linha fechada ou obsoleta anterior a ela",
    )
    parser.add_argument(
        "--simular",
        action="store_true",
        help="conta o que seria movido sem escrever nada",
    )
    argumentos = parser.parse_args(argv)
    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")
    atores, aviso = ledger_validator.carregar_atores(RAIZ)
    if aviso:
        print(_falha_expurgo(f"expurgo recusado, roster indisponivel, {aviso}"))
        return 1
    falhas, movidas = expurgar(RAIZ, argumentos.corte, atores, argumentos.simular)
    if falhas:
        for linha in falhas:
            print(linha)
        return 1
    if movidas == 0:
        print(f"[OK] nada a expurgar antes de {argumentos.corte}")
    elif argumentos.simular:
        print(f"[OK] simulacao, {movidas} linhas seriam movidas para o arquivo morto")
    else:
        print(f"[OK] {movidas} linhas movidas para o arquivo morto")
    return 0


if __name__ == "__main__":
    sys.exit(main())
