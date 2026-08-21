"""Validador deterministico do LEDGER.jsonl.

Blindagem do registro vivo de transito da squad. Agente de persona nunca
escreve o ledger, ele devolve uma linha proposta e a sessao orquestradora
grava. Este modulo e a prova mecanica de que o resultado continua integro,
byte a byte, campo a campo e contra a versao de HEAD.

Nunca estoura excecao por conteudo corrompido. Toda anomalia vira linha
[FALHA] caminho:linha mensagem e codigo de saida 1.

Uso:
    python .squad/management/tools/ledger_validator.py
    python .squad/management/tools/ledger_validator.py --sem-git
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[3]

ARQUIVO_LEDGER = ".squad/management/LEDGER.jsonl"
# Destino do expurgo. Linha movida para ca congela por inteiro, e a uniao
# dos dois arquivos preserva a sequencia completa de ids.
ARQUIVO_MORTO = ".squad/management/LEDGER_ARQUIVO.jsonl"
ARQUIVO_DOMINIOS = ".squad/management/DOMINIOS.yaml"

CAMPOS_OBRIGATORIOS = ("id", "tipo", "status", "de", "para", "data", "titulo")
CAMPOS_OPCIONAIS = ("caminhos", "ref", "detalhe")
CAMPOS_PERMITIDOS = set(CAMPOS_OBRIGATORIOS) | set(CAMPOS_OPCIONAIS)
# Linha gravada e historia. Status muda, caminhos acompanham renomeacao de
# arquivo, ref e detalhe podem ganhar contexto. O resto nunca muda.
CAMPOS_IMUTAVEIS = ("tipo", "de", "para", "data", "titulo")

TIPOS_VALIDOS = {"handoff", "intervencao", "barragem", "decisao", "checkpoint"}
STATUS_VALIDOS = {"aberto", "em-execucao", "fechado", "obsoleto"}
# Linha fechada ou obsoleta e registro do passado, isenta da checagem de
# existencia de caminho. Linha viva precisa apontar para arquivo real.
STATUS_COM_CAMINHO_VIVO = {"aberto", "em-execucao"}
ATORES_EXTRAS = {"squad", "humano"}
SUFIXO_PLANEJADO = " (planejado)"

RE_ID = re.compile(r"^SQ-(\d{3})$")
# Forma canonica exigida antes do calendario. strptime sozinho aceita mes e
# dia sem zero a esquerda, e data e campo imutavel depois de chegar a HEAD.
RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")

BOM_UTF8 = b"\xef\xbb\xbf"


def _falha(numero: int, mensagem: str, arquivo: str = ARQUIVO_LEDGER) -> str:
    return f"[FALHA] {arquivo}:{numero} {mensagem}"


def validar_bytes(bruto: bytes) -> tuple[list[str], list[str]]:
    """Camada de bytes. Devolve as falhas e as linhas decodificadas."""
    falhas: list[str] = []
    if bruto.startswith(BOM_UTF8):
        falhas.append(_falha(1, "arquivo comeca com BOM UTF-8"))
        bruto = bruto[len(BOM_UTF8) :]
    if bruto and not bruto.endswith(b"\n"):
        falhas.append(_falha(bruto.count(b"\n") + 1, "arquivo sem newline final"))
    linhas: list[str] = []
    for numero, linha_bruta in enumerate(bruto.split(b"\n"), start=1):
        if linha_bruta.endswith(b"\r"):
            falhas.append(_falha(numero, "fim de linha CRLF, o ledger e LF puro"))
            linha_bruta = linha_bruta[:-1]
        elif b"\r" in linha_bruta:
            falhas.append(_falha(numero, "retorno de carro no meio da linha"))
        try:
            linha = linha_bruta.decode("utf-8")
        except UnicodeDecodeError as erro:
            falhas.append(
                _falha(numero, f"bytes fora de UTF-8 na coluna {erro.start + 1}")
            )
            linha = linha_bruta.decode("utf-8", errors="replace")
        if linha and not linha.isascii():
            caractere = next(c for c in linha if ord(c) > 0x7F)
            falhas.append(
                _falha(numero, f"caractere fora de ASCII, {ascii(caractere)}")
            )
        linhas.append(linha)
    if linhas and linhas[-1] == "":
        linhas.pop()
    return falhas, linhas


def validar_itens(
    linhas: list[str], atores: set[str], raiz: Path
) -> tuple[list[str], dict[str, dict[str, Any]], dict[str, int]]:
    """Camada de estrutura. Devolve falhas, itens por id e linha de cada id."""
    falhas: list[str] = []
    itens: dict[str, dict[str, Any]] = {}
    posicoes: dict[str, int] = {}
    for numero, linha in enumerate(linhas, start=1):
        if not linha.strip():
            falhas.append(_falha(numero, "linha em branco no meio do ledger"))
            continue
        try:
            decodificado = json.loads(linha)
        except json.JSONDecodeError as erro:
            falhas.append(_falha(numero, f"JSON invalido, {erro.msg}"))
            continue
        if not isinstance(decodificado, dict):
            falhas.append(_falha(numero, "linha nao e um objeto JSON"))
            continue
        item: dict[str, Any] = decodificado
        for campo in sorted(set(item) - CAMPOS_PERMITIDOS):
            falhas.append(_falha(numero, f"campo desconhecido, {campo}"))
        # Acento escapado como \uNNNN passa na camada de bytes, entao o
        # valor decodificado tambem precisa ser ASCII puro.
        for campo, valor in item.items():
            elementos = valor if isinstance(valor, list) else [valor]
            for elemento in elementos:
                if isinstance(elemento, str) and not elemento.isascii():
                    falhas.append(
                        _falha(
                            numero,
                            f"valor com caractere fora de ASCII no campo {campo}",
                        )
                    )
        for campo in CAMPOS_OBRIGATORIOS:
            if campo not in item:
                falhas.append(_falha(numero, f"campo obrigatorio ausente, {campo}"))
            elif not isinstance(item[campo], str) or not item[campo].strip():
                falhas.append(
                    _falha(numero, f"campo obrigatorio vazio ou nao textual, {campo}")
                )
        identificador = item.get("id")
        if isinstance(identificador, str) and identificador.strip():
            if not RE_ID.match(identificador):
                falhas.append(
                    _falha(numero, f"id fora do padrao SQ-NNN, {identificador}")
                )
            elif identificador in posicoes:
                falhas.append(
                    _falha(
                        numero,
                        f"id duplicado, {identificador} ja usado na linha "
                        f"{posicoes[identificador]}, resolva o merge",
                    )
                )
            else:
                posicoes[identificador] = numero
                itens[identificador] = item
        tipo = item.get("tipo")
        if isinstance(tipo, str) and tipo.strip() and tipo not in TIPOS_VALIDOS:
            falhas.append(_falha(numero, f"tipo invalido, {tipo}"))
        status = item.get("status")
        if isinstance(status, str) and status.strip() and status not in STATUS_VALIDOS:
            falhas.append(_falha(numero, f"status invalido, {status}"))
        data = item.get("data")
        if isinstance(data, str) and data.strip():
            if not RE_DATA.match(data):
                falhas.append(_falha(numero, f"data fora do padrao AAAA-MM-DD, {data}"))
            else:
                try:
                    datetime.strptime(data, "%Y-%m-%d")
                except ValueError:
                    falhas.append(
                        _falha(numero, f"data invalida no calendario, {data}")
                    )
        for campo in ("de", "para"):
            ator = item.get(campo)
            if isinstance(ator, str) and ator.strip() and atores and ator not in atores:
                falhas.append(_falha(numero, f"{campo} desconhecido, {ator}"))
        for campo in ("ref", "detalhe"):
            if campo in item and not isinstance(item[campo], str):
                falhas.append(_falha(numero, f"campo {campo} nao e texto"))
        caminhos = item.get("caminhos")
        if caminhos is None:
            continue
        if not isinstance(caminhos, list):
            falhas.append(_falha(numero, "caminhos nao e uma lista"))
            continue
        for caminho in caminhos:
            if not isinstance(caminho, str) or not caminho.strip():
                falhas.append(
                    _falha(numero, "entrada de caminhos vazia ou nao textual")
                )
                continue
            if caminho.endswith(SUFIXO_PLANEJADO):
                continue
            if status in STATUS_COM_CAMINHO_VIVO and not (raiz / caminho).exists():
                falhas.append(
                    _falha(
                        numero,
                        f"caminho citado nao existe em item vivo, {caminho}",
                    )
                )
    return falhas, itens, posicoes


def validar_sequencia(itens: dict[str, dict[str, Any]]) -> list[str]:
    """Ids formam sequencia continua de SQ-001 ate o maior id."""
    numeros = sorted(
        int(casamento.group(1))
        for identificador in itens
        if (casamento := RE_ID.match(identificador)) is not None
    )
    if not numeros:
        return []
    faltantes = sorted(set(range(1, numeros[-1] + 1)) - set(numeros))
    if not faltantes:
        return []
    listagem = ", ".join(f"SQ-{numero:03d}" for numero in faltantes)
    return [_falha(1, f"sequencia com buraco, faltam {listagem}")]


def carregar_texto_head(
    raiz: Path, base: str = "HEAD", arquivo: str = ARQUIVO_LEDGER
) -> str | None:
    """Versao do arquivo na base git. None quando git ou o arquivo nao estao la."""
    try:
        processo = subprocess.run(
            ["git", "show", f"{base}:{arquivo}"],
            cwd=raiz,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if processo.returncode != 0:
        return None
    return processo.stdout.decode("utf-8", errors="replace")


def validar_contra_head(
    texto_head: str,
    itens: dict[str, dict[str, Any]],
    posicoes: dict[str, int],
    itens_arquivo: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    """Disciplina de append. Linha de HEAD nao some e nao muda o nucleo.

    Sumico do ledger vivo e legal somente quando a linha reaparece no
    arquivo morto com o nucleo imutavel intacto, o caminho do expurgo.
    """
    falhas: list[str] = []
    arquivados = itens_arquivo or {}
    for linha in texto_head.splitlines():
        if not linha.strip():
            continue
        try:
            antigo = json.loads(linha)
        except json.JSONDecodeError:
            continue
        if not isinstance(antigo, dict):
            continue
        identificador = antigo.get("id")
        if not isinstance(identificador, str) or not RE_ID.match(identificador):
            continue
        atual = itens.get(identificador)
        if atual is None:
            arquivado = arquivados.get(identificador)
            if arquivado is None:
                falhas.append(
                    _falha(
                        1,
                        f"{identificador} existe em HEAD e sumiu da arvore, "
                        "delecao de linha e proibida",
                    )
                )
                continue
            for campo in CAMPOS_IMUTAVEIS:
                if antigo.get(campo) != arquivado.get(campo):
                    falhas.append(
                        _falha(
                            1,
                            f"campo imutavel alterado em {identificador}, {campo}",
                            ARQUIVO_MORTO,
                        )
                    )
            continue
        numero = posicoes.get(identificador, 1)
        for campo in CAMPOS_IMUTAVEIS:
            if antigo.get(campo) != atual.get(campo):
                falhas.append(
                    _falha(
                        numero,
                        f"campo imutavel alterado em {identificador}, {campo}",
                    )
                )
    return falhas


def validar_arquivo_morto_contra_head(
    texto_head: str, itens_arquivo: dict[str, dict[str, Any]]
) -> list[str]:
    """Arquivo morto e congelado. Linha commitada nao muda e nao some."""
    falhas: list[str] = []
    for linha in texto_head.splitlines():
        if not linha.strip():
            continue
        try:
            antigo = json.loads(linha)
        except json.JSONDecodeError:
            continue
        if not isinstance(antigo, dict):
            continue
        identificador = antigo.get("id")
        if not isinstance(identificador, str) or not RE_ID.match(identificador):
            continue
        atual = itens_arquivo.get(identificador)
        if atual is None:
            falhas.append(
                _falha(
                    1,
                    f"linha do arquivo morto removida, {identificador}",
                    ARQUIVO_MORTO,
                )
            )
        elif atual != antigo:
            falhas.append(
                _falha(
                    1,
                    f"linha do arquivo morto alterada, {identificador}",
                    ARQUIVO_MORTO,
                )
            )
    return falhas


def _validar_ledger(
    raiz: Path,
    atores: set[str],
    comparar_head: bool,
    base_git: str,
) -> list[str]:
    arquivo = raiz / ARQUIVO_LEDGER
    if not arquivo.is_file():
        return [_falha(1, "ledger ausente")]
    falhas, linhas = validar_bytes(arquivo.read_bytes())
    falhas_itens, itens, posicoes = validar_itens(linhas, atores, raiz)
    falhas.extend(falhas_itens)
    itens_arquivo: dict[str, dict[str, Any]] = {}
    posicoes_arquivo: dict[str, int] = {}
    arquivo_morto = raiz / ARQUIVO_MORTO
    if arquivo_morto.is_file():
        falhas_morto, linhas_morto = validar_bytes(arquivo_morto.read_bytes())
        falhas_itens_morto, itens_arquivo, posicoes_arquivo = validar_itens(
            linhas_morto, atores, raiz
        )
        # As camadas puras rotulam com o caminho do ledger vivo e o rotulo e
        # sempre o primeiro trecho da mensagem, entao a troca unica e segura.
        falhas.extend(
            falha.replace(ARQUIVO_LEDGER, ARQUIVO_MORTO, 1)
            for falha in falhas_morto + falhas_itens_morto
        )
        for identificador, item in sorted(itens_arquivo.items()):
            if item.get("status") in STATUS_COM_CAMINHO_VIVO:
                falhas.append(
                    _falha(
                        posicoes_arquivo.get(identificador, 1),
                        f"linha com status vivo no arquivo morto, {identificador}",
                        ARQUIVO_MORTO,
                    )
                )
        for identificador in sorted(set(itens) & set(itens_arquivo)):
            falhas.append(
                _falha(
                    posicoes.get(identificador, 1),
                    f"id presente no ledger vivo e no arquivo morto, {identificador}",
                )
            )
    falhas.extend(validar_sequencia({**itens_arquivo, **itens}))
    if comparar_head:
        texto_head = carregar_texto_head(raiz, base_git)
        if texto_head is not None:
            falhas.extend(
                validar_contra_head(texto_head, itens, posicoes, itens_arquivo)
            )
        texto_head_morto = carregar_texto_head(raiz, base_git, ARQUIVO_MORTO)
        if texto_head_morto is not None:
            falhas.extend(
                validar_arquivo_morto_contra_head(texto_head_morto, itens_arquivo)
            )
    return falhas


def validar_ledger(
    raiz: Path | None = None,
    atores: set[str] | None = None,
    comparar_head: bool = True,
    base_git: str = "HEAD",
) -> list[str]:
    """Roda todas as camadas e devolve a lista de falhas.

    Contrato de nunca estourar. Bug interno vira falha reportada, o hook
    e o CI nunca caem por traceback deste modulo.
    """
    try:
        return _validar_ledger(
            raiz if raiz is not None else RAIZ,
            atores or set(),
            comparar_head,
            base_git,
        )
    except Exception as erro:
        return [_falha(1, f"erro interno do validador, {type(erro).__name__}, {erro}")]


def atores_do_mapa(dados: object) -> tuple[set[str], str | None]:
    """Roster a partir do conteudo ja carregado do mapa de dominios.

    Fonte unica da montagem de atores, usada pela CLI daqui e pelo
    squad_validator. Nunca estoura, entrada malformada vira aviso.
    """
    if not isinstance(dados, dict):
        return set(), "mapa de dominios indisponivel"
    personas = dados.get("personas")
    if not isinstance(personas, list):
        return set(), "lista personas ausente no mapa de dominios"
    if not all(isinstance(persona, str) for persona in personas):
        return set(), "persona nao textual no mapa de dominios"
    return set(personas) | ATORES_EXTRAS, None


def carregar_atores(raiz: Path) -> tuple[set[str], str | None]:
    """Roster de atores do mapa de dominios, com aviso quando indisponivel."""
    arquivo = raiz / ARQUIVO_DOMINIOS
    if not arquivo.is_file():
        return set(), "mapa de dominios ausente"
    try:
        import yaml
    except ImportError:
        return set(), "pyyaml ausente, instale requirements-dev.txt"
    try:
        dados = yaml.safe_load(arquivo.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError):
        return set(), "mapa de dominios ilegivel, exija UTF-8"
    except yaml.YAMLError as erro:
        return set(), f"YAML invalido, {erro}"
    return atores_do_mapa(dados)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validador deterministico do ledger")
    parser.add_argument(
        "--sem-git",
        action="store_true",
        help="pula a comparacao com a versao base do git",
    )
    parser.add_argument(
        "--base",
        default="HEAD",
        help="ref git usada na checagem de append-only, padrao HEAD",
    )
    argumentos = parser.parse_args(argv)
    # Console cp1252 do Windows nao imprime todo caractere que uma falha
    # pode carregar. Saida degrada em vez de estourar.
    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")
    falhas: list[str] = []
    try:
        atores, aviso = carregar_atores(RAIZ)
        if aviso:
            falhas.append(_falha(1, f"de e para nao validados, {aviso}"))
        falhas.extend(
            validar_ledger(
                RAIZ,
                atores,
                comparar_head=not argumentos.sem_git,
                base_git=argumentos.base,
            )
        )
    except Exception as erro:
        falhas.append(
            _falha(1, f"erro interno do validador, {type(erro).__name__}, {erro}")
        )
    if falhas:
        for linha in falhas:
            print(linha)
        return 1
    print("[OK] ledger integro")
    return 0


if __name__ == "__main__":
    sys.exit(main())
