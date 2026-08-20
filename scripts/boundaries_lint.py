"""Lint opcional de referencia a docs/AGENT_BOUNDARIES.md, SPEC-024.

Percorre todo `agent/*.agent.md` e todo `template/.claude/skills/*/SKILL.md`,
reporta quais nao citam `docs/AGENT_BOUNDARIES.md`. Ferramenta de
relatorio, nao gate obrigatorio, o criterio de saida real de SPEC-024
exige a referencia so nos seis `agent.md` da Fabrica, squad-triagem,
squad-entrevistador, squad-montador, squad-cards, squad-reviewer-setup e
squad-qa-setup, todos ja corrigidos. A maioria dos `SKILL.md` de produto,
`guardrails-backend-*`, `guardrails-qa-*`, `brad-*`, ainda nao cita o
documento, campanha maior, fora do escopo desta SPEC, este lint so
reporta pra dar visibilidade, nunca falha o build por causa deles.

Uso:
    python scripts/boundaries_lint.py
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CITACAO = "docs/AGENT_BOUNDARIES.md"

AGENTES_FABRICA_OBRIGATORIOS = {
    "squad-triagem.agent.md",
    "squad-entrevistador.agent.md",
    "squad-montador.agent.md",
    "squad-cards.agent.md",
    "squad-reviewer-setup.agent.md",
    "squad-qa-setup.agent.md",
}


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

    obrigatorios_faltando = [a for a in sem_referencia_agentes if a.name in AGENTES_FABRICA_OBRIGATORIOS]

    print(f"Agentes da Fabrica, {len(agentes)} arquivos, {len(agentes) - len(sem_referencia_agentes)} citam {CITACAO}.")
    for a in sem_referencia_agentes:
        marca = " [OBRIGATORIO]" if a.name in AGENTES_FABRICA_OBRIGATORIOS else ""
        print(f"  sem referencia: agent/{a.name}{marca}")

    print(f"\nSkills de Produto, {len(skills)} arquivos, {len(skills) - len(sem_referencia_skills)} citam {CITACAO}.")
    print("  (campanha de retrofit fora do escopo de SPEC-024, so relatorio)")

    if obrigatorios_faltando:
        print(f"\n[FALHOU] {len(obrigatorios_faltando)} agente(s) obrigatorio(s) da Fabrica sem referencia.")
        return 1

    print("\n[OK] Todos os agentes obrigatorios da Fabrica citam o documento.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
