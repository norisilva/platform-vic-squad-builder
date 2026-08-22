"""Helpers de parsing compartilhados por brd_parser.py e processo_parser.py.

Os dois parsers da persona vic-biz leem o mesmo estilo de formulario,
blocos delimitados por marcador MAIUSCULO_INICIO/MAIUSCULO_FIM contendo
pares chave: valor. Este modulo extrai a parte identica dos dois, nunca
decide regra de negocio, essa responsabilidade continua em cada parser.
"""

from __future__ import annotations

import re


def extrair_bloco_unico(texto: str, inicio: str, fim: str) -> str | None:
    padrao = re.compile(rf"^{inicio}\s*$(.*?)^{fim}\s*$", re.MULTILINE | re.DOTALL)
    m = padrao.search(texto)
    return m.group(1) if m else None


def extrair_todos_blocos(texto: str, inicio: str, fim: str) -> list:
    padrao = re.compile(rf"^{inicio}\s*$(.*?)^{fim}\s*$", re.MULTILINE | re.DOTALL)
    return [m.group(1) for m in padrao.finditer(texto)]


def remover_blocos(texto: str, inicio: str, fim: str) -> str:
    padrao = re.compile(rf"^{inicio}\s*$.*?^{fim}\s*$", re.MULTILINE | re.DOTALL)
    return padrao.sub("", texto)


def parse_chave_valor(bloco: str) -> dict:
    dados = {}
    for linha in bloco.splitlines():
        linha_util = linha.strip()
        if not linha_util or ":" not in linha_util:
            continue
        chave, valor = linha_util.split(":", 1)
        dados[chave.strip()] = valor.strip()
    return dados
