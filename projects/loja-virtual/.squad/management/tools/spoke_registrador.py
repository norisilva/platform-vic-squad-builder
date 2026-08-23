"""Registrador deterministico de spoke novo num hub ja instanciado.

SPEC-038, Fluxo 2. Capacidade de Produto, nunca da Fabrica, acionada
pela skill registrar-spoke sob autoridade exclusiva de vic-arch, nunca
por squad-montador nem qualquer agente de agent/. Confirma que a raiz
onde roda e um hub montado, SPEC-040, confirma que o spoke ja existe no
disco como repositorio git proprio, grava as entradas novas em
DOMINIOS.yaml, SPEC-035, instala o hook de guarda no spoke apontando
pro staging_guard.py do hub, SPEC-036, e adiciona o spoke ao
.gitignore do hub. Nunca cria .squad/ nem .claude/ dentro do spoke, o
spoke fica sem configuracao propria por design, ver SPEC-032.

A persona nunca edita DOMINIOS.yaml a mao, toda escrita passa por este
script, mesma disciplina que guardrails-setup ja documenta pros
renderers. A edicao de DOMINIOS.yaml e cirurgica, insercao de linhas
no lugar certo, nunca reescrita do arquivo inteiro via round trip de
pyyaml, pra preservar comentario e formatacao que um humano escreveu.

Uso:
    python .squad/management/tools/spoke_registrador.py --caminho servico-pagamento
    python .squad/management/tools/spoke_registrador.py --caminho servico-pagamento --github-repo-slug acme/servico-pagamento
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dominios_loader import carregar_dominios_yaml  # noqa: E402


def _carregar_squad_validator():
    """Carrega squad_validator.py por caminho explicito em vez de `import
    squad_validator` puro. Um `import` normal fica preso ao nome plano no
    sys.modules global, primeira copia carregada numa sessao de teste
    vence pra sempre, cada copia sintetica em tmp_path de um teste
    diferente compartilharia o mesmo modulo cacheado com RAIZ errado. Uma
    unica sessao de pytest roda todos os testes no mesmo processo, entao
    esse acoplamento e risco real, nao teorico."""
    caminho = Path(__file__).resolve().parent / "squad_validator.py"
    nome_unico = f"squad_validator_via_spoke_registrador_{abs(hash(str(caminho)))}"
    if nome_unico in sys.modules:
        return sys.modules[nome_unico]
    spec = importlib.util.spec_from_file_location(nome_unico, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


squad_validator = _carregar_squad_validator()

RAIZ = Path(__file__).resolve().parents[3]
ARQUIVO_DOMINIOS = RAIZ / ".squad" / "management" / "DOMINIOS.yaml"
ARQUIVO_GITIGNORE = RAIZ / ".gitignore"

RE_NOME_SPOKE = re.compile(r"^[A-Za-z0-9._-]+$")
RE_GITHUB_SLUG = re.compile(r"^[\w.-]+/[\w.-]+$")

MARCADOR_HOOK = "# Gerado por template/.squad/management/tools/spoke_registrador.py, SPEC-038 Fluxo 2."
# cwd do processo no momento em que o hook roda e sempre a raiz do
# proprio spoke, nunca a pasta de onde o humano rodou git commit,
# confirmado por teste real em SPEC-036, "Decisao fechada 1". Spoke e
# sempre filho direto do hub, SPEC-032, entao o caminho relativo pro
# staging_guard.py do hub e sempre um nivel acima, sem excecao.
HOOK_COMMIT_MSG = (
    "#!/bin/sh\n"
    "{marcador}\n"
    "# Reinstale rodando /registrar-spoke de novo, nao editar a mao.\n"
    "set -e\n"
    '"{python}" "../.squad/management/tools/staging_guard.py" "$1"\n'
)


class ErroRegistro(Exception):
    """Falha de validacao ou escrita, mensagem ja formatada como [FALHA]."""


def _falha(mensagem: str) -> ErroRegistro:
    return ErroRegistro(f"[FALHA] {mensagem}")


# --- Checagens de entrada, nenhuma escrita acontece antes de todas passarem ---


def confirmar_nome_spoke(nome_spoke: str) -> str:
    nome = nome_spoke.strip().strip("/")
    if not nome or not RE_NOME_SPOKE.match(nome) or nome in (".", ".."):
        raise _falha(
            f"nome de spoke invalido, {nome_spoke!r}, use so o nome da "
            "subpasta, filha direta do hub, sem barra nem caminho composto"
        )
    return nome


def confirmar_hub(dados: dict) -> None:
    metadata = dados.get("metadata") if isinstance(dados, dict) else None
    topologia = metadata.get("topologia") if isinstance(metadata, dict) else None
    if topologia != "hub":
        raise _falha(
            "registrar spoke exige rodar dentro de um hub, metadata.topologia "
            'de DOMINIOS.yaml nao e "hub" neste diretorio. Rode Fluxo 1 '
            "primeiro, ou confirme que esta sessao abriu na raiz certa, ver "
            "SPEC-032."
        )


def confirmar_spoke_no_disco(nome_spoke: str) -> Path:
    candidato = RAIZ / nome_spoke
    if not candidato.is_dir():
        raise _falha(
            f"pasta do spoke nao existe, {nome_spoke}, clone o repositorio "
            "como subpasta direta do hub antes de registrar"
        )
    if not (candidato / ".git").exists():
        raise _falha(
            f"pasta {nome_spoke} existe mas nao tem .git proprio, spoke "
            "precisa ser um repositorio git real, nunca uma pasta comum"
        )
    if nome_spoke not in squad_validator.detectar_spokes():
        # Inalcancavel se as duas checagens acima ja passaram, .git
        # proprio e o unico criterio de detectar_spokes, guarda extra
        # contra as duas fontes de verdade divergindo no futuro.
        raise _falha(
            f"pasta {nome_spoke} nao reconhecida como spoke por "
            "detectar_spokes, confirme que e filha direta da raiz do hub"
        )
    return candidato


def confirmar_nao_registrado(dados: dict, nome_spoke: str) -> None:
    dominios = dados.get("dominios") if isinstance(dados, dict) else None
    if isinstance(dominios, list):
        prefixo = f"{nome_spoke}/"
        for entrada in dominios:
            if isinstance(entrada, dict) and str(entrada.get("caminho", "")).startswith(prefixo):
                raise _falha(
                    f"spoke {nome_spoke} ja tem entrada em DOMINIOS.yaml, "
                    "rode de novo so depois de remover a entrada existente "
                    "se a intencao e re-registrar"
                )
    metadata = dados.get("metadata") if isinstance(dados, dict) else None
    spokes = metadata.get("spokes") if isinstance(metadata, dict) else None
    if isinstance(spokes, dict) and nome_spoke in spokes:
        raise _falha(f"spoke {nome_spoke} ja tem bloco em metadata.spokes")


def confirmar_slug(github_repo_slug: str | None) -> None:
    if github_repo_slug and not RE_GITHUB_SLUG.match(github_repo_slug):
        raise _falha(
            f"github_repo_slug fora do formato dono/repo, {github_repo_slug!r}"
        )


# --- Edicao cirurgica de DOMINIOS.yaml, nunca round trip de pyyaml ---


def _fim_do_bloco(linhas: list[str], indice_chave: int) -> int:
    """Primeira linha depois do bloco que comeca em indice_chave, a
    primeira linha seguinte sem indentacao, ou o fim do arquivo. Linha em
    branco ou comentario de coluna zero no meio do bloco nao terminam o
    bloco, so uma linha dedentada com conteudo real termina, achado da
    Revisao Ceptica, entrada humana com espacamento de leitura entre
    itens da lista quebrava a insercao pro meio do bloco em vez do fim."""
    indice = indice_chave + 1
    while indice < len(linhas):
        linha = linhas[indice]
        conteudo = linha.strip()
        continuacao = linha.startswith((" ", "\t")) or conteudo == "" or conteudo.startswith("#")
        if not continuacao:
            break
        indice += 1
    return indice


def _achar_linha(linhas: list[str], padrao: str) -> int | None:
    regex = re.compile(padrao)
    for indice, linha in enumerate(linhas):
        if regex.match(linha):
            return indice
    return None


def _quebra_de(linha: str) -> str:
    return "\r\n" if linha.endswith("\r\n") else "\n"


def _indentacao_de(linha: str) -> str:
    """Prefixo de espacos ou tabs no inicio da linha."""
    despida = linha.lstrip(" \t")
    return linha[: len(linha) - len(despida)]


def _indentacao_filhos(linhas: list[str], indice_chave: int, fim: int, fallback: str) -> str:
    """Indentacao usada pelos filhos diretos do bloco que comeca em
    indice_chave, lida da primeira linha com conteudo real dentro do
    bloco, nunca hardcoded. Achado da Revisao Ceptica, DOMINIOS.yaml e
    editado a mao por humano, YAML valido aceita qualquer largura de
    indentacao consistente, nao so dois espacos. fallback cobre bloco
    sem filho nenhum ainda, spokes ou dominios recem criado, chave vazia."""
    for indice in range(indice_chave + 1, fim):
        if linhas[indice].strip():
            return _indentacao_de(linhas[indice])
    return fallback


def inserir_entradas_dominios(texto: str, nome_spoke: str) -> str:
    """Acrescenta as duas entradas padrao do spoke, src/ dono vic-dev,
    tests/ dono vic-qa codono vic-dev, no fim da lista dominios,
    preservando as entradas ja existentes intactas. Indentacao do
    marcador "-" lida do proprio arquivo, a indentacao de continuacao da
    chave dentro do item e sempre o marcador mais dois espacos, largura
    fixa do proprio "- " em YAML, nao depende da largura de passo
    escolhida pelo humano que formatou o arquivo."""
    linhas = texto.splitlines(keepends=True)
    indice_dominios = _achar_linha(linhas, r"^dominios:\s*$")
    if indice_dominios is None:
        raise _falha(
            "DOMINIOS.yaml sem chave dominios de nivel superior, arquivo "
            "fora do formato esperado, edicao cirurgica abortada"
        )
    fim = _fim_do_bloco(linhas, indice_dominios)
    quebra = _quebra_de(linhas[indice_dominios])
    indent_item = _indentacao_filhos(linhas, indice_dominios, fim, "  ")
    indent_chave = indent_item + "  "
    novas = [
        f"{indent_item}- caminho: {nome_spoke}/src/{quebra}",
        f"{indent_chave}dono: vic-dev{quebra}",
        f"{indent_item}- caminho: {nome_spoke}/tests/{quebra}",
        f"{indent_chave}dono: vic-qa{quebra}",
        f"{indent_chave}codonos: [vic-dev]{quebra}",
    ]
    linhas[fim:fim] = novas
    return "".join(linhas)


def inserir_bloco_metadata_spokes(
    texto: str, nome_spoke: str, github_repo_slug: str | None
) -> str:
    """Acrescenta o bloco metadata.spokes.<nome>, criando a chave spokes
    se essa e a primeira vez que um spoke e registrado neste hub, ou
    inserindo mais uma entrada dentro do bloco spokes ja existente. A
    largura de indentacao e sempre lida do proprio arquivo em vez de
    fixada em dois espacos, ver _indentacao_filhos."""
    linhas = texto.splitlines(keepends=True)
    indice_metadata = _achar_linha(linhas, r"^metadata:\s*$")
    if indice_metadata is None:
        raise _falha(
            "DOMINIOS.yaml sem chave metadata de nivel superior, arquivo "
            "fora do formato esperado, edicao cirurgica abortada"
        )
    fim_metadata = _fim_do_bloco(linhas, indice_metadata)
    quebra = _quebra_de(linhas[indice_metadata])
    indent_nivel1 = _indentacao_filhos(linhas, indice_metadata, fim_metadata, "  ")

    indice_spokes = None
    regex_spokes = re.compile(r"^([ \t]*)spokes:\s*$")
    for indice in range(indice_metadata + 1, fim_metadata):
        # Indentacao capturada precisa bater exatamente com a dos outros
        # filhos diretos de metadata, senao uma chave "spokes" nested mais
        # fundo debaixo de outra secao seria confundida com a nossa.
        casamento = regex_spokes.match(linhas[indice])
        if casamento and casamento.group(1) == indent_nivel1:
            indice_spokes = indice
            break

    if indice_spokes is None:
        indent_entrada = indent_nivel1 * 2
    else:
        fim_spokes_atual = _fim_do_bloco(linhas, indice_spokes)
        indent_entrada = _indentacao_filhos(
            linhas, indice_spokes, fim_spokes_atual, indent_nivel1 * 2
        )

    if github_repo_slug:
        bloco_spoke = [
            f"{indent_entrada}{nome_spoke}:{quebra}",
            f'{indent_entrada}{indent_nivel1}github_repo_slug: "{github_repo_slug}"{quebra}',
        ]
    else:
        # Repo slug e opcional, SPEC-038, decisao do dono do repositorio,
        # spoke pode nascer so local sem bloquear o registro. Mapa vazio
        # em vez de omitir a chave, pra distinguir "registrado sem slug
        # ainda" de "nunca registrado", ver SPEC-035. Concatenado em vez
        # de chave aberta duas vezes seguidas dentro do f-string de
        # proposito, esse par de caracteres no fonte deste arquivo
        # dispara o checador de token orfao de squad_instantiator.py,
        # que escaneia todo .py copiado pro alvo.
        bloco_spoke = [f"{indent_entrada}{nome_spoke}: " + "{}" + quebra]

    if indice_spokes is None:
        linhas[fim_metadata:fim_metadata] = [f"{indent_nivel1}spokes:{quebra}", *bloco_spoke]
    else:
        fim_spokes = _fim_do_bloco(linhas, indice_spokes)
        linhas[fim_spokes:fim_spokes] = bloco_spoke

    return "".join(linhas)


def _linha_ignora_spoke(linha: str, spoke: str) -> bool:
    """Duplica squad_validator._linha_ignora_spoke de proposito, mesmo
    criterio de token inteiro apos strip e barra final, nunca substring
    solta, SPEC-040. Duplicado em vez de importado porque e checagem de
    escrita, direcao inversa da checagem de leitura que squad_validator
    ja faz, mais seguro nao acoplar aos dois num simbolo privado
    compartilhado."""
    texto = linha.strip()
    if not texto or texto.startswith("#"):
        return False
    return texto.rstrip("/") == spoke


def garantir_gitignore(nome_spoke: str) -> bool:
    """Devolve True se uma linha nova foi gravada, False se ja existia."""
    texto = ARQUIVO_GITIGNORE.read_text(encoding="utf-8") if ARQUIVO_GITIGNORE.is_file() else ""
    linhas = texto.splitlines()
    if any(_linha_ignora_spoke(linha, nome_spoke) for linha in linhas):
        return False
    novo_texto = texto
    if novo_texto and not novo_texto.endswith("\n"):
        novo_texto += "\n"
    novo_texto += f"{nome_spoke}/\n"
    ARQUIVO_GITIGNORE.write_text(novo_texto, encoding="utf-8")
    return True


# --- Hook de guarda no spoke, SPEC-036 ---


def _resolver_hooks_dir(spoke_dir: Path) -> Path | None:
    """Duplica scripts/pipeline_common.py::_resolver_hooks_dir_do_alvo de
    proposito, nunca importa esse modulo. Este script vive dentro de
    template/.squad/management/tools/, precisa continuar copiavel isolado
    pro disco de uma squad ja instanciada, onde scripts/ da Fabrica nunca
    existe, mesmo raciocinio que ja justifica staging_guard.py duplicar
    carregar_regras em vez de importar dominios_loader.
    """
    topo = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=spoke_dir,
        capture_output=True,
        text=True,
    )
    if topo.returncode != 0:
        return None
    try:
        if Path(topo.stdout.strip()).resolve() != spoke_dir.resolve():
            return None
    except OSError:
        return None
    hooks = subprocess.run(
        ["git", "rev-parse", "--git-path", "hooks"],
        cwd=spoke_dir,
        capture_output=True,
        text=True,
    )
    if hooks.returncode != 0:
        return None
    bruto = hooks.stdout.strip()
    if not bruto:
        return None
    caminho = Path(bruto)
    return caminho if caminho.is_absolute() else (spoke_dir / caminho)


def instalar_hook_guarda(spoke_dir: Path) -> tuple[bool, str]:
    hooks_dir = _resolver_hooks_dir(spoke_dir)
    if hooks_dir is None:
        return (
            False,
            f"{spoke_dir} nao e reconhecido como raiz de repositorio git, "
            "hook de guarda nao instalado",
        )
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "commit-msg"
    if hook_path.exists():
        existente = hook_path.read_text(encoding="utf-8", errors="ignore")
        if MARCADOR_HOOK not in existente:
            return (
                False,
                "commit-msg ja existe no spoke e nao foi gerado por esta "
                "ferramenta, nao sobrescrito",
            )
    conteudo = HOOK_COMMIT_MSG.format(marcador=MARCADOR_HOOK, python=sys.executable)
    with hook_path.open("w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(conteudo)
    try:
        modo_atual = hook_path.stat().st_mode
        os.chmod(hook_path, modo_atual | 0o111)
    except OSError:
        pass
    return True, "commit-msg instalado no spoke, aponta pro staging_guard.py do hub"


# --- Orquestracao ---


def registrar(nome_spoke: str, github_repo_slug: str | None = None) -> list[str]:
    """Executa o Fluxo 2 completo. Nunca escreve nada se qualquer
    checagem de entrada falhar, todas rodam antes da primeira escrita."""
    nome_spoke = confirmar_nome_spoke(nome_spoke)
    confirmar_slug(github_repo_slug)

    dados, erro = carregar_dominios_yaml(RAIZ)
    if dados is None:
        raise _falha(f"nao foi possivel ler DOMINIOS.yaml, {erro}")
    confirmar_hub(dados)
    confirmar_spoke_no_disco(nome_spoke)
    confirmar_nao_registrado(dados, nome_spoke)

    texto_original = ARQUIVO_DOMINIOS.read_text(encoding="utf-8")
    texto_novo = inserir_entradas_dominios(texto_original, nome_spoke)
    texto_novo = inserir_bloco_metadata_spokes(texto_novo, nome_spoke, github_repo_slug)

    # Confere que a edicao cirurgica produziu YAML ainda valido antes de
    # gravar qualquer coisa no disco, nunca deixa DOMINIOS.yaml
    # corrompido pra tras de uma falha de regex.
    import yaml

    try:
        dados_apos = yaml.safe_load(texto_novo)
    except yaml.YAMLError as erro_yaml:
        raise _falha(
            f"edicao produziria YAML invalido, nada foi gravado, {erro_yaml}"
        )
    if not isinstance(dados_apos, dict):
        raise _falha("edicao produziria YAML sem mapa na raiz, nada foi gravado")

    ARQUIVO_DOMINIOS.write_text(texto_novo, encoding="utf-8")
    relatorio = [f"[OK] DOMINIOS.yaml atualizado com entradas de {nome_spoke}"]

    gravou_gitignore = garantir_gitignore(nome_spoke)
    relatorio.append(
        f"[OK] .gitignore ganhou entrada nova pra {nome_spoke}/"
        if gravou_gitignore
        else f"[OK] .gitignore ja ignorava {nome_spoke}/"
    )

    spoke_dir = RAIZ / nome_spoke
    hook_instalado, mensagem_hook = instalar_hook_guarda(spoke_dir)
    relatorio.append(f"{'[OK]' if hook_instalado else '[FALHA]'} {mensagem_hook}")

    return relatorio


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Registra spoke novo num hub ja instanciado, SPEC-038 Fluxo 2"
    )
    parser.add_argument(
        "--caminho",
        required=True,
        help="nome da subpasta do spoke, filha direta do hub",
    )
    parser.add_argument(
        "--github-repo-slug",
        default=None,
        help="dono/repo do spoke no GitHub, opcional",
    )
    argumentos = parser.parse_args(argv)

    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")

    try:
        relatorio = registrar(argumentos.caminho, argumentos.github_repo_slug)
    except ErroRegistro as erro:
        print(str(erro))
        return 1

    for linha in relatorio:
        print(linha)

    print("\n[>>> validacao final, squad_validator]")
    return squad_validator.main(
        [
            "--check",
            "spokes-orfaos",
            "--check",
            "spokes-gitignore",
            "--check",
            "spokes-git",
            "--check",
            "dominios",
        ]
    )


if __name__ == "__main__":
    sys.exit(main())
