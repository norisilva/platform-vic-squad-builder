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


def get_foundational_cards():
    """Deck fundacional, BUG-003 e SPEC-053.

    Fixo e independente do catalogo de guardrail do tipo de projeto, ao
    contrario dos cards de code_review e qa, que so existem se o
    catalogo tiver regra para o tipo de projeto instanciado. Sem este
    deck, toda squad nova nascia so com cards de qualidade de codigo,
    sem nada de descoberta de negocio, desenho de solucao ou governanca
    agile. Estritamente aditivo, nunca substitui os cards extraidos.
    """
    return [
        {
            "titulo": "Discovery & BPMN",
            "descricao": "Alinhamento com stakeholders, extracao de BRD e modelagem do fluxo de negocio antes da solucao existir.",
            "persona": "vic-biz",
            "prioridade": "P0",
            "dominio": "business/discovery",
        },
        {
            "titulo": "Desenho de Solucao & Integracoes",
            "descricao": "Desenho macro do sistema, C4 Model e mapeamento de integracoes externas antes do codigo comecar.",
            "persona": "vic-solution-arch",
            "prioridade": "P0",
            "dominio": "architecture/solution",
        },
        {
            "titulo": "Workflow, Roadmap & DoD/DoR de Produto",
            "descricao": "Refinamento de backlog, priorizacao do roadmap e definicao de DoD/DoR de produto para as historias da squad.",
            "persona": "vic-pm",
            "prioridade": "P0",
            "dominio": "agile/governance",
        },
        {
            "titulo": "DoR/DoD Tecnico & Padroes base",
            "descricao": "Definicao dos padroes de codigo, DoR/DoD tecnico e das Catracas de Fase que toda entrega precisa cumprir.",
            "persona": "vic-arch",
            "prioridade": "P0",
            "dominio": "architecture/code",
        },
    ]


def run_cards_generator(report_data: list, target_dir: Path, repo_root: Path):
    """Roda extract_reviewer -> extract_qa -> cards, retorna a lista mesclada.

    O estagio cards nao chama processo nenhum, so le de volta os dois
    JSON que os extractors acabaram de gravar dentro do alvo e mescla
    numa lista unica, cada item ganha o campo dominio para quem for
    montar o board depois separar review de qa sem adivinhar. O deck
    fundacional de get_foundational_cards entra sempre, alem dos cards
    extraidos, nunca no lugar deles.

    BUG-005. Alem de devolver a lista em memoria, grava o mesmo
    resultado mesclado em cards_manifest.json dentro do proprio alvo,
    ao lado de cards_reviewer.json e cards_qa.json, para o board_sync.py
    chamado depois (pelo squad_pipeline.py ou manualmente) ter um unico
    arquivo com os 9 cards para sincronizar de verdade, em vez de dois
    arquivos parciais que nunca incluiram o deck fundacional de negocio,
    arquitetura e PM.

    BUG-009. A ordem final segue a cronologia do ciclo de vida de
    software, deck fundacional primeiro na sequencia business/discovery,
    architecture/solution, agile/governance, architecture/code, so
    depois code_review e qa. Antes o board recebia review e qa na
    frente do deck fundacional, forcando quem fosse aprovar os cards a
    explicar dependencia invertida, card de QA citando um desenho de
    solucao que so aparecia varias posicoes depois na mesma lista.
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

    all_cards = list(get_foundational_cards())
    for card in cards_reviewer:
        all_cards.append({**card, "dominio": "code_review"})
    for card in cards_qa:
        all_cards.append({**card, "dominio": "qa"})

    manifesto_no_alvo = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
    manifesto_no_alvo.write_text(json.dumps(all_cards, indent=2), encoding="utf-8")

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
