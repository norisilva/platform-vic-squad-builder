"""Guarda de staging por dominio.

Hook de commit-msg. Reprova commit cujos arquivos staged cruzam dominios de
personas diferentes sem marcador [handoff], [intervencao] ou [estrutural] na
mensagem. Mecaniza a regra 8.2 da RETROSPECTIVA_DIA_1, que nasceu do incidente
de git add -A engolindo artefatos de outra persona. A regra e puramente
estrutural, nenhuma identidade de persona entra em metadata de commit.

SPEC-036. Quando este script e o hook instalado dentro de um spoke, o
commit-msg do spoke chama este mesmo arquivo fisico do hub por caminho
relativo, nunca uma copia propria, spoke fica sem configuracao propria
por design, ver SPEC-032. Toda chamada de git precisa rodar contra o
diretorio real onde o commit esta acontecendo, nunca contra a
localizacao fisica deste arquivo, senao um hub que tambem tem .git
proprio nunca enxergaria o staged de um spoke aninhado, cada .git e
fronteira propria pro git, sem travessia nem por busca ascendente.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

# Localizacao fisica deste arquivo, sempre tres niveis abaixo da raiz da
# squad que o hospeda, tools/management/.squad/raiz. Retaguarda de
# SPEC-004, squad sem .git proprio aninhada dentro de um repositorio
# maior, onde a raiz de invocacao real fica ACIMA da squad e a subida
# de arvore de resolver_raiz_squad nunca alcancaria ela.
RAIZ_SCRIPT = Path(__file__).resolve().parents[3]
NIVEIS_BUSCA_HUB = 3
MARCADORES = ("[handoff]", "[intervencao]", "[estrutural]")

Regras = list[tuple[str, frozenset[str]]]


def _git(cwd: Path, *argumentos: str) -> str:
    try:
        resultado = subprocess.run(
            ["git", *argumentos],
            capture_output=True,
            text=True,
            cwd=cwd,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        # git ausente do PATH ou trancado, mesmo tratamento dos scripts
        # irmaos, staged fica vazio em vez de estourar traceback cru.
        return ""
    return resultado.stdout


def resolver_raiz_squad(inicio: Path, niveis: int = NIVEIS_BUSCA_HUB) -> Path | None:
    """SPEC-036, Decisao fechada 1. Sobe a arvore a partir de `inicio`, o
    proprio `inicio` contando como o primeiro candidato, ate achar uma
    pasta com .squad/management/LEDGER.jsonl, ou devolve None apos
    `niveis` subidas sem achar. Mesma logica que a skill lancadora usa
    pra escrever, pensada pra ser reaproveitada dos dois lados, evita
    cada ponta ter busca com limite proprio."""
    candidato = inicio.resolve()
    for _ in range(niveis + 1):
        if (candidato / ".squad" / "management" / "LEDGER.jsonl").is_file():
            return candidato
        pai = candidato.parent
        if pai == candidato:
            return None
        candidato = pai
    return None


def caminhos_relativos_a_squad(linhas: list[str], raiz: Path, topo: Path) -> list[str]:
    """Converte caminho devolvido por git diff --cached --name-only,
    relativo ao toplevel do repositorio que disparou o commit, para
    caminho relativo a raiz, onde DOMINIOS.yaml de fato mora.

    Duas direcoes possiveis, nunca as duas ao mesmo tempo. Squad
    aninhada sem .git proprio dentro de um repositorio maior, SPEC-004,
    toplevel fica ACIMA de raiz, o prefixo a mais precisa ser removido.
    Spoke com .git proprio aninhado dentro do hub, SPEC-036, toplevel
    fica ABAIXO de raiz, falta o prefixo do proprio spoke, precisa ser
    somado. As duas terminam no mesmo formato final, relativo a raiz.
    """
    raiz_resolvida = raiz.resolve()
    topo_resolvido = topo.resolve()

    if topo_resolvido == raiz_resolvida:
        return [linha.replace("\\", "/") for linha in linhas]

    try:
        offset_a_somar = topo_resolvido.relative_to(raiz_resolvida)
    except ValueError:
        offset_a_somar = None
    if offset_a_somar is not None:
        prefixo = offset_a_somar.as_posix() + "/"
        return [prefixo + linha.replace("\\", "/") for linha in linhas]

    try:
        offset_a_remover = raiz_resolvida.relative_to(topo_resolvido)
    except ValueError:
        # Arvores sem relacao de ancestralidade entre si, nunca visto na
        # pratica, devolve sem normalizar em vez de inventar prefixo.
        return [linha.replace("\\", "/") for linha in linhas]
    prefixo = offset_a_remover.as_posix() + "/"
    resultado: list[str] = []
    for linha in linhas:
        linha_norm = linha.replace("\\", "/")
        if linha_norm.startswith(prefixo):
            resultado.append(linha_norm[len(prefixo):])
        # Caminho staged fora da arvore desta squad, outro projeto do
        # mesmo monorepo, fica fora do mapa de dominios desta squad,
        # ignorado aqui de proposito.
    return resultado


def em_merge(raiz_invocacao: Path) -> bool:
    caminho = _git(raiz_invocacao, "rev-parse", "--git-path", "MERGE_HEAD").strip()
    if not caminho:
        return False
    candidato = Path(caminho)
    if not candidato.is_absolute():
        candidato = raiz_invocacao / caminho
    return candidato.exists()


def carregar_regras(raiz: Path) -> tuple[Regras | None, str | None]:
    """Carrega DOMINIOS.yaml de `raiz` com diagnostico em vez de traceback.

    Duplica o prefixo de leitura que dominios_loader.py tambem oferece
    a squad_validator.py e ledger_validator.py, de proposito, nunca
    importa esse modulo irmao. staging_guard.py precisa continuar
    copiavel como arquivo unico, squad aninhada sem instanciacao
    completa e um cenario real, ver tests/test_staging_guard.py.
    """
    arquivo_dominios = raiz / ".squad" / "management" / "DOMINIOS.yaml"
    if not arquivo_dominios.is_file():
        return None, "mapa de dominios ausente em .squad/management/DOMINIOS.yaml"
    try:
        import yaml
    except ImportError:
        return None, "pyyaml ausente, instale requirements-dev.txt"
    try:
        dados = yaml.safe_load(arquivo_dominios.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as erro:
        return None, f"DOMINIOS.yaml ilegivel, {erro}"
    except yaml.YAMLError as erro:
        return None, f"DOMINIOS.yaml invalido, {erro}"
    if not isinstance(dados, dict):
        return None, "raiz do DOMINIOS.yaml nao e um mapa"
    regras: Regras = []
    for entrada in dados.get("dominios", []):
        if (
            not isinstance(entrada, dict)
            or "caminho" not in entrada
            or "dono" not in entrada
        ):
            return (
                None,
                "entrada de dominio sem caminho ou dono, rode o squad_validator",
            )
        donos = frozenset([entrada["dono"], *entrada.get("codonos", [])])
        regras.append((entrada["caminho"], donos))
    # Prefixo mais longo vence, entao as regras mais especificas vem primeiro.
    regras.sort(key=lambda regra: len(regra[0]), reverse=True)
    return regras, None


def donos_do_caminho(caminho: str, regras: Regras) -> frozenset[str]:
    for prefixo, donos in regras:
        if prefixo.endswith("/"):
            if caminho.startswith(prefixo):
                return donos
        elif caminho == prefixo:
            return donos
    return frozenset()


def ler_mensagem(argumentos: list[str], raiz_invocacao: Path) -> str:
    if not argumentos:
        return ""
    arquivo = Path(argumentos[0])
    if not arquivo.is_absolute():
        arquivo = raiz_invocacao / argumentos[0]
    if not arquivo.is_file():
        return ""
    return arquivo.read_text(encoding="utf-8", errors="replace").lower()


def main(argv: list[str] | None = None) -> int:
    argumentos = sys.argv[1:] if argv is None else argv
    # Console cp1252 do Windows nao imprime todo caractere que uma falha
    # pode carregar. Saida degrada em vez de estourar, mesmo tratamento
    # dos scripts irmaos.
    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")

    # SPEC-036. git normaliza o cwd do processo pro toplevel do
    # repositorio que disparou o commit antes de invocar qualquer hook,
    # confirmado por teste real na propria SPEC, nunca pela pasta onde
    # este arquivo fisicamente mora.
    raiz_invocacao = Path.cwd()

    topo_bruto = _git(raiz_invocacao, "rev-parse", "--show-toplevel").strip()
    topo = Path(topo_bruto) if topo_bruto else raiz_invocacao

    raiz = resolver_raiz_squad(raiz_invocacao)
    if raiz is None and (RAIZ_SCRIPT / ".squad" / "management" / "DOMINIOS.yaml").is_file():
        # Retaguarda do comportamento anterior a SPEC-036, squad sem
        # .git proprio aninhada num repositorio maior, LEDGER.jsonl nunca
        # aparece acima do cwd real porque a squad fica abaixo dele, so
        # a posicao fisica deste arquivo aponta pra raiz certa nesse
        # caso, SPEC-004.
        raiz = RAIZ_SCRIPT
    if raiz is None:
        print(
            "[FALHA] guarda de staging nao achou o hub, subiu "
            f"{NIVEIS_BUSCA_HUB} pastas a partir de {raiz_invocacao} "
            "procurando .squad/management/LEDGER.jsonl e nao achou. "
            "Confirme que este commit esta sendo feito dentro de um "
            "spoke registrado corretamente, ou que o hub nao foi movido "
            "ou renomeado depois do registro."
        )
        return 1

    brutos = [
        linha
        for linha in _git(raiz_invocacao, "diff", "--cached", "--name-only").splitlines()
        if linha.strip()
    ]
    staged = caminhos_relativos_a_squad(brutos, raiz, topo)
    if not staged:
        return 0

    regras, erro = carregar_regras(raiz)
    if regras is None:
        print(f"[FALHA] guarda de staging sem mapa de dominios, {erro}")
        return 1

    por_dominio: dict[frozenset[str], list[str]] = {}
    for caminho in staged:
        por_dominio.setdefault(donos_do_caminho(caminho, regras), []).append(caminho)

    intersecao: set[str] | None = None
    for donos in por_dominio:
        intersecao = set(donos) if intersecao is None else intersecao & set(donos)
    if intersecao:
        return 0

    mensagem = ler_mensagem(argumentos, raiz_invocacao)
    if any(marcador in mensagem for marcador in MARCADORES):
        return 0
    if em_merge(raiz_invocacao):
        return 0

    sem_dono = por_dominio.get(frozenset(), [])
    if len(por_dominio) == 1 and sem_dono:
        print("[FALHA] staging contem apenas caminho sem dono no DOMINIOS.yaml")
        for caminho in sorted(sem_dono):
            print(f"    {caminho}")
        print(
            "Use o marcador [estrutural] na mensagem ou registre o dominio no "
            "DOMINIOS.yaml."
        )
        return 1

    print("[FALHA] staging cruza dominios de personas diferentes sem marcador")
    grupos = sorted(por_dominio.items(), key=lambda par: ",".join(sorted(par[0])))
    for donos, caminhos in grupos:
        rotulo = ", ".join(sorted(donos)) if donos else "sem dono"
        print(f"  dominio {rotulo}")
        for caminho in sorted(caminhos):
            print(f"    {caminho}")
    print(
        "Adicione [handoff], [intervencao] ou [estrutural] na mensagem, "
        "ou commite por dominio."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
