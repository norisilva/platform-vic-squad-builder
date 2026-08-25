"""Orquestrador deterministico da Squad Agentica.

Desde SPEC-012, este arquivo e wrapper de retrocompatibilidade. A
construcao fisica, validate -> instantiate -> install_hook -> verify,
mora em squad_builder.py. A extracao de guardrails e geracao de cards,
extract_reviewer -> extract_qa -> cards, mora em squad_cards_generator.py.
Este wrapper chama os dois em sequencia e continua dono do estagio de
sync de board, verify_final, lockfile e cleanup, que nenhum dos dois
scripts novos cobre. Os agentes novos, squad-montador e squad-cards,
chamam squad_builder.py e squad_cards_generator.py diretamente, nunca
este arquivo. Este arquivo existe para nao quebrar quem ainda invoca a
pipeline antiga inteira de uma vez, `--sync dry|on|off` continua
identico ao contrato anterior.
"""

import argparse
import sys
import os
import json
import hashlib
from pathlib import Path

from pipeline_common import parse_dominios_yaml, write_report, run_stage, carregar_run_file
from squad_builder import run_builder
from squad_cards_generator import run_cards_generator
from squad_config_constants import BOARDS_VALIDOS


def main():
    parser = argparse.ArgumentParser(description="Orquestrador deterministico da Squad Agentica.")
    parser.add_argument("--config", help="Caminho para o JSON squad_config.json")
    parser.add_argument("--target", help="Caminho do diretorio onde a squad sera instalada")
    parser.add_argument("--board", choices=BOARDS_VALIDOS, help="Ferramenta de board")
    parser.add_argument("--sync", choices=["dry", "on", "off"], required=True, help="Modo de sync do board")
    parser.add_argument("--run-file", help="Caminho do squad_run.json. Substitui --config, --target e --board.")
    args = parser.parse_args()

    if args.run_file:
        if any([args.config, args.target, args.board]):
            print("[AVISO] --run-file presente, ignorando --config, --target e --board.", file=sys.stderr)
        run_file_path = Path(args.run_file).resolve()
        config_path, target_dir, args.board = carregar_run_file(run_file_path)
    else:
        if not all([args.config, args.target, args.board]):
            print("[ERRO] Sem --run-file, os parametros --config, --target e --board sao obrigatorios.", file=sys.stderr)
            sys.exit(2)
        config_path = Path(args.config).resolve()
        target_dir = Path(args.target).resolve()
        run_file_path = None

    if not config_path.exists():
        print(f"[ERRO] Arquivo de config nao encontrado: {config_path}", file=sys.stderr)
        sys.exit(2)

    repo_root = Path(__file__).resolve().parent.parent

    config_bytes = config_path.read_bytes()
    config_hash = hashlib.sha256(config_bytes).hexdigest()
    lock_path = target_dir / ".squad" / "management" / "squad_config.lock.json"

    if args.sync == "on":
        if not lock_path.exists():
            print("[ERRO] --sync on exige execucao previa de --sync dry com sucesso (Lockfile nao encontrado).", file=sys.stderr)
            sys.exit(7)
        lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
        if lock_data.get("hash") != config_hash:
            print("[ERRO] squad_config.json foi alterado desde o ultimo dry-run. Rode --sync dry novamente.", file=sys.stderr)
            sys.exit(7)
        if lock_data.get("board") != args.board:
            print("[ERRO] O dry-run foi feito com outro board. Rode --sync dry novamente.", file=sys.stderr)
            sys.exit(7)

    report_data = []

    # 1 a 4. validate, instantiate, install_hook, verify, SPEC-012 squad_builder.py
    run_builder(report_data, config_path, target_dir, repo_root)

    # 5. extract_reviewer, extract_qa, cards, SPEC-012 squad_cards_generator.py
    run_cards_generator(report_data, target_dir, repo_root)

    cmd_verify = [sys.executable, ".squad/management/tools/squad_validator.py"]

    # 6. sync
    if args.sync == "off":
        report_data.append({
            "stage": "sync",
            "status": "ok",
            "summary": "Estagio ignorado (--sync off)",
            "stdout": ""
        })
    elif args.board == "none":
        report_data.append({
            "stage": "sync",
            "status": "ok",
            "summary": "Estagio ignorado (--board none)",
            "stdout": ""
        })
    else:
        # Load DOMINIOS.yaml from target
        _, slug = parse_dominios_yaml(target_dir)
        # github_repo_slug so e usado de fato quando o board e github, board_sync.py
        # nunca consome esse valor pra jira, exigir o campo tambem nesse caso
        # bloquearia todo projeto jira sem motivo.
        if args.board == "github" and not slug:
            print("[ERRO] github_repo_slug ausente no DOMINIOS.yaml.", file=sys.stderr)
            sys.exit(6)

        # BUG-005. cards_manifest.json e o unico arquivo que carrega os 9
        # cards, review, qa e o deck fundacional de negocio/arquitetura/PM,
        # gravado dentro do proprio alvo por run_cards_generator logo acima.
        # Sincronizar cards_reviewer.json e cards_qa.json em separado, como
        # este estagio fazia antes, nunca incluia o deck fundacional no
        # board de verdade, so no dry_run_cards em memoria do relatorio.
        cmd_sync_cards = [
            sys.executable, ".squad/management/tools/board_sync.py",
            "--provider", args.board,
            "--input", ".squad/management/tools/cards_manifest.json"
        ]

        if args.board == "github":
            cmd_sync_cards.extend(["--repo", slug])

        if args.sync == "dry":
            cmd_sync_cards.append("--dry-run")

        run_stage(report_data, target_dir, "sync_cards", cmd_sync_cards, target_dir, 6)

    # 7. verify_final
    run_stage(report_data, target_dir, "verify_final", cmd_verify, target_dir, 8)

    # 8. Lockfile
    if args.sync == "dry":
        lock_data = {"hash": config_hash, "board": args.board}
        os.makedirs(lock_path.parent, exist_ok=True)
        lock_path.write_text(json.dumps(lock_data), encoding="utf-8")

    # 9. Cleanup in ON mode
    if args.sync == "on":
        removidos = []
        for f in (config_path, run_file_path):
            if f and f.exists():
                f.unlink()
                removidos.append(str(f))
        report_data.append({"stage": "cleanup", "status": "ok", "summary": f"Rastro removido: {removidos}", "stdout": ""})

    write_report(target_dir, report_data)
    print("\n[PIPELINE OK]")
    sys.exit(0)


if __name__ == "__main__":
    main()
