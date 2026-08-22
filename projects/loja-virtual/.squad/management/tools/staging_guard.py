"""Guarda de staging por dominio.

Hook de commit-msg. Reprova commit cujos arquivos staged cruzam dominios de
personas diferentes sem marcador [handoff], [intervencao] ou [estrutural] na
mensagem. Mecaniza a regra 8.2 da RETROSPECTIVA_DIA_1, que nasceu do incidente
de git add -A engolindo artefatos de outra persona. A regra e puramente
estrutural, nenhuma identidade de persona entra em metadata de commit.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ARQUIVO_DOMINIOS = RAIZ / ".squad" / "management" / "DOMINIOS.yaml"
MARCADORES = ("[handoff]", "[intervencao]", "[estrutural]")

Regras = list[tuple[str, frozenset[str]]]


def _git(*argumentos: str) -> str:
    try:
        resultado = subprocess.run(
            ["git", *argumentos],
            capture_output=True,
            text=True,
            cwd=RAIZ,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        # git ausente do PATH ou trancado, mesmo tratamento dos scripts
        # irmaos, staged fica vazio em vez de estourar traceback cru.
        return ""
    return resultado.stdout


def caminhos_relativos_a_squad(linhas: list[str]) -> list[str]:
    """Normaliza saida de git pra ficar relativa a raiz da squad, RAIZ.

    git diff --cached --name-only sempre devolve caminho relativo ao
    topo do repositorio git fisico, git rev-parse --show-toplevel,
    nunca ao cwd da invocacao. Quando a squad e a propria raiz do
    repositorio, os dois coincidem e nada muda. Quando a squad vive
    aninhada, por exemplo dentro de um monorepo ou de um ambiente de
    teste, sem `.git` proprio, o topo fisico fica acima de RAIZ e todo
    caminho staged vem com um prefixo a mais que nunca bate com os
    prefixos de DOMINIOS.yaml, SPEC-004.
    """
    topo_bruto = _git("rev-parse", "--show-toplevel").strip()
    topo = Path(topo_bruto) if topo_bruto else RAIZ
    try:
        offset = RAIZ.resolve().relative_to(topo.resolve())
    except ValueError:
        offset = Path(".")
    prefixo = "" if str(offset) == "." else str(offset).replace("\\", "/") + "/"

    resultado: list[str] = []
    for linha in linhas:
        linha_norm = linha.replace("\\", "/")
        if not prefixo:
            resultado.append(linha_norm)
        elif linha_norm.startswith(prefixo):
            resultado.append(linha_norm[len(prefixo):])
        # Caminho staged fora da arvore desta squad, outro projeto do
        # mesmo monorepo, fica fora do mapa de dominios desta squad,
        # ignorado aqui de proposito.
    return resultado


def em_merge() -> bool:
    caminho = _git("rev-parse", "--git-path", "MERGE_HEAD").strip()
    if not caminho:
        return False
    candidato = Path(caminho)
    if not candidato.is_absolute():
        candidato = RAIZ / caminho
    return candidato.exists()


def carregar_regras() -> tuple[Regras | None, str | None]:
    """Carrega DOMINIOS.yaml com diagnostico em vez de traceback.

    Duplica o prefixo de leitura que dominios_loader.py tambem oferece
    a squad_validator.py e ledger_validator.py, de proposito, nunca
    importa esse modulo irmao. staging_guard.py precisa continuar
    copiavel como arquivo unico, squad aninhada sem instanciacao
    completa e um cenario real, ver tests/test_staging_guard.py.
    """
    if not ARQUIVO_DOMINIOS.is_file():
        return None, "mapa de dominios ausente em .squad/management/DOMINIOS.yaml"
    try:
        import yaml
    except ImportError:
        return None, "pyyaml ausente, instale requirements-dev.txt"
    try:
        dados = yaml.safe_load(ARQUIVO_DOMINIOS.read_text(encoding="utf-8"))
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


def ler_mensagem(argumentos: list[str]) -> str:
    if not argumentos:
        return ""
    arquivo = Path(argumentos[0])
    if not arquivo.is_absolute():
        arquivo = RAIZ / argumentos[0]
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
    brutos = [linha for linha in _git("diff", "--cached", "--name-only").splitlines() if linha.strip()]
    staged = caminhos_relativos_a_squad(brutos)
    if not staged:
        return 0

    regras, erro = carregar_regras()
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

    mensagem = ler_mensagem(argumentos)
    if any(marcador in mensagem for marcador in MARCADORES):
        return 0
    if em_merge():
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
