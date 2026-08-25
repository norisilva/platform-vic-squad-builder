"""Lint informativo de referencia a docs/AGENT_BOUNDARIES.md.

Percorre todo `agent/*.agent.md` e todo `template/.claude/skills/*/SKILL.md`,
reporta quais citam `docs/AGENT_BOUNDARIES.md`. SPEC-024 depreciou a
exigencia de citacao textual nos seis `agent.md` da Fabrica, controle
substituido pelas travas deterministicas em codigo, Ledger e
DOMINIOS.yaml. Este script fica so como relatorio de visibilidade,
nunca falha o build.

Uso:
    python scripts/boundaries_lint.py
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CITACAO = "docs/AGENT_BOUNDARIES.md"


def _cita_o_documento(caminho: Path) -> bool:
    return CITACAO in caminho.read_text(encoding="utf-8", errors="ignore")


def coletar_agentes_fabrica() -> list:
    return sorted((REPO_ROOT / "agent").glob("*.agent.md"))


def coletar_skills_produto() -> list:
    return sorted((REPO_ROOT / "template" / ".claude" / "skills").glob("*/SKILL.md"))


def main(argv=None):
    agentes = coletar_agentes_fabrica()
    skills = coletar_skills_produto()

    sem_referencia_agentes = [a for a in agentes if not _cita_o_documento(a)]
    sem_referencia_skills = [s for s in skills if not _cita_o_documento(s)]

    print(f"Agentes da Fabrica, {len(agentes)} arquivos, {len(agentes) - len(sem_referencia_agentes)} citam {CITACAO}.")
    for a in sem_referencia_agentes:
        print(f"  sem referencia: agent/{a.name}")

    print(f"\nSkills de Produto, {len(skills)} arquivos, {len(skills) - len(sem_referencia_skills)} citam {CITACAO}.")
    print("  (relatorio informativo, sem exigencia de citacao)")

    print("\n[OK] Relatorio informativo, SPEC-024 nao exige mais citacao textual nos agent.md da Fabrica.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
