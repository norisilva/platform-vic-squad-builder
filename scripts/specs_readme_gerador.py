"""Gerador deterministico do indice de specifications/README.md, SPEC-029.

Le o frontmatter de cada specifications/SPEC-*.md, monta uma tabela por
fase, e regrava so o trecho marcado do README, entre
GERADO POR ... e FIM DO TRECHO GERADO. Tudo fora desses marcadores,
o "Backlog rastreado" por exemplo, e prosa curada a mao e nunca e
tocado por este script.

Antes deste script, o indice era mantido a mao em toda sessao, e por
isso ficava desatualizado toda vez que alguem esquecia de adicionar uma
linha nova ou de trocar um status. Rodar este script depois de qualquer
mudanca de status de SPEC elimina esse drift, a tabela sempre bate com o
frontmatter real dos arquivos.

Uso:
    python scripts/specs_readme_gerador.py
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SPECS_DIR = REPO_ROOT / "specifications"

MARCADOR_INICIO = "<!-- GERADO POR scripts/specs_readme_gerador.py, NAO EDITAR A MAO ABAIXO DESTA LINHA -->"
MARCADOR_FIM = "<!-- FIM DO TRECHO GERADO -->"

# Fase 0 nao carrega campo "fase" no frontmatter, e anterior a essa
# convencao, criada com SPEC-010. SPEC sem o campo cai em fase 0 por
# default, unica fase que hoje tem esse buraco.
FASE_NOMES = {
    0: "Correcoes do Subsistema de Guardrails Backend Java",
    1: "Decomposicao do Operador",
    2: "Agente de Setup de Reviewer",
    3: "Agente de Setup de QA",
    4: "Governanca Meta",
    5: "Descoberta de Negocio",
}


def ler_frontmatter(caminho: Path) -> dict:
    """Le so as chaves escalares de primeiro nivel do frontmatter YAML.

    Parser burro de proposito, mesmo principio de scripts/qa_guardrails_catalog.py
    e scripts/guardrails_extractor.py no template, sem dependencia externa
    de biblioteca YAML. Ignora chave de lista, arquivos_afetados por
    exemplo, cada item comeca com espaco e traco, nunca usado pelo indice.
    """
    texto = caminho.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    partes = texto.split("---", 2)
    if len(partes) < 3:
        return {}

    campos = {}
    for linha in partes[1].splitlines():
        if not linha.strip():
            continue
        if linha[0] in " \t":
            continue  # continuacao indentada, item de lista, nunca chave nova
        if ":" not in linha:
            continue
        chave, valor = linha.split(":", 1)
        campos[chave.strip()] = valor.strip()
    return campos


def coletar_specs(specs_dir: Path) -> list:
    specs = []
    for caminho in sorted(specs_dir.glob("SPEC-*.md")):
        campos = ler_frontmatter(caminho)
        if "id" not in campos:
            continue
        try:
            fase = int(campos.get("fase", 0))
        except ValueError:
            fase = 0
        specs.append({
            "id": campos["id"],
            "numero": int(campos["id"].split("-")[1]),
            "titulo": campos.get("titulo", "(sem titulo)"),
            "severidade": campos.get("severidade", "?"),
            "status": campos.get("status", "?"),
            "fase": fase,
            "arquivo": caminho.name,
        })
    return specs


def montar_tabela(specs_fase: list) -> str:
    linhas = ["| id | titulo curto | severidade | status |", "|---|---|---|---|"]
    for spec in sorted(specs_fase, key=lambda s: s["numero"]):
        linhas.append(f"| [{spec['id']}]({spec['arquivo']}) | {spec['titulo']} | {spec['severidade']} | {spec['status']} |")
    return "\n".join(linhas)


def montar_trecho_gerado(specs_dir: Path) -> str:
    from specs_config import LIMIAR_DIAS, JANELA_SPECS  # import tardio evita ciclo com specs_expurgo.py

    specs = coletar_specs(specs_dir)
    fases_presentes = sorted(set(s["fase"] for s in specs))

    partes = [MARCADOR_INICIO, ""]
    for fase in fases_presentes:
        specs_fase = [s for s in specs if s["fase"] == fase]
        nome = FASE_NOMES.get(fase, f"Fase {fase} (sem nome registrado em FASE_NOMES)")
        partes.append(f"## Fase {fase}: {nome}")
        partes.append("")
        partes.append(montar_tabela(specs_fase))
        partes.append("")

    historico_dir = specs_dir / "historico"
    arquivadas = sorted(historico_dir.glob("SPEC-*.md")) if historico_dir.is_dir() else []
    if arquivadas:
        partes.append(
            f"{len(arquivadas)} especificacao(oes) arquivada(s) pelo expurgo, "
            f"corrigida ha mais de {LIMIAR_DIAS} dias ou superada por {JANELA_SPECS} "
            "SPECs mais novas ainda ativas. Indice compacto e texto completo em "
            "[historico/README.md](historico/README.md), fora do caminho padrao de leitura."
        )
        partes.append("")

    partes.append(MARCADOR_FIM)
    return "\n".join(partes)


def regenerar(readme_path: Path, specs_dir: Path) -> str:
    """Devolve o texto novo do README, preservando tudo fora dos marcadores."""
    trecho_novo = montar_trecho_gerado(specs_dir)

    if readme_path.exists():
        atual = readme_path.read_text(encoding="utf-8")
        if MARCADOR_INICIO in atual and MARCADOR_FIM in atual:
            antes = atual.split(MARCADOR_INICIO)[0]
            depois = atual.split(MARCADOR_FIM, 1)[1]
            return antes + trecho_novo + depois

    # Primeira execucao, sem marcador ainda, monta cabecalho fixo do zero.
    # Nao inventa cauda, quem migra um README antigo precisa colar a parte
    # curada a mao, Backlog rastreado por exemplo, depois do marcador de
    # fim manualmente uma vez, o script nunca adivinha o que preservar.
    cabecalho = (
        "---\n"
        "proposito: indice completo das especificacoes do ecossistema squad-consultor\n"
        "formato: cada arquivo SPEC-NNN e uma unidade de trabalho fechada, prosa compacta, campos fixos, pensada para leitura e execucao por agente, nao para consumo humano\n"
        "gerado_por: scripts/specs_readme_gerador.py, a tabela abaixo do marcador nao e editada a mao\n"
        "---\n\n# Indice de especificacoes\n\n"
    )
    return cabecalho + trecho_novo + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Regenera o indice de specifications/README.md, SPEC-029.")
    parser.add_argument("--specs-dir", default=None, help="Default specifications/ na raiz do repo")
    parser.add_argument("--readme", default=None, help="Default <specs-dir>/README.md")
    args = parser.parse_args(argv)

    specs_dir = Path(args.specs_dir) if args.specs_dir else SPECS_DIR
    readme_path = Path(args.readme) if args.readme else specs_dir / "README.md"

    novo_texto = regenerar(readme_path, specs_dir)
    readme_path.write_text(novo_texto, encoding="utf-8")
    print(f"[OK] {readme_path} regenerado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
