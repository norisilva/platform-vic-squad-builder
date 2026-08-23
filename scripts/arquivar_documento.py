"""Move um documento pra outro lugar e varre o repositorio inteiro
atualizando toda referencia a ele, link markdown relativo e mencao
solta em backtick ou texto puro.

Uso:
    python scripts/arquivar_documento.py --origem TEMPLATE_REFACTOR_CONTEXT.md --destino docs/archive/TEMPLATE_REFACTOR_CONTEXT.md
    python scripts/arquivar_documento.py --origem X.md --destino Y/X.md --apply

Sem --apply roda em modo dry-run, so imprime o que mudaria, nunca toca
em nada. Com --apply, move de verdade com `git mv` e reescreve cada
referencia encontrada. Nunca commita sozinho, decisao de commitar
continua do dono do repositorio.

Nunca reescreve arquivo append-only nem log congelado. `--ignorar` tem
default cobrindo os casos reais ja conhecidos deste repositorio,
ECOSYSTEM_LEDGER.md e qualquer coisa dentro de LEDGER.jsonl ou
evals/results/, historico nunca se reescreve. Passe `--ignorar` de novo
pra adicionar padrao extra sem perder o default.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

IGNORAR_DEFAULT = (
    "ECOSYSTEM_LEDGER.md",
    "LEDGER.jsonl",
    "LEDGER_ARQUIVO.jsonl",
    "evals/results/",
    ".git/",
)


def rodar(*args: str) -> str:
    resultado = subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True)
    if resultado.returncode != 0:
        raise RuntimeError(f"comando falhou, {' '.join(args)}\n{resultado.stderr}")
    return resultado.stdout


def arquivos_rastreados() -> list[Path]:
    saida = rodar("git", "ls-files")
    return [REPO_ROOT / linha for linha in saida.splitlines() if linha.strip()]


def ignorado(caminho: Path, padroes: tuple[str, ...]) -> bool:
    rel = caminho.relative_to(REPO_ROOT).as_posix()
    return any(padrao in rel for padrao in padroes)


def caminho_relativo_novo(arquivo_referenciador: Path, destino: Path) -> str:
    """Caminho relativo de destino visto a partir da pasta de quem
    referencia, sempre POSIX, mesmo padrao que todo link deste repo ja
    usa."""
    origem_dir = arquivo_referenciador.parent
    relativo = Path(
        __import__("os").path.relpath(destino, start=origem_dir)
    )
    return relativo.as_posix()


def encontrar_referencias(nome_arquivo: str, padroes_ignorar: tuple[str, ...]):
    """Devolve lista de (arquivo, linha_numero, linha_texto) citando o
    nome do arquivo origem, fora dos padroes ignorados."""
    achados = []
    regex = re.compile(re.escape(nome_arquivo))
    for arquivo in arquivos_rastreados():
        if ignorado(arquivo, padroes_ignorar):
            continue
        if not arquivo.is_file():
            continue
        try:
            texto = arquivo.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for numero, linha in enumerate(texto.splitlines(), start=1):
            if regex.search(linha):
                achados.append((arquivo, numero, linha))
    return achados


def reescrever_referencia(arquivo: Path, nome_antigo: str, caminho_novo: str) -> int:
    """Troca toda ocorrencia de um link markdown `(.../nome_antigo)` ou
    mencao solta `nome_antigo` pelo caminho novo relativo. Devolve
    quantas linhas mudaram."""
    texto = arquivo.read_text(encoding="utf-8")
    linhas = texto.splitlines(keepends=True)
    mudou = 0
    padrao_link = re.compile(r"\(([^)]*/)?" + re.escape(nome_antigo) + r"\)")
    for indice, linha in enumerate(linhas):
        nova = padrao_link.sub(f"({caminho_novo})", linha)
        if nova == linha and nome_antigo in linha:
            # mencao solta, sem parenteses de link, so troca o nome
            nova = linha.replace(nome_antigo, caminho_novo)
        if nova != linha:
            linhas[indice] = nova
            mudou += 1
    if mudou:
        arquivo.write_text("".join(linhas), encoding="utf-8")
    return mudou


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origem", required=True, help="caminho atual, relativo a raiz do repo")
    parser.add_argument("--destino", required=True, help="caminho novo, relativo a raiz do repo")
    parser.add_argument("--apply", action="store_true", help="aplica de verdade, default e dry-run")
    parser.add_argument(
        "--ignorar",
        action="append",
        default=[],
        help="padrao extra a ignorar na varredura, repetivel, soma ao default",
    )
    args = parser.parse_args(argv)

    origem = (REPO_ROOT / args.origem).resolve()
    destino = (REPO_ROOT / args.destino).resolve()
    padroes_ignorar = IGNORAR_DEFAULT + tuple(args.ignorar)

    if not origem.is_file():
        print(f"[ERRO] origem nao existe ou nao e arquivo, {origem}", file=sys.stderr)
        return 1
    if destino.exists():
        print(f"[ERRO] destino ja existe, nao sobrescrevo, {destino}", file=sys.stderr)
        return 1

    nome_antigo = origem.name
    referencias = encontrar_referencias(nome_antigo, padroes_ignorar)
    caminho_novo_do_destino = destino.relative_to(REPO_ROOT).as_posix()

    print(f"Origem: {origem.relative_to(REPO_ROOT).as_posix()}")
    print(f"Destino: {caminho_novo_do_destino}")
    print(f"Referencias encontradas fora dos padroes ignorados, {len(referencias)}")
    for arquivo, numero, linha in referencias:
        rel = arquivo.relative_to(REPO_ROOT).as_posix()
        print(f"  {rel}:{numero}  {linha.strip()[:100]}")

    ignoradas = [a for a in arquivos_rastreados() if ignorado(a, padroes_ignorar) and nome_antigo in a.read_text(encoding="utf-8", errors="ignore")]
    if ignoradas:
        print(f"\nMencoes dentro de padrao ignorado, NAO tocadas de proposito, {len(ignoradas)}")
        for arquivo in ignoradas:
            print(f"  {arquivo.relative_to(REPO_ROOT).as_posix()}")

    if not args.apply:
        print("\nDry-run, nada foi alterado. Rode de novo com --apply pra aplicar.")
        return 0

    destino.parent.mkdir(parents=True, exist_ok=True)
    rodar("git", "mv", str(origem.relative_to(REPO_ROOT)), str(destino.relative_to(REPO_ROOT)))
    print(f"\n[OK] movido com git mv.")

    total_linhas_mudadas = 0
    for arquivo, _numero, _linha in referencias:
        caminho_novo = caminho_relativo_novo(arquivo, destino)
        mudou = reescrever_referencia(arquivo, nome_antigo, caminho_novo)
        if mudou:
            total_linhas_mudadas += mudou
            print(f"[OK] {arquivo.relative_to(REPO_ROOT).as_posix()}, {mudou} linha(s) atualizada(s) pra {caminho_novo}")

    print(f"\n[OK] {total_linhas_mudadas} linha(s) de referencia atualizadas no total.")
    print("Nada foi commitado, revise com git diff e git status antes de commitar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
