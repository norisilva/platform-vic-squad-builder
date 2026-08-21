"""Extrator de guardrails e gerador de cards, SPEC-012.

Cobre extract_reviewer -> extract_qa -> cards. Roda depois que
squad_builder.py ja instanciou a squad no disco com sucesso, le os
catalogos de guardrail ja materializados no alvo e produz
cards_manifest.json na raiz da Fabrica, isto e, no diretorio de
trabalho de onde o agente squad-cards foi invocado, nunca dentro do
alvo. Nao instancia squad, nao faz sync de board, isso fica para
squad_builder.py e para o board_sync.py chamado a parte pelo humano
depois da aprovacao.

Uso:
    python scripts/squad_cards_generator.py --run-file squad_run.json
    python scripts/squad_cards_generator.py --target /caminho/absoluto

Exit codes:
    2 = run-file invalido ou alvo nao informado
    5 = extract_reviewer ou extract_qa falhou
"""

import argparse
import sys
import json
from pathlib import Path

from pipeline_common import run_stage, get_cards_from_json, carregar_run_file


def run_cards_generator(report_data: list, target_dir: Path, repo_root: Path):
    """Roda extract_reviewer -> extract_qa -> cards, retorna a lista mesclada.

    O estagio cards nao chama processo nenhum, so le de volta os dois
    JSON que os extractors acabaram de gravar dentro do alvo e mescla
    numa lista unica, cada item ganha o campo dominio para quem for
    montar o board depois separar review de qa sem adivinhar.
    """
    cmd_extract_rev = [
        sys.executable, ".squad/management/tools/guardrails_extractor.py",
        "--domain", "code_review", "--output", ".squad/management/tools/cards_reviewer.json",
    ]
    run_stage(report_data, target_dir, "extract_reviewer", cmd_extract_rev, target_dir, 5)

    cmd_extract_qa = [
        sys.executable, ".squad/management/tools/guardrails_extractor.py",
        "--domain", "qa", "--output", ".squad/management/tools/cards_qa.json",
    ]
    run_stage(report_data, target_dir, "extract_qa", cmd_extract_qa, target_dir, 5)

    cards_reviewer = get_cards_from_json(target_dir / ".squad" / "management" / "tools" / "cards_reviewer.json")
    cards_qa = get_cards_from_json(target_dir / ".squad" / "management" / "tools" / "cards_qa.json")

    all_cards = []
    for card in cards_reviewer:
        all_cards.append({**card, "dominio": "code_review"})
    for card in cards_qa:
        all_cards.append({**card, "dominio": "qa"})

    report_data.append({
        "stage": "cards",
        "status": "ok",
        "summary": f"{len(all_cards)} cards",
        "dry_run_cards": all_cards,
    })

    return all_cards


def main():
    parser = argparse.ArgumentParser(description="Extrator de guardrails e gerador de cards, SPEC-012.")
    parser.add_argument("--target", help="Caminho do diretorio da squad ja instanciada")
    parser.add_argument("--run-file", help="Caminho do squad_run.json. Substitui --target.")
    parser.add_argument("--manifest-out", default="cards_manifest.json", help="Caminho de saida do cards_manifest.json, raiz da Fabrica por padrao")
    args = parser.parse_args()

    if args.run_file:
        if args.target:
            print("[AVISO] --run-file presente, ignorando --target.", file=sys.stderr)
        run_file_path = Path(args.run_file).resolve()
        _config, target_dir, _board = carregar_run_file(run_file_path, exigir_board=False)
    else:
        if not args.target:
            print("[ERRO] Sem --run-file, o parametro --target e obrigatorio.", file=sys.stderr)
            sys.exit(2)
        target_dir = Path(args.target).resolve()

    catalogo_review = target_dir / ".squad" / "code_review" / "CATALOGO_GUARDRAILS.yaml"
    if not catalogo_review.exists():
        print(f"[ERRO] {catalogo_review} nao encontrado, a squad precisa estar instanciada pelo squad-montador primeiro.", file=sys.stderr)
        sys.exit(2)

    repo_root = Path(__file__).resolve().parent.parent
    report_data = []

    all_cards = run_cards_generator(report_data, target_dir, repo_root)

    manifest_path = Path(args.manifest_out)
    manifest_path.write_text(json.dumps(all_cards, indent=2), encoding="utf-8")

    print(f"\n[PIPELINE OK] {len(all_cards)} cards gravados em {manifest_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
