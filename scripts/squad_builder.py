"""Construtor deterministico da squad, SPEC-012.

Cobre so a construcao fisica, validate -> instantiate -> [git_init] ->
install_hook -> verify. Extraido de squad_pipeline.py, que fica como
wrapper de retrocompatibilidade chamando este modulo e
squad_cards_generator.py em sequencia. Nao faz extract de cards nem
sync de board, isso e trabalho de squad_cards_generator.py e do
board_sync.py chamado a parte.

Uso:
    python scripts/squad_builder.py --run-file squad_run.json
    python scripts/squad_builder.py --config squad_config.json --target /caminho/absoluto
    python scripts/squad_builder.py --run-file squad_run.json --git-init

`--git-init` roda `git init` no alvo antes do install_hook, se o alvo
ainda nao for repositorio git. Existe pra quem orquestra este script,
tipicamente um agente de LLM, nunca precisar rodar `git init` na mao,
so perguntar ao humano e repassar a flag. Falha em `git init` fica
registrada no proprio estagio, nunca derruba o resto da pipeline.

Exit codes, mesmos do squad_pipeline.py para a mesma falha, nao ha
contrato novo a memorizar quem ja conhece a pipeline antiga.
    2 = validate falhou, ou run-file/config invalido antes de comecar
    3 = instantiate falhou
    4 = verify falhou
"""

import argparse
import sys
from pathlib import Path

from pipeline_common import write_report, run_stage, git_init_se_pedido, instalar_hooks_git, carregar_run_file


def run_builder(report_data: list, config_path: Path, target_dir: Path, repo_root: Path, git_init: bool = False, formato_cliente: str = "claude"):
    """Roda validate -> instantiate -> [git_init] -> install_hook -> verify.

    Falha em validate, instantiate ou verify sai do processo direto,
    dentro de run_stage, mesma semantica que squad_pipeline.py sempre
    teve. git_init e install_hook nunca derrubam a pipeline sozinhos,
    ver docstring de cada um. Quem chama esta funcao de dentro de outro
    processo, como squad_pipeline.py, so continua executando se
    validate, instantiate e verify passarem.

    formato_cliente, SPEC-062, so repassado pro subprocess de
    squad_instantiator.py, default "claude" preserva retrocompatibilidade
    de quem chama esta funcao direto sem passar o parametro novo.
    """
    cmd_validate = [sys.executable, str(repo_root / "scripts" / "squad_config_validator.py"), str(config_path)]
    run_stage(report_data, target_dir, "validate", cmd_validate, repo_root, 2)

    cmd_instantiate = [
        sys.executable, str(repo_root / "scripts" / "squad_instantiator.py"),
        "--config", str(config_path), "--target", str(target_dir),
        "--formato-cliente", formato_cliente,
    ]
    run_stage(report_data, target_dir, "instantiate", cmd_instantiate, repo_root, 3)

    git_init_se_pedido(report_data, target_dir, git_init)
    instalar_hooks_git(report_data, target_dir)

    cmd_verify = [sys.executable, ".squad/management/tools/squad_validator.py"]
    run_stage(report_data, target_dir, "verify", cmd_verify, target_dir, 4)


def main():
    parser = argparse.ArgumentParser(description="Construtor deterministico da Squad Agentica, SPEC-012.")
    parser.add_argument("--config", help="Caminho para o JSON squad_config.json")
    parser.add_argument("--target", help="Caminho do diretorio onde a squad sera instalada")
    parser.add_argument("--run-file", help="Caminho do squad_run.json. Substitui --config e --target.")
    parser.add_argument("--git-init", action="store_true", help="Roda git init no alvo antes do install_hook, se o alvo ainda nao for repositorio git.")
    parser.add_argument(
        "--formato-cliente",
        default="claude",
        help="Lista separada por virgula dos formatos de cliente da Fabrica instaladora, claude e/ou copilot. Repassado pro squad_instantiator.py. Default claude.",
    )
    args = parser.parse_args()

    if args.run_file:
        if args.config or args.target:
            print("[AVISO] --run-file presente, ignorando --config e --target.", file=sys.stderr)
        run_file_path = Path(args.run_file).resolve()
        config_path, target_dir, _board = carregar_run_file(run_file_path, exigir_board=False)
    else:
        if not (args.config and args.target):
            print("[ERRO] Sem --run-file, os parametros --config e --target sao obrigatorios.", file=sys.stderr)
            sys.exit(2)
        config_path = Path(args.config).resolve()
        target_dir = Path(args.target).resolve()

    if not config_path.exists():
        print(f"[ERRO] Arquivo de config nao encontrado: {config_path}", file=sys.stderr)
        sys.exit(2)

    repo_root = Path(__file__).resolve().parent.parent
    report_data = []

    run_builder(report_data, config_path, target_dir, repo_root, git_init=args.git_init, formato_cliente=args.formato_cliente)

    write_report(target_dir, report_data)
    print("\n[PIPELINE OK]")
    sys.exit(0)


if __name__ == "__main__":
    main()
