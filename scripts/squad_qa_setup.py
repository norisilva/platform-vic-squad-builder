"""Orquestrador de guardrails de QA da Fabrica, SPEC-017.

Mesma forma de scripts/squad_reviewer_setup.py, RENDERERS mapeando o id
canonico do guardrail em CATALOGO_GUARDRAILS_QA.yaml, SPEC-018, pro script
real dentro do skill_dir declarado, ja instalado na squad alvo. `out_rel`
segue exatamente a secao Artefatos do SKILL.md de cada skill,
`guardrails-qa-k6/SKILL.md`, "Saida em .squad/qa/guardrails/k6/, arquivo
k6-script.js".

Diferente do reviewer, o QA nunca le codigo fonte da aplicacao para
compor contexto, a proibicao e absoluta, caixa preta por design, SPEC-017
Limites. Este script nunca abre nada dentro de src/ do alvo, so grava
artefatos de teste via os renderers das skills guardrails-qa-*.

Uso:
    python scripts/squad_qa_setup.py --context qa_context.json
"""

import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guardrail_orchestrator_common import executar_guardrails  # noqa: E402

# Chave e o id canonico do guardrail em CATALOGO_GUARDRAILS_QA.yaml, SPEC-018,
# guardrails_qa_selecionados chega com esses ids. skill_dir e o nome real da
# pasta em .claude/skills/, os dois campos divergem de proposito, id e nome de
# pasta nunca sao garantidos iguais, mesma separacao que o proprio catalogo
# ja faz entre id e skill.
RENDERERS = {
    "k6_load_test": {
        "skill_dir": "guardrails-qa-k6",
        "script": "render_k6.py",
        "modo": "out_file",
        "out_rel": ".squad/qa/guardrails/k6/k6-script.js",
    },
}


def _mensagem_nao_mapeado(guardrail_id: str) -> str:
    return f"{guardrail_id}: ainda nao implementado, nenhuma skill de QA instala esse guardrail no template hoje"


def run_qa_setup(squad_root: Path, guardrails_qa_selecionados: list, contexto_tmp_path: Path) -> dict:
    """Roda o renderer de cada guardrail de QA selecionado, retorna o qa_report.json em memoria."""
    report = executar_guardrails(squad_root, guardrails_qa_selecionados, contexto_tmp_path, RENDERERS, _mensagem_nao_mapeado)
    report["proximos_passos"] = _montar_proximos_passos(report["guardrails_instalados"], report["guardrails_ignorados"])
    return report


def _montar_proximos_passos(instalados: list, ignorados: list) -> str:
    partes = []
    if instalados:
        partes.append(f"Guardrails de QA instalados, {', '.join(instalados)}, prontos para rodar.")
    if ignorados:
        partes.append(f"Guardrails de QA ignorados, {', '.join(ignorados)}, verifique erros.")
    return " ".join(partes) if partes else "Nenhum guardrail de QA selecionado, nada a fazer."


def main():
    parser = argparse.ArgumentParser(description="Orquestrador de guardrails de QA, SPEC-017.")
    parser.add_argument("--context", required=True, help="Caminho do qa_context.json")
    parser.add_argument("--report-out", default="qa_report.json", help="Caminho de saida do qa_report.json, raiz da Fabrica por padrao")
    args = parser.parse_args()

    context_path = Path(args.context)
    if not context_path.is_file():
        print(f"[ERRO] qa_context.json nao encontrado: {context_path}", file=sys.stderr)
        sys.exit(2)

    try:
        contexto = json.loads(context_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        print(f"[ERRO] qa_context.json nao e JSON valido: {erro}", file=sys.stderr)
        sys.exit(2)

    obrigatorias = ["squad_root", "tipo_projeto", "guardrails_qa_selecionados"]
    faltando = [c for c in obrigatorias if c not in contexto]
    if faltando:
        print(f"[ERRO] qa_context.json sem os campos obrigatorios: {faltando}", file=sys.stderr)
        sys.exit(2)

    squad_root = Path(contexto["squad_root"]).resolve()
    if not squad_root.is_dir():
        print(f"[ERRO] squad_root nao existe ou nao e diretorio: {squad_root}", file=sys.stderr)
        sys.exit(2)

    contexto_infra = contexto.get("contexto_infra", {})

    with tempfile.TemporaryDirectory() as tmp_dir:
        contexto_tmp_path = Path(tmp_dir) / "contexto_renderer.json"
        contexto_tmp_path.write_text(json.dumps(contexto_infra), encoding="utf-8")
        report = run_qa_setup(squad_root, contexto["guardrails_qa_selecionados"], contexto_tmp_path)

    report_path = Path(args.report_out)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if report["status"] == "ok":
        print(f"\n[PIPELINE OK] {len(report['guardrails_instalados'])} guardrails de QA instalados, {len(report['guardrails_ignorados'])} ignorados. Relatorio em {report_path}")
        sys.exit(0)

    print(f"\n[FALHOU] Nenhum guardrail de QA instalado, relatorio em {report_path}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
