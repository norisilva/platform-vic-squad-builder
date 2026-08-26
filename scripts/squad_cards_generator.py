"""Extrator de guardrails e gerador de cards, SPEC-012.

Cobre extract_reviewer -> extract_qa -> cards. Roda depois que
squad_builder.py ja instanciou a squad no disco com sucesso, le os
catalogos de guardrail ja materializados no alvo e produz
cards_manifest.json exclusivamente dentro do proprio alvo, em
.squad/management/tools/, ao lado de cards_reviewer.json e
cards_qa.json. BUG-008, essa e a UNICA copia gravada, nunca mais uma
segunda solta na raiz da Fabrica ou no diretorio de onde o agente
squad-cards foi invocado. Nao instancia squad, nao faz sync de board,
isso fica para squad_builder.py e para o board_sync.py chamado a parte
pelo humano depois da aprovacao.

BUG-020, tambem abre no ledger do alvo, `.squad/management/LEDGER.jsonl`,
um handoff aberto pra vic-biz espelhando o card fundacional Discovery &
BPMN, unica escrita de ledger que este script faz, sempre idempotente.

Uso:
    python scripts/squad_cards_generator.py --run-file squad_run.json
    python scripts/squad_cards_generator.py --target /caminho/absoluto

Exit codes:
    2 = run-file invalido ou alvo nao informado
    5 = extract_reviewer ou extract_qa falhou
"""

import argparse
import re
import sys
import json
from datetime import date
from pathlib import Path

from pipeline_common import run_stage, get_cards_from_json, carregar_run_file

RE_ID_LEDGER = re.compile(r"^SQ-(\d{3})$")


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


def _proximo_id_ledger(caminho_ledger: Path) -> str:
    """Mesma logica de `_proximo_id_livre` de squad_migrator.py, sem
    importar entre a Fabrica e a squad instanciada, cada lado calcula a
    propria sequencia sobre o mesmo formato SQ-NNN."""
    maior = 0
    if caminho_ledger.is_file():
        for linha in caminho_ledger.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            try:
                item = json.loads(linha)
            except json.JSONDecodeError:
                continue
            casamento = RE_ID_LEDGER.match(item.get("id", "")) if isinstance(item, dict) else None
            if casamento:
                maior = max(maior, int(casamento.group(1)))
    return f"SQ-{maior + 1:03d}"


def registrar_ledger_kickoff_vic_biz(target_dir: Path, report_data: list, hoje: str) -> None:
    """BUG-020. Abre no ledger o handoff que kicka o Estagio 1 de vic-biz.

    O card fundacional Discovery & BPMN sempre existiu no deck, BUG-003
    e SPEC-053, mas so chegava ao board, nunca ao ledger. O passo 1 do
    fluxo de vic-biz via ledger, "leia o ledger e filtre itens pra
    vic-biz com status aberto", nunca achava nada, entao a persona
    sempre comecava a entrevista do zero, sem sinal nenhum de que o
    trabalho ja era esperado, cold-open que o BUG-017, o BUG-018 e o
    BUG-019 so remediaram no tom e no custo de token, nunca na causa.

    Idempotente, se uma linha `para vic-biz` com este titulo ja existe
    no ledger do alvo, nao grava de novo, protege contra reinvocacao do
    agente squad-cards sobre o mesmo alvo. Append only, LF, UTF-8, campos
    na mesma ordem de SQ-001, mesma disciplina de escrita deterministica
    de `gravar_linha_marco_ledger` em squad_migrator.py, ADR-003.
    """
    caminho_ledger = target_dir / ".squad" / "management" / "LEDGER.jsonl"
    if not caminho_ledger.is_file():
        return

    card_vic_biz = next(c for c in get_foundational_cards() if c["persona"] == "vic-biz")

    for linha in caminho_ledger.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        try:
            item = json.loads(linha)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and item.get("para") == "vic-biz" and item.get("titulo") == card_vic_biz["titulo"]:
            report_data.append({"stage": "ledger_kickoff", "status": "skipped", "summary": f"{item.get('id')} ja aberto pra vic-biz"})
            return

    nova_linha = {
        "id": _proximo_id_ledger(caminho_ledger),
        "tipo": "handoff",
        "status": "aberto",
        "de": "vic-arch",
        "para": "vic-biz",
        "data": hoje,
        "titulo": card_vic_biz["titulo"],
        "caminhos": [".squad/planning/discovery/"],
        "ref": "",
        "detalhe": (
            card_vic_biz["descricao"] + " Nenhum BRD existe ainda. Comece o "
            "Estagio 1, e use prompts/descoberta-negocio.md como rascunho de "
            "partida se o humano ja trouxer contexto de negocio na invocacao."
        ),
    }
    with caminho_ledger.open("a", encoding="utf-8", newline="\n") as saida:
        saida.write(json.dumps(nova_linha, ensure_ascii=True, separators=(",", ":")) + "\n")

    report_data.append({"stage": "ledger_kickoff", "status": "ok", "summary": f"{nova_linha['id']} aberto pra vic-biz"})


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

    registrar_ledger_kickoff_vic_biz(target_dir, report_data, date.today().isoformat())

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

    manifest_path = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
    print(f"\n[PIPELINE OK] {len(all_cards)} cards gravados em {manifest_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
