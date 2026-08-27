"""Validador das catracas de fase, SPEC-022.

Le o status de cada SPEC em specifications/*.md e verifica a existencia
dos artefatos esperados por catraca, doc canonica em docs/PHASE_GATES.md.
Alguns criterios das catracas exigem rodar a suite de testes inteira ou
confirmar comportamento manualmente, esses ficam de fora da checagem
automatica, nunca fingidos como verificados so porque um arquivo existe.

Uso:
    python scripts/phase_gate_validator.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import specs_lookup  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
SPECS_DIR = REPO_ROOT / "specifications"

# .squad-consultor e o bundle auto-contido que instalar.py grava na raiz
# do proprio repositorio durante teste local, nunca versionado, ver
# ENGINE_DIR em instalar.py e a entrada correspondente em .gitignore.
# Copia congelada de scripts/ antigos, citaria squad-operador so por
# estar desatualizada, nunca reflete o codigo fonte atual deste repo.
IGNORAR_DIRS = {".git", "__pycache__", "node_modules", "scratch", "squad-echo", "projects", "fixtures", "example-project", "tests", ".squad-consultor"}

# Arquivos que citam "squad-operador" de proposito, em sentido historico
# ou de meta-checagem, nunca como instrucao viva pro usuario invocar um
# agente que nao existe. Excluir daqui, senao o proprio texto que explica
# a aposentadoria de squad-operador se denuncia como violacao.
ARQUIVOS_PERMITIDOS_MENCIONAR = {
    ".agents/rules/fabrica-vs-produto.md",
    "docs/PHASE_GATES.md",
    "ECOSYSTEM_LEDGER.md",
    "scripts/phase_gate_validator.py",
}


def status_da_spec(spec_id: str) -> str | None:
    """Delega pra specs_lookup, que ja enxerga specifications/historico/.

    specs_expurgo.py pode ja ter movido a SPEC pra la, SPEC-029, a catraca
    ainda precisa achar o status dela pra nao quebrar so porque a SPEC
    saiu do caminho padrao de leitura.
    """
    return specs_lookup.status_da_spec(SPECS_DIR, spec_id)


def sem_referencia_viva_a_squad_operador():
    """Confirma o criterio de SPEC-026, squad-operador fora de specifications/."""
    encontrados = []
    for caminho in REPO_ROOT.rglob("*"):
        if not caminho.is_file() or caminho.suffix not in (".md", ".py"):
            continue
        if "specifications" in caminho.parts:
            continue
        if IGNORAR_DIRS & set(caminho.parts):
            continue
        rel_posix = caminho.relative_to(REPO_ROOT).as_posix()
        if rel_posix in ARQUIVOS_PERMITIDOS_MENCIONAR:
            continue
        try:
            texto = caminho.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if "squad-operador" in texto:
            encontrados.append(str(caminho.relative_to(REPO_ROOT)))
    if encontrados:
        return False, f"squad-operador ainda citado em {encontrados}"
    return True, "nenhuma referencia viva encontrada"


def checar_gate(nome: str, specs: list, arquivos: list, status_aceitos=("corrigido",), checks_extra=None) -> dict:
    problemas = []
    for spec_id in specs:
        status = status_da_spec(spec_id)
        # startswith, nao igualdade exata, porque o campo status pode
        # carregar texto extra depois da palavra principal, por exemplo
        # "risco aceito, nao corrigido por decisao explicita do usuario"
        # em SPEC-007.
        if status is None or not any(status.startswith(aceito) for aceito in status_aceitos):
            problemas.append(f"{spec_id} com status {status!r}, esperado prefixo de um de {list(status_aceitos)}")
    for arquivo in arquivos:
        if not (REPO_ROOT / arquivo).exists():
            problemas.append(f"artefato ausente, {arquivo}")
    for descricao, funcao in (checks_extra or []):
        ok, motivo = funcao()
        if not ok:
            problemas.append(f"{descricao}: {motivo}")
    return {"nome": nome, "aberta": not problemas, "problemas": problemas}


def montar_gates() -> list:
    return [
        checar_gate(
            "Fase 0 -> Fase 1",
            [f"SPEC-{n:03d}" for n in range(1, 8)],
            [],
            status_aceitos=("corrigido", "risco aceito"),
        ),
        checar_gate(
            "Fase 1 -> Fase 2",
            ["SPEC-010", "SPEC-011", "SPEC-012", "SPEC-013", "SPEC-024", "SPEC-025", "SPEC-026", "SPEC-027"],
            ["scripts/squad_builder.py", "scripts/squad_cards_generator.py", "docs/AGENT_BOUNDARIES.md"],
            checks_extra=[("SPEC-026, sem referencia viva a squad-operador", sem_referencia_viva_a_squad_operador)],
        ),
        checar_gate(
            "Fase 2 -> Fase 3",
            ["SPEC-014", "SPEC-015", "SPEC-016"],
            ["scripts/squad_reviewer_setup.py", "tests/test_squad_reviewer_setup.py"],
        ),
        checar_gate(
            "Fase 3 -> Fase 4",
            ["SPEC-017", "SPEC-018", "SPEC-019", "SPEC-020"],
            ["scripts/squad_qa_setup.py", "tests/test_guardrails_render_k6.py"],
        ),
    ]


def main(argv=None):
    gates = montar_gates()
    for gate in gates:
        rotulo = "[ABERTA]" if gate["aberta"] else "[BLOQUEADA]"
        print(f"{rotulo} {gate['nome']}")
        for problema in gate["problemas"]:
            print(f"  - {problema}")

    bloqueadas = [g for g in gates if not g["aberta"]]
    if bloqueadas:
        print(f"\n{len(bloqueadas)} de {len(gates)} catracas bloqueadas.")
        return 1

    print(f"\nTodas as {len(gates)} catracas abertas pelos criterios automaticos. Confira tambem os itens de checagem manual em docs/PHASE_GATES.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
