"""Leitura crua de DOMINIOS.yaml com diagnostico, compartilhada entre
squad_validator.py, ledger_validator.py e staging_guard.py.

Os tres precisavam do mesmo prefixo, arquivo existe, pyyaml instalado,
UTF-8 valido, YAML bem formado, raiz e um mapa, so a partir dai cada um
decide o que fazer com o dict, personas viram roster de atores em
ledger_validator, entradas de dominio viram regras de prefixo em
staging_guard, o dict inteiro alimenta checagens variadas em
squad_validator. Este modulo para no diagnostico comum, nunca decide
regra de negocio especifica de nenhum dos tres.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any


def carregar_dominios_yaml(raiz: Path) -> tuple[dict[str, Any] | None, str | None]:
    """Le .squad/management/DOMINIOS.yaml e devolve (dados, erro)."""
    arquivo = raiz / ".squad" / "management" / "DOMINIOS.yaml"
    if not arquivo.is_file():
        return None, "mapa de dominios ausente em .squad/management/DOMINIOS.yaml"
    try:
        import yaml
    except ImportError:
        return None, "pyyaml ausente, instale requirements-dev.txt"
    try:
        dados = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as erro:
        return None, f"DOMINIOS.yaml ilegivel, {erro}"
    except yaml.YAMLError as erro:
        return None, f"YAML invalido, {erro}"
    if not isinstance(dados, dict):
        return None, "raiz do DOMINIOS.yaml nao e um mapa"
    return dados, None
