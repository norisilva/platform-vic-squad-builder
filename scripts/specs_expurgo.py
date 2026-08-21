"""Expurgo deterministico de SPECs obsoletas, SPEC-029.

Mesmo principio de template/.squad/management/tools/ledger_expurgo.py no
produto, mover linha fechada antiga pro arquivo morto em vez de deixar a
lista ativa crescer sem fim. Aqui o alvo e specifications/, nao o ledger
de uma squad instanciada, mas a doutrina e a mesma, o historico nao
desaparece, so sai do caminho padrao de leitura.

SPEC corrigida ou risco aceito, nunca pendente, vira elegivel pro
expurgo quando qualquer uma das duas regras bater, OR entre elas, nunca
AND, uma sozinha ja arquiva

- ha mais de LIMIAR_DIAS dias desde corrigido_em, ou descoberto_em na
  falta dele
- ja existem JANELA_SPECS ou mais SPECs de numero maior que o dela ainda
  ativas em specifications/

SPEC elegivel e MOVIDA, nunca apagada, de specifications/SPEC-NNN-slug.md
para specifications/historico/SPEC-NNN-slug.md. Depois de mover,
specifications/historico/README.md e regenerado com o indice compacto
do que foi arquivado, e specifications/README.md e regenerado chamando
specs_readme_gerador.py, pra nao deixar o indice ativo referenciando
arquivo que ja saiu do lugar padrao.

Uso:
    python scripts/specs_expurgo.py            # so mostra o plano
    python scripts/specs_expurgo.py --apply    # move de verdade
"""

import argparse
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from specs_config import LIMIAR_DIAS, JANELA_SPECS  # noqa: E402
from specs_readme_gerador import ler_frontmatter, regenerar  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
SPECS_DIR = REPO_ROOT / "specifications"
HISTORICO_DIR = SPECS_DIR / "historico"

STATUS_TERMINAIS = ("corrigido", "risco aceito")


def _e_terminal(status: str) -> bool:
    return any(status.startswith(s) for s in STATUS_TERMINAIS)


def _data_referencia(campos: dict):
    bruto = campos.get("corrigido_em") or campos.get("descoberto_em")
    if not bruto:
        return None
    try:
        return datetime.date.fromisoformat(bruto.strip())
    except ValueError:
        return None


def montar_plano(specs_dir: Path, hoje: datetime.date) -> list:
    """Uma entrada por SPEC ativa, com a decisao de arquivar ou nao e o motivo."""
    specs = []
    for caminho in sorted(specs_dir.glob("SPEC-*.md")):
        campos = ler_frontmatter(caminho)
        if "id" not in campos:
            continue
        specs.append({
            "caminho": caminho,
            "id": campos["id"],
            "numero": int(campos["id"].split("-")[1]),
            "status": campos.get("status", "?"),
            "data_referencia": _data_referencia(campos),
        })

    plano = []
    for spec in specs:
        motivos = []
        if _e_terminal(spec["status"]):
            idade_dias = (hoje - spec["data_referencia"]).days if spec["data_referencia"] else None
            if idade_dias is not None and idade_dias > LIMIAR_DIAS:
                motivos.append(f"corrigida ha {idade_dias} dias, limiar e {LIMIAR_DIAS}")

            mais_novas = sum(1 for outra in specs if outra["numero"] > spec["numero"])
            if mais_novas >= JANELA_SPECS:
                motivos.append(f"superada por {mais_novas} specs mais novas, janela e {JANELA_SPECS}")

        plano.append({
            **spec,
            "arquivar": bool(motivos),
            "motivo": " e ".join(motivos) if motivos else None,
        })
    return plano


def _atualizar_indice_historico(historico_dir: Path) -> None:
    linhas = [
        "# Historico de Especificacoes Arquivadas",
        "",
        "Texto completo de cada SPEC continua no proprio arquivo aqui dentro, "
        "so saiu do indice ativo em specifications/README.md. Formato compacto "
        "pra busca rapida sem precisar abrir cada arquivo.",
        "",
        "| id | titulo curto | status |",
        "|---|---|---|",
    ]
    for caminho in sorted(historico_dir.glob("SPEC-*.md")):
        campos = ler_frontmatter(caminho)
        linhas.append(f"| [{campos.get('id', caminho.stem)}]({caminho.name}) | {campos.get('titulo', '')} | {campos.get('status', '?')} |")
    (historico_dir / "README.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def aplicar(plano: list, historico_dir: Path) -> list:
    a_mover = [s for s in plano if s["arquivar"]]
    if not a_mover:
        return []
    historico_dir.mkdir(parents=True, exist_ok=True)
    movidas = []
    for spec in a_mover:
        destino = historico_dir / spec["caminho"].name
        spec["caminho"].rename(destino)
        movidas.append(spec)
    _atualizar_indice_historico(historico_dir)
    return movidas


def main(argv=None):
    parser = argparse.ArgumentParser(description="Expurgo deterministico de SPECs obsoletas, SPEC-029.")
    parser.add_argument("--apply", action="store_true", help="Move de verdade. Sem esta flag, so mostra o plano.")
    parser.add_argument("--specs-dir", default=None, help="Default specifications/ na raiz do repo")
    parser.add_argument("--hoje", default=None, help="Data ISO de referencia, so pra teste, default hoje real")
    args = parser.parse_args(argv)

    specs_dir = Path(args.specs_dir) if args.specs_dir else SPECS_DIR
    historico_dir = specs_dir / "historico"
    hoje = datetime.date.fromisoformat(args.hoje) if args.hoje else datetime.date.today()

    plano = montar_plano(specs_dir, hoje)
    a_arquivar = [s for s in plano if s["arquivar"]]

    if not a_arquivar:
        print("[OK] Nenhuma SPEC obsoleta pelos criterios atuais.")
        return 0

    print(f"{len(a_arquivar)} SPEC(s) elegiveis para arquivamento:")
    for spec in a_arquivar:
        print(f"  {spec['id']}: {spec['motivo']}")

    if not args.apply:
        print("\nModo plano, nada foi movido. Rode com --apply pra mover de verdade.")
        return 0

    movidas = aplicar(a_arquivar, historico_dir)
    readme_path = specs_dir / "README.md"
    readme_path.write_text(regenerar(readme_path, specs_dir), encoding="utf-8")
    print(f"\n{len(movidas)} SPEC(s) movida(s) para {historico_dir}. {readme_path} regenerado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
