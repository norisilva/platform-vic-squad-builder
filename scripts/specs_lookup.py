"""Busca de SPEC que enxerga specifications/ e specifications/historico/, SPEC-029.

Depois do expurgo, uma SPEC corrigida ha muito tempo ou muito atras na
fila pode ter sido movida pra specifications/historico/. Quem so precisa
confirmar que ela existe e qual o status dela, phase_gate_validator.py e
ecosystem_ledger_validator.py por exemplo, usa este modulo em vez de
assumir que toda SPEC mora sempre em specifications/ direto. Nenhum dos
dois le o texto inteiro da SPEC, so frontmatter, entao olhar tambem no
historico nao reintroduz o custo de contexto que o expurgo existe pra
evitar.
"""

import re
from pathlib import Path


def _id_do_nome(caminho: Path) -> str:
    partes = caminho.stem.split("-")
    return f"{partes[0]}-{partes[1]}"


def encontrar_spec(specs_dir: Path, spec_id: str) -> Path | None:
    """Acha o arquivo de uma SPEC especifica, ativa ou arquivada."""
    candidatos = list(specs_dir.glob(f"{spec_id}-*.md"))
    historico = specs_dir / "historico"
    if not candidatos and historico.is_dir():
        candidatos = list(historico.glob(f"{spec_id}-*.md"))
    return candidatos[0] if candidatos else None


def status_da_spec(specs_dir: Path, spec_id: str) -> str | None:
    caminho = encontrar_spec(specs_dir, spec_id)
    if caminho is None:
        return None
    texto = caminho.read_text(encoding="utf-8")
    m = re.search(r"^status:\s*(.+)$", texto, re.MULTILINE)
    return m.group(1).strip() if m else None


def todas_as_specs(specs_dir: Path) -> set:
    """IDs de toda SPEC existente, ativa ou arquivada, formato SPEC-NNN."""
    if not specs_dir.is_dir():
        return set()
    ids = {_id_do_nome(p) for p in specs_dir.glob("SPEC-*.md")}
    historico = specs_dir / "historico"
    if historico.is_dir():
        ids |= {_id_do_nome(p) for p in historico.glob("SPEC-*.md")}
    return ids
