"""Validador do ECOSYSTEM_LEDGER.md, SPEC-021.

Formato de linha, `[data] | [tipo] | [entidade] | [spec_ref] | [descricao]`,
so linhas que comecam com uma data ISO `AAAA-MM-DD` seguida de `|` sao
tratadas como entrada de ledger, todo o resto do arquivo e prosa livre e
ignorado, mesmo texto explicativo que o proprio SPEC-021 tem no topo.

Uso:
    python scripts/ecosystem_ledger_validator.py ECOSYSTEM_LEDGER.md
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import specs_lookup  # noqa: E402

RE_LINHA_LEDGER = re.compile(r"^\d{4}-\d{2}-\d{2}\s*\|")
RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_SPEC_REF = re.compile(r"^SPEC-\d{3}$")


def parse_ledger(texto: str) -> list:
    """Devolve a lista de linhas de ledger, cada uma um dict com os 5 campos.

    Linha malformada, sem os 5 campos separados por `|`, ainda entra na
    lista, com uma chave `_erro` marcando o motivo, pra validar reportar
    o problema em vez de estourar excecao.
    """
    entradas = []
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if not RE_LINHA_LEDGER.match(linha.strip()):
            continue
        # maxsplit=4 pra descricao, o quinto campo, poder conter pipe
        # literal sem estourar a contagem de campos esperada, os quatro
        # primeiros campos nunca tem pipe por construcao do formato.
        partes = [p.strip() for p in linha.strip().split("|", 4)]
        if len(partes) != 5:
            entradas.append({"_numero": numero, "_erro": f"esperado 5 campos separados por |, achou {len(partes)}"})
            continue
        data, tipo, entidade, spec_ref, descricao = partes
        entradas.append({
            "_numero": numero,
            "data": data,
            "tipo": tipo,
            "entidade": entidade,
            "spec_ref": spec_ref,
            "descricao": descricao,
        })
    return entradas


def _specs_existentes(specs_dir: Path) -> set:
    # Delega pra specs_lookup, que ja enxerga specs_dir/historico/, senao
    # referencia a uma SPEC arquivada por specs_expurgo.py vira falso "nao existe".
    return specs_lookup.todas_as_specs(specs_dir)


def validar(entradas: list, specs_dir: Path) -> list:
    erros = []
    specs_existentes = _specs_existentes(specs_dir)

    for entrada in entradas:
        numero = entrada["_numero"]
        if "_erro" in entrada:
            erros.append(f"linha {numero}: {entrada['_erro']}")
            continue

        if not RE_DATA.match(entrada["data"]):
            erros.append(f"linha {numero}: data invalida, {entrada['data']!r}")
        if not entrada["tipo"]:
            erros.append(f"linha {numero}: campo tipo vazio")
        if not entrada["entidade"]:
            erros.append(f"linha {numero}: campo entidade vazio")
        if not entrada["descricao"]:
            erros.append(f"linha {numero}: campo descricao vazio")

        # Toda referencia a SPEC-NNN, seja na coluna entidade (caso
        # SPEC_CORRIGIDA e RISCO_ACEITO) seja na coluna spec_ref, precisa
        # apontar pra um arquivo que existe de verdade.
        for campo in ("entidade", "spec_ref"):
            valor = entrada[campo]
            if RE_SPEC_REF.match(valor) and valor not in specs_existentes:
                erros.append(f"linha {numero}: {campo} referencia {valor}, que nao existe em specifications/")

    return erros


def main(argv=None):
    parser = argparse.ArgumentParser(description="Valida ECOSYSTEM_LEDGER.md, SPEC-021.")
    parser.add_argument("ledger_path", help="Caminho do ECOSYSTEM_LEDGER.md")
    parser.add_argument("--specs-dir", default=None, help="Diretorio de SPECs, default <repo_root>/specifications")
    args = parser.parse_args(argv)

    ledger_path = Path(args.ledger_path)
    if not ledger_path.is_file():
        print(f"[ERRO] ledger nao encontrado, {ledger_path}", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    specs_dir = Path(args.specs_dir) if args.specs_dir else repo_root / "specifications"

    entradas = parse_ledger(ledger_path.read_text(encoding="utf-8"))
    if not entradas:
        print(f"[ERRO] nenhuma linha de ledger encontrada em {ledger_path}", file=sys.stderr)
        return 1

    erros = validar(entradas, specs_dir)
    if erros:
        for erro in erros:
            print(f"[ERRO] {erro}", file=sys.stderr)
        return 1

    print(f"[OK] {len(entradas)} linhas de ledger validas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
