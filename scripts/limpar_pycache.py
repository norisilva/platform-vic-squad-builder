"""Limpeza deterministica de cache de bytecode Python.

Motivo. Os scripts de renderizacao em template/.claude/skills/guardrails-backend-*
importam o motor comum em guardrails-backend-construtor/scripts/ via
sys.path.insert, tanto quando rodados direto para debug quanto quando a
suite de testes invoca cada script via subprocess. O Python grava o
__pycache__ do modulo importado no diretorio do proprio modulo, entao
guardrails-backend-construtor/scripts/__pycache__ reaparece a cada
execucao, de teste ou manual. Isso e esperado do mecanismo de import do
Python, nao um bug pontual, entao a limpeza precisa ser rotina, nao
artesanal.

Uso.
    python scripts/limpar_pycache.py            limpa o repo inteiro
    python scripts/limpar_pycache.py template    limpa so um subcaminho

Sempre relativo a raiz do repo (pai de scripts/). Remove diretorios
__pycache__ e arquivos .pyc soltos. Nunca desce em .git.
"""

import sys
from pathlib import Path


def limpar(raiz: Path) -> tuple[int, int]:
    dirs_removidos = 0
    arquivos_removidos = 0

    for caminho in sorted(raiz.rglob("__pycache__")):
        if ".git" in caminho.parts:
            continue
        if not caminho.is_dir():
            continue
        for item in sorted(caminho.rglob("*"), reverse=True):
            if item.is_file():
                item.unlink()
            else:
                item.rmdir()
        caminho.rmdir()
        dirs_removidos += 1
        print(f"[removido] {caminho}")

    for caminho in sorted(raiz.rglob("*.pyc")):
        if ".git" in caminho.parts or not caminho.is_file():
            continue
        caminho.unlink()
        arquivos_removidos += 1
        print(f"[removido] {caminho}")

    return dirs_removidos, arquivos_removidos


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    alvo = repo_root
    if len(sys.argv) > 1:
        alvo = (repo_root / sys.argv[1]).resolve()
        if repo_root not in alvo.parents and alvo != repo_root:
            print(f"[ERRO] Alvo fora do repo: {alvo}", file=sys.stderr)
            sys.exit(1)
        if not alvo.exists():
            print(f"[ERRO] Alvo nao existe: {alvo}", file=sys.stderr)
            sys.exit(1)

    dirs_removidos, arquivos_removidos = limpar(alvo)
    print(f"\n[OK] {dirs_removidos} diretorios __pycache__ e {arquivos_removidos} arquivos .pyc removidos em {alvo}")


if __name__ == "__main__":
    main()
