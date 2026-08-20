"""Orquestrador de guardrails de review da Fabrica, SPEC-014, SPEC-015, SPEC-016.

Le reviewer_context.json, localiza o renderer de cada guardrail
selecionado dentro da squad ja instanciada, em .claude/skills/guardrails-backend-*,
invoca cada um com o contexto de stack, e escreve reviewer_report.json.
Nunca escreve guardrail a mao, sempre delega ao renderer da skill
correspondente, mesma disciplina que as proprias skills guardrails-backend-*
descrevem em seus SKILL.md.

Uso:
    python scripts/squad_reviewer_setup.py --context reviewer_context.json

Limitacao conhecida, deliberadamente fora do escopo de SPEC-014/015,
squad multi-modulo. Os guardrails archunit-* escrevem dentro de um
modulo especifico, --module-root, e squad_reviewer_setup.py hoje sempre
usa squad_root como module_root, cobrindo so o caso de modulo unico.
Squad multi-modulo precisa rodar o renderer archunit uma vez por modulo
manualmente ate esse caso ganhar suporte de primeira classe.
"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

# Mapa de id de guardrail, conforme guardrails_selecionados em
# reviewer_context.json, SPEC-014, para o script renderer real dentro da
# skill guardrails-backend-<id> ja instanciada na squad alvo, e o modo de
# CLI que esse renderer espera, ver scripts/pipeline_common.py para o
# equivalente de SPEC-025 no lado do estagio install_hook, mesmo
# principio de nao adivinhar contrato de terceiro, so reusar o que a
# skill ja documenta no proprio SKILL.md.
# out_rel segue exatamente a secao "Artefatos" do SKILL.md de cada
# skill, checkstyle e pmd, "Saida em .squad/code_review/guardrails/,
# na subpasta <ferramenta>", spotbugs identico so trocando o arquivo por
# diretorio. archunit-* nao usa out_rel, escreve DENTRO do modulo da
# aplicacao, nunca em .squad/, o renderer calcula o caminho sozinho a
# partir de --module-root. nomenclatura escreve nos dois lugares na
# mesma execucao, o teste ArchUnit dentro do modulo e o
# checkstyle-naming.xml em --out-dir, SPEC-028.
RENDERERS = {
    "spotbugs": {"script": "render_spotbugs.py", "modo": "out_dir", "out_rel": ".squad/code_review/guardrails/spotbugs"},
    "checkstyle": {"script": "render_checkstyle.py", "modo": "out_file", "out_rel": ".squad/code_review/guardrails/checkstyle/checkstyle.xml"},
    "pmd": {"script": "render_pmd.py", "modo": "out_file", "out_rel": ".squad/code_review/guardrails/pmd/pmd-ruleset.xml"},
    "archunit-geral": {"script": "render_archunit_geral.py", "modo": "module_root"},
    "archunit-java": {"script": "render_archunit_java.py", "modo": "module_root"},
    "archunit-springboot": {"script": "render_archunit_springboot.py", "modo": "module_root"},
    "nomenclatura": {"script": "render_nomenclatura.py", "modo": "module_root_e_out_dir", "out_rel": ".squad/code_review/guardrails/nomenclatura"},
    "comentarios": {"script": "render_comentarios.py", "modo": "out_file", "out_rel": ".squad/code_review/guardrails/comentarios/checar_comentarios.py"},
}


def _skill_dir_para_id(guardrail_id: str) -> str:
    return f"guardrails-backend-{guardrail_id}"


def run_reviewer_setup(squad_root: Path, guardrails_selecionados: list, contexto_tmp_path: Path) -> dict:
    """Roda o renderer de cada guardrail selecionado, retorna o reviewer_report.json em memoria.

    Guardrail sem id mapeado, sem skill instalada no alvo, ou cujo
    renderer falhar, vai para guardrails_ignorados com o motivo em erros,
    nunca aborta o processamento dos demais guardrails da lista.
    """
    guardrails_instalados = []
    guardrails_ignorados = []
    erros = []

    for guardrail_id in guardrails_selecionados:
        info = RENDERERS.get(guardrail_id)
        if info is None:
            guardrails_ignorados.append(guardrail_id)
            erros.append(f"{guardrail_id}: id desconhecido, nao mapeado a nenhuma skill guardrails-backend-*")
            continue

        script_path = squad_root / ".claude" / "skills" / _skill_dir_para_id(guardrail_id) / "scripts" / info["script"]
        if not script_path.is_file():
            guardrails_ignorados.append(guardrail_id)
            erros.append(f"{guardrail_id}: renderer nao encontrado em {script_path}, squad instanciada sem essa skill")
            continue

        if info["modo"] == "out_dir":
            cmd = [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--out-dir", str(squad_root / info["out_rel"])]
        elif info["modo"] == "out_file":
            cmd = [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--out", str(squad_root / info["out_rel"])]
        elif info["modo"] == "module_root_e_out_dir":
            cmd = [
                sys.executable, str(script_path), "--context", str(contexto_tmp_path),
                "--module-root", str(squad_root), "--out-dir", str(squad_root / info["out_rel"]),
            ]
        else:  # module_root
            cmd = [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--module-root", str(squad_root)]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            guardrails_ignorados.append(guardrail_id)
            motivo = (res.stderr.strip() or res.stdout.strip())[:500]
            erros.append(f"{guardrail_id}: renderer falhou, {motivo}")
            continue

        guardrails_instalados.append(guardrail_id)

    # falhou so quando havia pedido de verdade e nenhum guardrail saiu
    # instalado, selecao vazia ou sucesso parcial continuam status ok,
    # mesmo design de SPEC-020, guardrail individual ignorado nao derruba
    # o restante do lote.
    status = "falhou" if guardrails_selecionados and not guardrails_instalados else "ok"

    return {
        "status": status,
        "guardrails_instalados": guardrails_instalados,
        "guardrails_ignorados": guardrails_ignorados,
        "erros": erros,
        "proximos_passos": _montar_proximos_passos(guardrails_instalados, guardrails_ignorados),
    }


def _montar_proximos_passos(instalados: list, ignorados: list) -> str:
    partes = []
    if instalados:
        partes.append(f"Cole os trechos gerados, {', '.join(instalados)}, no build (pom.xml ou build.gradle) da squad.")
    if ignorados:
        partes.append(f"Guardrails ignorados, {', '.join(ignorados)}, verifique erros e rode de novo apos corrigir.")
    return " ".join(partes) if partes else "Nenhum guardrail selecionado, nada a fazer."


def main():
    parser = argparse.ArgumentParser(description="Orquestrador de guardrails de review, SPEC-014/015/016.")
    parser.add_argument("--context", required=True, help="Caminho do reviewer_context.json")
    parser.add_argument("--report-out", default="reviewer_report.json", help="Caminho de saida do reviewer_report.json, raiz da Fabrica por padrao")
    args = parser.parse_args()

    context_path = Path(args.context)
    if not context_path.is_file():
        print(f"[ERRO] reviewer_context.json nao encontrado: {context_path}", file=sys.stderr)
        sys.exit(2)

    try:
        contexto = json.loads(context_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        print(f"[ERRO] reviewer_context.json nao e JSON valido: {erro}", file=sys.stderr)
        sys.exit(2)

    obrigatorias = ["squad_root", "tipo_projeto", "guardrails_selecionados"]
    faltando = [c for c in obrigatorias if c not in contexto]
    if faltando:
        print(f"[ERRO] reviewer_context.json sem os campos obrigatorios: {faltando}", file=sys.stderr)
        sys.exit(2)

    squad_root = Path(contexto["squad_root"]).resolve()
    if not squad_root.is_dir():
        print(f"[ERRO] squad_root nao existe ou nao e diretorio: {squad_root}", file=sys.stderr)
        sys.exit(2)

    contexto_stack = contexto.get("contexto_stack", {})

    with tempfile.TemporaryDirectory() as tmp_dir:
        contexto_tmp_path = Path(tmp_dir) / "contexto_renderer.json"
        contexto_tmp_path.write_text(json.dumps(contexto_stack), encoding="utf-8")
        report = run_reviewer_setup(squad_root, contexto["guardrails_selecionados"], contexto_tmp_path)

    report_path = Path(args.report_out)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if report["status"] == "ok":
        print(f"\n[PIPELINE OK] {len(report['guardrails_instalados'])} guardrails instalados, {len(report['guardrails_ignorados'])} ignorados. Relatorio em {report_path}")
        sys.exit(0)

    print(f"\n[FALHOU] Nenhum guardrail instalado, relatorio em {report_path}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
