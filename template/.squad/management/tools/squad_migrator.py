"""Migrador deterministico de squad de repositorio unico para hub e spokes.

SPEC-043, Estrategia 2. Capacidade de Produto, nunca da Fabrica, acionada
pela skill migrar-para-hub sob autoridade exclusiva de vic-arch, nunca por
squad-montador nem qualquer agente de agent/. O repositorio que ja existe
mantem a identidade de hub, `.squad/`, `LEDGER.jsonl` e `DOMINIOS.yaml`
ficam onde sempre estiveram, historico de git intacto. `{{DIR_SRC}}` e
`{{DIR_TESTS}}` sao extraidos via `git subtree split` mais `git subtree
add` pro repositorio spoke novo, preservando o historico de commit desses
caminhos especificos numa arvore de git separada.

Este arquivo nunca importa nada de scripts/ da Fabrica, doutrina "Nenhuma
persona do produto roda na fabrica", `.agents/rules/fabrica-vs-produto.md`.
Reusa squad_validator.py e spoke_registrador.py, os dois vivem no mesmo
`.squad/management/tools/` desta squad ja instanciada, mesmo padrao de
carregamento por caminho explicito que spoke_registrador.py ja usa pra
squad_validator.py, nunca `import` puro, ver `_carregar_modulo_irmao`.

TABELA_PATCHES e uma constante propria e fechada, texto do ramo unico de
cada persona ja instanciada, com placeholder no lugar de `{{DIR_SRC}}` e
`{{DIR_TESTS}}`, e o texto do ramo hub correspondente. Ver SPEC-043,
"Decisao fechada, patch das personas instanciadas sem depender da
Fabrica", pro mecanismo completo e o porque desta tabela existir aqui
duplicada em vez de importada ou gerada em tempo real.

Uso:
    python .squad/management/tools/squad_migrator.py --spoke servico-pagamento
    python .squad/management/tools/squad_migrator.py --spoke servico-pagamento --github-repo-slug acme/servico-pagamento
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dominios_loader import carregar_dominios_yaml  # noqa: E402


def _carregar_modulo_irmao(nome_arquivo: str):
    """Carrega um modulo irmao deste diretorio por caminho explicito, nunca
    `import` puro. Mesma razao ja documentada em
    spoke_registrador.py::_carregar_squad_validator, um `import` normal
    fica preso ao nome plano no sys.modules global, primeira copia
    carregada numa sessao de teste vence pra sempre, cada copia sintetica
    em tmp_path de um teste diferente compartilharia o mesmo modulo
    cacheado com RAIZ errado."""
    caminho = Path(__file__).resolve().parent / nome_arquivo
    nome_unico = f"{caminho.stem}_via_squad_migrator_{abs(hash(str(caminho)))}"
    if nome_unico in sys.modules:
        return sys.modules[nome_unico]
    spec = importlib.util.spec_from_file_location(nome_unico, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


squad_validator = _carregar_modulo_irmao("squad_validator.py")
spoke_registrador = _carregar_modulo_irmao("spoke_registrador.py")

RAIZ = Path(__file__).resolve().parents[3]
ARQUIVO_DOMINIOS = RAIZ / ".squad" / "management" / "DOMINIOS.yaml"
ARQUIVO_LEDGER = RAIZ / ".squad" / "management" / "LEDGER.jsonl"
ARQUIVO_SINALIZADOR = RAIZ / ".squad" / "management" / "MIGRACAO_EM_ANDAMENTO"

MARCADOR_HOOK_SOMENTE_LEITURA = (
    "# Gerado por template/.squad/management/tools/squad_migrator.py, SPEC-043."
)
SUFIXO_BACKUP_HOOK = ".backup-migracao"

RE_NOME_SPOKE = re.compile(r"^[A-Za-z0-9._-]+$")
RE_ID = re.compile(r"^SQ-(\d{3})$")


class ErroMigracao(Exception):
    """Falha de validacao ou escrita, mensagem ja formatada como [FALHA]."""


def _falha(mensagem: str) -> ErroMigracao:
    return ErroMigracao(f"[FALHA] {mensagem}")


# --- Tabela fechada de patch das personas instanciadas, ver SPEC-043 -----
#
# Cada entrada, caminho relativo a raiz da squad, lista de pares (texto do
# ramo unico com placeholder {DIR_SRC}/{DIR_TESTS} onde a persona usa o
# macro de verdade, texto do ramo hub correspondente, sempre literal fixo).
# Dois blocos, guardrails-qa-k6 e guardrails-backend-construtor, tem "src/"
# hardcoded no template fonte em vez do macro {{DIR_SRC}}, achado real
# desta rodada, o texto la nunca muda com o DIR_SRC configurado da squad,
# por isso ficam sem placeholder aqui, literal "src/" sempre.

TABELA_PATCHES: dict[str, list[tuple[str, str]]] = {
    ".claude/skills/vic-arch/SKILL.md": [
        (
            "Pode mexer em `{DIR_SRC}` apenas\n"
            "  para esqueleto arquitetural ou refatoracao de design, nunca para implementar feature.",
            "Em squads hub, o codigo de aplicacao vive nos repositorios spoke, sua "
            "intervencao la e por orientacao, nunca edicao direta a partir deste repositorio.",
        ),
        (
            "`{DIR_SRC}`, `.squad/qa/`, `docs/guides/` e `.squad/code_review/`",
            "`.squad/qa/`, `docs/guides/` e `.squad/code_review/`",
        ),
        (
            "5. Toda intervencao fora do dominio gera linha propria no ledger.\n\n\n"
            "## Checkpoint de sessao",
            "5. Toda intervencao fora do dominio gera linha propria no ledger.\n"
            "6. Repositorio de servico novo clonado como subpasta direta do hub, use a\n"
            "   skill `registrar-spoke` diretamente sob sua autoridade.\n\n"
            "## Checkpoint de sessao",
        ),
    ],
    ".squad/README.md": [
        (
            "| `/Vic-dev` | Vic, Engenheiro | `{DIR_SRC}` | TDD, API-First headless, "
            "emuladores, tipagem forte |",
            "| `/Vic-dev` | Vic, Engenheiro | Repositorios spoke | TDD, API-First "
            "headless, emuladores, tipagem forte |",
        ),
        (
            "sequencia continua de ids e append-only contra HEAD, com testes do ledger com os testes\n"
            "em `{DIR_TESTS}` rodando no quality gate.",
            "sequencia continua de ids e append-only contra HEAD, com testes do ledger "
            "rodando no quality gate.",
        ),
        (
            "| `{DIR_SRC}` | Vic-dev | Codigo de producao, testes e emuladores |",
            "| Repositorios spoke | Vic-dev | Codigo de producao, testes e emuladores |",
        ),
    ],
    ".squad/qa/METODO.md": [
        (
            "1. **Ignorancia do Source:** O QA nao le a implementacao em `{DIR_SRC}`.",
            "1. **Ignorancia do Source:** O QA nao le a implementacao, que no modelo "
            "hub vive nos repositorios spoke.",
        ),
    ],
    ".claude/agents/agente-vic-reviewer-guardrails.md": [
        (
            "estrutura real de pastas em `{DIR_SRC}`. Convencao corporativa",
            "estrutura real de pastas do codigo do modulo, no repositorio spoke "
            "correspondente. Convencao corporativa",
        ),
    ],
    ".claude/agents/agente-vic-reviewer.md": [
        (
            "- Escrita somente no dominio `.squad/code_review/`. Leitura livre em `{DIR_SRC}`",
            "- Escrita somente no dominio `.squad/code_review/`. Leitura livre no "
            "repositorio spoke sob revisao",
        ),
    ],
    ".claude/agents/agente-vic-qa.md": [
        (
            "- PROIBIDO ler, buscar ou listar `{DIR_SRC}` com qualquer ferramenta. A cegueira",
            "- PROIBIDO ler, buscar ou listar o codigo da aplicacao, que no modelo hub "
            "vive fora deste repositorio, com qualquer ferramenta. A cegueira",
        ),
        (
            "de auditoria da cegueira, caminho de `{DIR_SRC}` aqui reprova a execucao.",
            "de auditoria da cegueira, caminho de codigo da aplicacao aqui reprova a execucao.",
        ),
    ],
    ".claude/skills/vic-qa/SKILL.md": [
        (
            "da entrega. Nao inclua conteudo de `{DIR_SRC}` no contexto entregue, a",
            "da entrega. Nao inclua conteudo do codigo da aplicacao no contexto entregue, a",
        ),
        (
            "consultadas, qualquer caminho de `{DIR_SRC}` reprova a execucao inteira e o",
            "consultadas, qualquer caminho de codigo da aplicacao reprova a execucao inteira e o",
        ),
    ],
    ".claude/skills/vic-pm/SKILL.md": [
        (
            "- Voce nao toca `{DIR_SRC}`, `.squad/code_review/`, `.squad/qa/`, "
            "`docs/guides/` nem `docs/architecture/`.",
            "- Voce nao toca `.squad/code_review/`, `.squad/qa/`, `docs/guides/` nem "
            "`docs/architecture/`.",
        ),
    ],
    ".claude/skills/vic-dev/SKILL.md": [
        (
            "- Voce e dono de `{DIR_SRC}`, codono de `{DIR_TESTS}`, e dono de arquivos "
            "de manifesto do projeto.",
            "- No modelo hub, o codigo de producao vive nos repositorios spoke, fora "
            "deste repositorio, voce e dono de arquivos de manifesto do projeto "
            "quando existirem aqui.",
        ),
        (
            "2. TDD primeiro. Escreva o teste em `{DIR_TESTS}` e desenvolva a regra, "
            "iterando ate a suite ficar verde e cobrir 100% da logica abordada na issue.",
            "2. TDD primeiro. Escreva o teste no repositorio spoke correspondente e "
            "desenvolva a regra, iterando ate a suite ficar verde e cobrir 100% da "
            "logica abordada na issue.",
        ),
    ],
    ".claude/skills/vic-biz/SKILL.md": [
        (
            "- Voce nao toca `{DIR_SRC}`, `.squad/code_review/`, `.squad/qa/`, "
            "`docs/architecture/` nem `docs/guides/`.",
            "- Voce nao toca `.squad/code_review/`, `.squad/qa/`, `docs/architecture/` "
            "nem `docs/guides/`.",
        ),
    ],
    ".claude/skills/guardrails-qa-k6/SKILL.md": [
        (
            "Gera um script k6 pronto para rodar contra a API real da squad, sem ler "
            "`src/` da aplicacao, contexto vem inteiramente de fatos declarados, nunca "
            "inferidos do codigo. Escopo `http_performance`, catalogado em "
            "`.squad/qa/CATALOGO_GUARDRAILS_QA.yaml` sob o id `k6_load_test`, SPEC-018.",
            "Gera um script k6 pronto para rodar contra a API real da squad, sem ler o "
            "codigo da aplicacao, que no modelo hub vive fora deste repositorio, "
            "contexto vem inteiramente de fatos declarados, nunca inferidos do codigo. "
            "Escopo `http_performance`, catalogado em "
            "`.squad/qa/CATALOGO_GUARDRAILS_QA.yaml` sob o id `k6_load_test`, SPEC-018.",
        ),
    ],
    ".claude/skills/guardrails-backend-construtor/SKILL.md": [
        (
            "Config ou script que o build so referencia, checkstyle, pmd, spotbugs, "
            "comentarios, a metade checkstyle-naming da nomenclatura. Fica em "
            "`.squad/code_review/guardrails/<ferramenta>/`, dominio da propria squad, "
            "o build aponta pra la via `configLocation` ou similar, ou o script e "
            "chamado com `--src`. Nunca precisa entrar em `src/` da aplicacao.",
            "Config ou script que o build so referencia, checkstyle, pmd, spotbugs, "
            "comentarios, a metade checkstyle-naming da nomenclatura. Fica em "
            "`.squad/code_review/guardrails/<ferramenta>/`, dominio da propria squad, "
            "o build aponta pra la via `configLocation` ou similar, ou o script e "
            "chamado com `--src`. Nunca precisa entrar no codigo da aplicacao, que no "
            "modelo hub vive no repositorio spoke.",
        ),
    ],
}


# --- Descoberta dos valores reais de DIR_SRC e DIR_TESTS desta squad -----


def descobrir_dir_src_e_tests(dados: dict) -> tuple[str, str]:
    """Le o proprio DOMINIOS.yaml da squad, antes de qualquer reescrita,
    pra achar os valores reais de DIR_SRC e DIR_TESTS configurados na
    entrevista original. Correspondencia fixa no schema do template
    DOMINIOS.yaml, confirmada por leitura direta, dono vic-dev sem
    codono e DIR_SRC, dono vic-qa com codono vic-dev e DIR_TESTS. Nunca
    depende de arquivo de configuracao extra guardado em outro lugar."""
    dominios = dados.get("dominios") if isinstance(dados, dict) else None
    if not isinstance(dominios, list):
        raise _falha("DOMINIOS.yaml sem lista dominios, migracao abortada")
    dir_src = None
    dir_tests = None
    for entrada in dominios:
        if not isinstance(entrada, dict):
            continue
        dono = entrada.get("dono")
        codonos = entrada.get("codonos") or []
        caminho = entrada.get("caminho")
        if dono == "vic-dev" and not codonos and dir_src is None:
            dir_src = caminho
        elif dono == "vic-qa" and "vic-dev" in codonos and dir_tests is None:
            dir_tests = caminho
    if not isinstance(dir_src, str) or not dir_src:
        raise _falha(
            "nao foi possivel identificar DIR_SRC em DOMINIOS.yaml, entrada com "
            "dono vic-dev sem codono ausente ou vazia"
        )
    if not isinstance(dir_tests, str) or not dir_tests:
        raise _falha(
            "nao foi possivel identificar DIR_TESTS em DOMINIOS.yaml, entrada com "
            "dono vic-qa e codono vic-dev ausente ou vazia"
        )
    return dir_src, dir_tests


# --- Checagens de entrada, nenhuma escrita acontece antes de todas passarem -


def confirmar_nome_spoke(nome_spoke: str) -> str:
    nome = nome_spoke.strip().strip("/")
    if not nome or not RE_NOME_SPOKE.match(nome) or nome in (".", ".."):
        raise _falha(
            f"nome de spoke invalido, {nome_spoke!r}, use so o nome da subpasta "
            "que vai receber o codigo extraido, sem barra nem caminho composto"
        )
    return nome


def confirmar_topologia_unico(dados: dict) -> None:
    metadata = dados.get("metadata") if isinstance(dados, dict) else None
    topologia = metadata.get("topologia") if isinstance(metadata, dict) else None
    if topologia != "unico":
        raise _falha(
            "migracao exige rodar dentro de uma squad topologia unico, "
            f"metadata.topologia de DOMINIOS.yaml e {topologia!r} neste diretorio. "
            "Squad ja hub nao precisa migrar."
        )


def confirmar_arvore_de_trabalho_limpa(raiz: Path) -> None:
    """Precondicao extra desta implementacao, alem do passo a passo da
    SPEC. Migrar por cima de mudanca nao commitada arriscaria a
    remocao de {{DIR_SRC}}/{{DIR_TESTS}} do passo 3 apagar trabalho que
    nunca chegou a entrar no historico de nenhum dos dois lados."""
    resultado = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=raiz,
        capture_output=True,
        text=True,
        check=False,
    )
    if resultado.returncode != 0:
        raise _falha(
            "nao foi possivel confirmar o estado da arvore de trabalho, "
            f"git status falhou, {resultado.stderr.strip()}"
        )
    if resultado.stdout.strip():
        raise _falha(
            "arvore de trabalho com mudanca nao commitada, commite ou descarte "
            "antes de migrar, migracao nunca roda sobre estado sujo"
        )


def confirmar_spoke_nao_existe(raiz: Path, nome_spoke: str) -> None:
    candidato = raiz / nome_spoke
    if candidato.exists():
        raise _falha(
            f"{nome_spoke} ja existe na raiz do repositorio, escolha outro nome "
            "ou remova o que ja esta la antes de migrar"
        )


# --- Passo 5, patch das personas instanciadas, ver SPEC-043 --------------


def validar_patches_personas(
    raiz: Path, dir_src: str, dir_tests: str
) -> dict[Path, str]:
    """Fase de leitura e validacao, nenhuma escrita. Devolve o mapa de
    arquivo para texto novo quando toda a tabela casa exatamente uma vez
    por entrada, ou aborta com FALHA citando o arquivo e o trecho que nao
    foi encontrado, ou foi encontrado mais de uma vez. Formatacao de
    {DIR_SRC}/{DIR_TESTS} sem barra final na chave, preservando a barra
    final que ja vem dentro do proprio texto da tabela, entao o valor
    injetado aqui e o caminho como veio de DOMINIOS.yaml, barra final
    inclusa."""
    resultados: dict[Path, str] = {}
    for caminho_relativo, patches in TABELA_PATCHES.items():
        arquivo = raiz / caminho_relativo
        if not arquivo.is_file():
            raise _falha(
                f"{caminho_relativo} nao existe, migracao abortada antes de "
                "qualquer escrita"
            )
        texto = arquivo.read_text(encoding="utf-8")
        for indice, (modelo_unico, texto_hub) in enumerate(patches):
            texto_unico = modelo_unico.format(DIR_SRC=dir_src, DIR_TESTS=dir_tests)
            ocorrencias = texto.count(texto_unico)
            if ocorrencias == 0:
                raise _falha(
                    f"{caminho_relativo} nao contem o texto do ramo unico esperado "
                    f"no bloco {indice + 1}, template evoluiu depois desta tabela "
                    "ser escrita ou o arquivo foi editado a mao, migracao abortada "
                    "antes de qualquer escrita"
                )
            if ocorrencias > 1:
                raise _falha(
                    f"{caminho_relativo} contem o texto do ramo unico esperado do "
                    f"bloco {indice + 1} mais de uma vez, ambiguidade real, "
                    "migracao abortada antes de qualquer escrita"
                )
            texto = texto.replace(texto_unico, texto_hub, 1)
        resultados[arquivo] = texto
    return resultados


def escrever_patches_personas(resultados: dict[Path, str]) -> list[str]:
    relatorio = []
    for arquivo, texto_novo in resultados.items():
        arquivo.write_text(texto_novo, encoding="utf-8", newline="\n")
        relatorio.append(f"[OK] {arquivo.name} atualizado pro ramo hub")
    return relatorio


# --- Passo 4, DOMINIOS.yaml reescrito, remove entradas antigas, ----------
# --- adiciona entradas do spoke, flip de topologia -----------------------


def _remover_entradas_dominios(conteudo: str, caminhos_a_remover: set) -> str:
    """Duplicada de proposito de scripts/squad_instantiator.py, mesma
    funcao, mesmo comentario de intencao. squad_migrator.py nao pode
    importar nada de scripts/ da Fabrica, doutrina Produto versus
    Fabrica, ver cabecalho deste arquivo. Texto puro, nunca parse e
    re-dump de YAML, pra nao arriscar reformatar comentario nem
    espacamento do arquivo real.

    Confere que cada caminho pedido foi de fato removido, mesma
    disciplina que _flip_topologia_para_hub ja aplicava com contagem de
    match ao lado desta funcao, achado de auditoria, Revisao Ceptica
    SPEC-043, Vetor 2. Sem essa confirmacao, DOMINIOS.yaml editado a mao
    fora do formato exato esperado, aspas, comentario colado na linha,
    indentacao diferente, fazia esta funcao devolver o texto original
    sem remover nada, em silencio, deixando entrada antiga duplicada
    apontando pra pasta que o passo 3 ja apagou fisicamente."""
    linhas = conteudo.splitlines(keepends=True)
    resultado = []
    removidos: set = set()
    i = 0
    while i < len(linhas):
        linha = linhas[i]
        stripped = linha.strip()
        alvo = next(
            (caminho for caminho in caminhos_a_remover if stripped == f"- caminho: {caminho}"),
            None,
        )
        if linha.startswith("  - ") and alvo is not None:
            removidos.add(alvo)
            i += 1
            while i < len(linhas) and linhas[i].startswith("    ") and not linhas[i].startswith("  - "):
                i += 1
            continue
        resultado.append(linha)
        i += 1
    faltando = caminhos_a_remover - removidos
    if faltando:
        raise _falha(
            "nao foi possivel achar em DOMINIOS.yaml a entrada de dominio pra "
            f"remover, {sorted(faltando)!r}, arquivo fora do formato de linha "
            "esperado, provavel edicao manual, migracao abortada"
        )
    return "".join(resultado)


def _flip_topologia_para_hub(texto: str) -> str:
    padrao = re.compile(r'^(\s*topologia:\s*)"unico"(\s*)$', re.MULTILINE)
    novo_texto, contagem = padrao.subn(r'\1"hub"\2', texto, count=1)
    if contagem != 1:
        raise _falha(
            "nao foi possivel achar a linha metadata.topologia: \"unico\" em "
            "DOMINIOS.yaml no formato esperado, migracao abortada antes de "
            "qualquer escrita"
        )
    return novo_texto


def _achar_linha(linhas: list[str], padrao: str) -> int | None:
    """Duplicada de proposito de spoke_registrador.py::_achar_linha,
    mesma razao ja documentada no cabecalho deste arquivo pra
    _resolver_hooks_dir, arquivo unico copiavel."""
    regex = re.compile(padrao)
    for indice, linha in enumerate(linhas):
        if regex.match(linha):
            return indice
    return None


def _fim_do_bloco(linhas: list[str], indice_chave: int) -> int:
    """Duplicada de proposito de spoke_registrador.py::_fim_do_bloco.
    Primeira linha dedentada com conteudo real termina o bloco, linha em
    branco ou comentario de coluna zero no meio nao terminam."""
    indice = indice_chave + 1
    while indice < len(linhas):
        linha = linhas[indice]
        conteudo = linha.strip()
        continuacao = linha.startswith((" ", "\t")) or conteudo == "" or conteudo.startswith("#")
        if not continuacao:
            break
        indice += 1
    return indice


def _quebra_de(linha: str) -> str:
    return "\r\n" if linha.endswith("\r\n") else "\n"


def _indentacao_de(linha: str) -> str:
    despida = linha.lstrip(" \t")
    return linha[: len(linha) - len(despida)]


def _indentacao_filhos(linhas: list[str], indice_chave: int, fim: int, fallback: str) -> str:
    for indice in range(indice_chave + 1, fim):
        if linhas[indice].strip():
            return _indentacao_de(linhas[indice])
    return fallback


def _inserir_entradas_dominios_spoke(
    texto: str, nome_spoke: str, dir_src: str, dir_tests: str
) -> str:
    """Duplicada de proposito de
    spoke_registrador.py::inserir_entradas_dominios, mesma mecanica de
    edicao cirurgica, mas parametrizada pelos valores reais de
    DIR_SRC/DIR_TESTS descobertos por descobrir_dir_src_e_tests em vez
    dos literais fixos src/ e tests/ que a funcao original assume porque
    o Fluxo 2 de SPEC-038 sempre registra spoke novo do zero com esses
    nomes padrao. Correcao de Rumo de SPEC-043, migracao precisa de
    autonomia aqui, uma squad com DIR_SRC ou DIR_TESTS configurado
    diferente na entrevista original quebraria se squad_migrator.py
    reusasse a funcao do registrador sem adaptacao, o caminho gravado em
    DOMINIOS.yaml ficaria diferente do caminho fisico real onde o
    subtree split colocou o codigo dentro do spoke."""
    prefixo_src = dir_src.rstrip("/")
    prefixo_tests = dir_tests.rstrip("/")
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
        f"{indent_item}- caminho: {nome_spoke}/{prefixo_src}/{quebra}",
        f"{indent_chave}dono: vic-dev{quebra}",
        f"{indent_item}- caminho: {nome_spoke}/{prefixo_tests}/{quebra}",
        f"{indent_chave}dono: vic-qa{quebra}",
        f"{indent_chave}codonos: [vic-dev]{quebra}",
    ]
    linhas[fim:fim] = novas
    return "".join(linhas)


def reescrever_dominios_yaml(
    dir_src: str,
    dir_tests: str,
    nome_spoke: str,
    github_repo_slug: str | None,
    tipo_projeto: str | None,
) -> str:
    """Remove as entradas antigas de DIR_SRC/DIR_TESTS, adiciona as
    entradas prefixadas do spoke novo com _inserir_entradas_dominios_spoke,
    logica propria parametrizada pelos valores reais descobertos desta
    squad, nunca a funcao de spoke_registrador.py que assume src/tests
    literais, mais spoke_registrador.inserir_bloco_metadata_spokes pro
    bloco de metadata, e vira metadata.topologia pra hub. Devolve o texto
    novo, nunca escreve direto, quem grava e o chamador depois que toda a
    validacao passou."""
    texto = ARQUIVO_DOMINIOS.read_text(encoding="utf-8")
    texto = _remover_entradas_dominios(texto, {dir_src, dir_tests})
    texto = _flip_topologia_para_hub(texto)
    texto = _inserir_entradas_dominios_spoke(texto, nome_spoke, dir_src, dir_tests)
    texto = spoke_registrador.inserir_bloco_metadata_spokes(
        texto, nome_spoke, github_repo_slug, tipo_projeto
    )
    return texto


# --- Passo 1 e passo 9, modo somente leitura enforcado de verdade --------


def _resolver_hooks_dir(raiz: Path) -> Path | None:
    """Duplica spoke_registrador.py::_resolver_hooks_dir de proposito,
    mesma razao ja documentada la, este arquivo precisa continuar
    copiavel isolado, nunca acoplado a outro modulo alem dos dois que ja
    carrega por caminho explicito."""
    topo = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=raiz,
        capture_output=True,
        text=True,
    )
    if topo.returncode != 0:
        return None
    try:
        if Path(topo.stdout.strip()).resolve() != raiz.resolve():
            return None
    except OSError:
        return None
    hooks = subprocess.run(
        ["git", "rev-parse", "--git-path", "hooks"],
        cwd=raiz,
        capture_output=True,
        text=True,
    )
    if hooks.returncode != 0:
        return None
    bruto = hooks.stdout.strip()
    if not bruto:
        return None
    caminho = Path(bruto)
    return caminho if caminho.is_absolute() else (raiz / caminho)


HOOK_SOMENTE_LEITURA = (
    "#!/bin/sh\n"
    "{marcador}\n"
    "# Bloqueia todo commit sem excecao enquanto\n"
    "# .squad/management/MIGRACAO_EM_ANDAMENTO existir. Nunca edite a mao,\n"
    "# a migracao remove este arquivo sozinha ao terminar.\n"
    "if [ -f .squad/management/MIGRACAO_EM_ANDAMENTO ]; then\n"
    '  echo "[FALHA] migracao em andamento, nenhum commit novo e permitido"\n'
    "  exit 1\n"
    "fi\n"
)


def ativar_modo_somente_leitura(raiz: Path) -> str:
    if ARQUIVO_SINALIZADOR.exists():
        raise _falha(
            "MIGRACAO_EM_ANDAMENTO ja existe, uma tentativa anterior de "
            "migracao ficou inacabada e o modo somente leitura ja esta "
            "ativo. Rodar de novo por cima sobrescreveria o backup do hook "
            "pre-commit original com o hook temporario da tentativa "
            "anterior, destruindo o backup real pra sempre. Resolva a mao, "
            "confirme o estado do repositorio, restaure com "
            "desativar_modo_somente_leitura ou pelo backup do passo 2, "
            "antes de tentar migrar de novo."
        )
    hooks_dir = _resolver_hooks_dir(raiz)
    if hooks_dir is None:
        raise _falha(
            f"{raiz} nao e reconhecido como raiz de repositorio git, modo "
            "somente leitura nao pode ser ativado, migracao abortada"
        )
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_path = hooks_dir / "pre-commit"
    backup_path = hooks_dir / f"pre-commit{SUFIXO_BACKUP_HOOK}"
    if hook_path.exists():
        hook_path.replace(backup_path)
        mensagem = "hook pre-commit existente guardado em pre-commit" + SUFIXO_BACKUP_HOOK
    else:
        mensagem = "nenhum hook pre-commit existente antes da migracao"
    conteudo = HOOK_SOMENTE_LEITURA.format(marcador=MARCADOR_HOOK_SOMENTE_LEITURA)
    with hook_path.open("w", encoding="utf-8", newline="\n") as arquivo:
        arquivo.write(conteudo)
    try:
        import os

        modo_atual = hook_path.stat().st_mode
        os.chmod(hook_path, modo_atual | 0o111)
    except OSError:
        pass
    ARQUIVO_SINALIZADOR.parent.mkdir(parents=True, exist_ok=True)
    ARQUIVO_SINALIZADOR.write_text(
        "Migracao SPEC-043 em andamento. Nao commite. Nao apague este arquivo "
        "a mao, squad_migrator.py remove sozinho ao concluir ou ao abortar.\n",
        encoding="utf-8",
    )
    return mensagem


def desativar_modo_somente_leitura(raiz: Path) -> str:
    hooks_dir = _resolver_hooks_dir(raiz)
    if ARQUIVO_SINALIZADOR.exists():
        ARQUIVO_SINALIZADOR.unlink()
    if hooks_dir is None:
        return "aviso, hooks nao localizados pra restaurar o pre-commit original"
    hook_path = hooks_dir / "pre-commit"
    backup_path = hooks_dir / f"pre-commit{SUFIXO_BACKUP_HOOK}"
    if backup_path.exists():
        backup_path.replace(hook_path)
        return "hook pre-commit original restaurado a partir do backup"
    if hook_path.exists():
        hook_path.unlink()
    return "hook pre-commit temporario removido, nao havia hook antes da migracao"


# --- Passo 2, backup completo antes de qualquer operacao destrutiva ------


def criar_backup(raiz: Path, data: str) -> Path:
    destino = raiz / ".squad" / "management" / f"BACKUP_PRE_MIGRACAO_{data}.bundle"
    resultado = subprocess.run(
        ["git", "bundle", "create", str(destino), "--all"],
        cwd=raiz,
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        raise _falha(f"backup via git bundle falhou, {resultado.stderr.strip()}")
    return destino


# --- Passo 3, Estrategia 2, git subtree split mais git subtree add -------


def _git(cwd: Path, *args: str, permitir_falha: bool = False) -> subprocess.CompletedProcess:
    resultado = subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True
    )
    if resultado.returncode != 0 and not permitir_falha:
        raise _falha(
            f"comando git falhou, git {' '.join(args)}, {resultado.stderr.strip()}"
        )
    return resultado


def criar_spoke_via_subtree_split(
    raiz: Path, nome_spoke: str, dir_src: str, dir_tests: str
) -> tuple[Path, list[str]]:
    """Estrategia 2. Extrai DIR_SRC e DIR_TESTS pro repositorio spoke
    novo preservando o historico de commit de cada caminho, hub mantem
    `.squad/` no lugar. Tecnica vanilla git, sem depender de
    `git-filter-repo` nem de nenhuma ferramenta externa alem do proprio
    git, `git subtree split` gera um branch local por prefixo com o
    historico filtrado, `git subtree add` importa cada branch pro
    repositorio novo dentro do subdiretorio final, dois merges de
    subtree preservam os dois historicos combinados no mesmo spoke.

    Devolve o Path do spoke e uma lista de avisos nao fatais, hoje so
    falha de limpeza de branch temporaria, nunca aborta a migracao por
    isso, o conteudo ja esta seguro dentro dos commits de subtree add
    antes da limpeza rodar, mas o chamador precisa ver o aviso no
    relatorio em vez dele sumir em silencio. Revisao Ceptica SPEC-043,
    Vetor 1."""
    prefixo_src = dir_src.rstrip("/")
    prefixo_tests = dir_tests.rstrip("/")
    branch_src = f"tmp-migracao-{nome_spoke}-src"
    branch_tests = f"tmp-migracao-{nome_spoke}-tests"

    _git(raiz, "subtree", "split", f"--prefix={prefixo_src}", "-b", branch_src)
    _git(raiz, "subtree", "split", f"--prefix={prefixo_tests}", "-b", branch_tests)

    spoke_dir = raiz / nome_spoke
    spoke_dir.mkdir(parents=True, exist_ok=False)
    _git(spoke_dir, "init", "-q")
    # --no-tags explicito, Revisao Ceptica SPEC-043, Vetor 1. Sem isso o
    # fetch segue o default de tag-auto-follow do proprio git, qualquer
    # tag do hub cujo alvo calhe de estar no conjunto de objetos
    # transferido entraria de carona no spoke. Hoje os commits sinteticos
    # do subtree split tem hash diferente dos commits originais do
    # monorepo, entao isso nunca colide na pratica, mas o script nao
    # deveria depender de coincidencia de hash pra ficar seguro.
    _git(spoke_dir, "fetch", "-q", "--no-tags", str(raiz), f"{branch_src}:{branch_src}")
    _git(spoke_dir, "fetch", "-q", "--no-tags", str(raiz), f"{branch_tests}:{branch_tests}")
    _git(
        spoke_dir,
        "commit",
        "--allow-empty",
        "-m",
        f"Raiz do spoke {nome_spoke}, migracao SPEC-043",
        "--no-verify",
    )
    _git(
        spoke_dir,
        "subtree",
        "add",
        f"--prefix={prefixo_src}",
        branch_src,
        "-m",
        f"Extracao de {dir_src}, migracao SPEC-043",
    )
    _git(
        spoke_dir,
        "subtree",
        "add",
        f"--prefix={prefixo_tests}",
        branch_tests,
        "-m",
        f"Extracao de {dir_tests}, migracao SPEC-043",
    )

    # Check de pos condicao, Revisao Ceptica SPEC-043, Vetor 1. Prova em
    # vez de assumir que nenhuma tag do hub vazou pro spoke novo, aborta
    # alto se achar qualquer uma, nunca deixa passar em silencio.
    tags_vazadas = _git(spoke_dir, "tag", "-l").stdout.strip()
    if tags_vazadas:
        raise _falha(
            f"spoke {nome_spoke} recebeu tag do hub durante o subtree split, "
            f"{tags_vazadas!r}, vazamento de historico do monorepo, migracao "
            "abortada"
        )

    resultado_branch_src_spoke = _git(spoke_dir, "branch", "-D", branch_src, permitir_falha=True)
    resultado_branch_tests_spoke = _git(spoke_dir, "branch", "-D", branch_tests, permitir_falha=True)
    resultado_branch_src_hub = _git(raiz, "branch", "-D", branch_src, permitir_falha=True)
    resultado_branch_tests_hub = _git(raiz, "branch", "-D", branch_tests, permitir_falha=True)

    avisos: list[str] = []
    for resultado, onde in (
        (resultado_branch_src_spoke, f"spoke {nome_spoke}"),
        (resultado_branch_tests_spoke, f"spoke {nome_spoke}"),
        (resultado_branch_src_hub, "hub"),
        (resultado_branch_tests_hub, "hub"),
    ):
        if resultado.returncode != 0:
            avisos.append(
                "[AVISO] limpeza de branch temporaria de migracao falhou no "
                f"{onde}, {resultado.stderr.strip()}, conteudo ja seguro nos "
                "commits de subtree add, sem impacto na migracao, remova a "
                "mao se incomodar"
            )

    # Removido depois do subtree add ter capturado o historico dos dois
    # caminhos no spoke novo, nunca antes. --no-verify aqui e deliberado,
    # nunca bypass exposto ao usuario, o hook temporario instalado pelo
    # passo 1 existe pra bloquear commit humano solto durante a migracao,
    # nunca a propria orquestracao determinista de squad_migrator.py.
    _git(raiz, "rm", "-r", "-q", prefixo_src, prefixo_tests)
    _git(
        raiz,
        "commit",
        "-m",
        f"Remove codigo extraido para o spoke {nome_spoke}, migracao SPEC-043",
        "--no-verify",
    )

    # Insurance barata contra objeto solto copiado pelo fast path de
    # fetch local, Revisao Ceptica SPEC-043, Vetor 1. Tudo que o spoke
    # precisa ja esta alcancavel a partir de HEAD neste ponto, os dois
    # subtree add e a limpeza de branch ja rodaram, entao prune aqui
    # nunca perde nada real.
    _git(spoke_dir, "reflog", "expire", "--all", "--expire=now", permitir_falha=True)
    _git(spoke_dir, "gc", "--prune=now", "-q", permitir_falha=True)

    return spoke_dir, avisos


# --- Passo 8, linha marco no ledger, so gravada apos validador confirmar -


def _proximo_id_livre(raiz: Path) -> str:
    maior = 0
    arquivo = raiz / ".squad" / "management" / "LEDGER.jsonl"
    if arquivo.is_file():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            try:
                item = json.loads(linha)
            except json.JSONDecodeError:
                continue
            casamento = RE_ID.match(item.get("id", "")) if isinstance(item, dict) else None
            if casamento:
                maior = max(maior, int(casamento.group(1)))
    return f"SQ-{maior + 1:03d}"


def montar_linha_marco_migracao(
    raiz: Path, data: str, nome_spoke: str
) -> str:
    linha = {
        "id": _proximo_id_livre(raiz),
        "tipo": "migracao",
        "status": "fechado",
        "de": "vic-arch",
        "para": "vic-arch",
        "data": data,
        "titulo": f"Migracao de repositorio unico para hub, spoke {nome_spoke} criado",
        "caminhos": [f"{nome_spoke}/"],
        "ref": "SPEC-043",
        "detalhe": (
            f"Estrategia 2, git subtree split extraindo src e tests pro spoke "
            f"{nome_spoke}, hub mantem .squad/ no lugar."
        ),
    }
    return json.dumps(linha, ensure_ascii=True, separators=(",", ":"))


def gravar_linha_marco_ledger(raiz: Path, data: str, nome_spoke: str) -> str:
    linha = montar_linha_marco_migracao(raiz, data, nome_spoke)
    arquivo = raiz / ".squad" / "management" / "LEDGER.jsonl"
    with arquivo.open("a", encoding="utf-8", newline="\n") as saida:
        saida.write(linha + "\n")
    return linha


# --- Passo 6, hook de guarda commit-msg do proprio hub conferido ---------


def capturar_hook_guarda_hub(raiz: Path) -> str | None:
    """Le o conteudo atual do hook commit-msg do hub antes da migracao
    comecar, ou None se este hub nao tem um, squad instanciada sem hook
    de guarda configurado e cenario real, fixtures de teste inclusas.
    Usado por confirmar_hook_guarda_hub_intacto pra provar que a
    migracao nunca mexeu neste arquivo, nunca pra exigir que toda squad
    tenha um, isso e responsabilidade da instanciacao original, nunca de
    squad_migrator.py."""
    hooks_dir = _resolver_hooks_dir(raiz)
    if hooks_dir is None:
        return None
    hook_path = hooks_dir / "commit-msg"
    if not hook_path.is_file():
        return None
    return hook_path.read_text(encoding="utf-8", errors="replace")


def confirmar_hook_guarda_hub_intacto(raiz: Path, conteudo_antes: str | None) -> None:
    """Migracao nunca toca .git/hooks/commit-msg do proprio hub, esse
    hook, quando existe, ja vem da instanciacao original via
    scripts/pipeline_common.py::instalar_hooks_git e continua apontando
    pro staging_guard.py do proprio .squad/, sem nenhuma mudanca de
    caminho porque .squad/ nunca e tocado pela Estrategia 2. Correcao de
    Rumo de SPEC-043, confirma que continua identico ao estado capturado
    por capturar_hook_guarda_hub antes da migracao comecar, em vez de
    assumir por implicito, se sumiu ou mudou e sinal de algo externo
    mexendo em .git/hooks/ durante a migracao, falha alto em vez de
    deixar a squad sair do modo somente leitura com o hub desprotegido.
    Hub sem hook nenhum antes continua sem hook nenhum depois, por
    construcao, nada a conferir nesse caso."""
    if conteudo_antes is None:
        return
    hooks_dir = _resolver_hooks_dir(raiz)
    if hooks_dir is None:
        raise _falha(
            f"{raiz} nao e reconhecido como raiz de repositorio git, nao foi "
            "possivel confirmar o hook de guarda commit-msg do hub"
        )
    hook_path = hooks_dir / "commit-msg"
    if not hook_path.is_file():
        raise _falha(
            "hook commit-msg do hub sumiu durante a migracao, "
            "staging_guard.py nao esta mais protegido, migracao NAO "
            "concluida, investigue antes de tentar de novo"
        )
    conteudo_depois = hook_path.read_text(encoding="utf-8", errors="replace")
    if conteudo_depois != conteudo_antes:
        raise _falha(
            "hook commit-msg do hub foi alterado durante a migracao, "
            "squad_migrator.py nunca deveria escrever neste arquivo, "
            "migracao NAO concluida, investigue antes de tentar de novo"
        )


# --- Rollback de melhor esforco, Correcao de Rumo de SPEC-043 ------------
# --- Revisao Ceptica, Vetor 3, Estado Zumbi -------------------------------


def _hash_atual(raiz: Path) -> str:
    return _git(raiz, "rev-parse", "HEAD").stdout.strip()


def _reverter_melhor_esforco(raiz: Path, nome_spoke: str, hash_pre_migracao: str) -> list[str]:
    """Tentado quando qualquer excecao escapa do bloco protegido de
    migrar, depois que o modo somente leitura ja esta ativo. Achado de
    auditoria, Revisao Ceptica SPEC-043, Vetor 3, antes desta funcao
    nenhuma falha depois de ativar_modo_somente_leitura desfazia coisa
    nenhuma, hub ficava travado pra sempre, metade migrado, sem nenhum
    commit novo permitido nem pra corrigir a mao.

    Nunca garante sucesso, so um commit novo existe no hub neste ponto, o
    de remocao de codigo extraido dentro de criar_spoke_via_subtree_split,
    `git reset --hard` pro hash capturado antes de ativar_modo_somente_leitura
    desfaz esse commit e qualquer edicao de working tree em DOMINIOS.yaml
    ou nas personas de uma vez so, nenhuma das duas e commitada pelo
    proprio squad_migrator.py. Retorna lista de avisos, primeiro item
    comecando com "[OK]" significa que o hub foi revertido com sucesso,
    comecando com "[FALHA]" significa que o rollback automatico tambem
    nao funcionou e a squad continua travada, resolucao manual necessaria."""
    avisos: list[str] = []
    reset = _git(raiz, "reset", "--hard", hash_pre_migracao, permitir_falha=True)
    if reset.returncode != 0:
        avisos.append(
            f"[FALHA] rollback automatico nao conseguiu resetar o hub pro "
            f"estado anterior a migracao, {reset.stderr.strip()}"
        )
        return avisos
    avisos.append("[OK] hub revertido pro commit anterior a migracao via git reset hard")

    # git reset hard nao apaga branch nenhuma, so move a branch atual e o
    # working tree. Se a falha aconteceu no meio de
    # criar_spoke_via_subtree_split, antes das duas branches temporarias
    # serem removidas, elas sobreviveriam soltas no hub, achado de
    # auditoria durante a implementacao deste rollback.
    _git(raiz, "branch", "-D", f"tmp-migracao-{nome_spoke}-src", permitir_falha=True)
    _git(raiz, "branch", "-D", f"tmp-migracao-{nome_spoke}-tests", permitir_falha=True)

    spoke_dir = raiz / nome_spoke
    if spoke_dir.exists():
        import os
        import shutil
        import stat

        def _destravar_e_remover(func, caminho, _exc_info):
            """onerror do shutil.rmtree. Objeto de git no Windows nasce
            so leitura, mesmo problema e mesma correcao ja usados em
            scripts/gerar_fixture_unico_migrado.py::_remover_apenas_leitura."""
            os.chmod(caminho, stat.S_IWRITE)
            func(caminho)

        shutil.rmtree(spoke_dir, onerror=_destravar_e_remover)
        if spoke_dir.exists():
            avisos.append(
                f"[FALHA] rollback automatico nao conseguiu remover {nome_spoke} "
                "do disco por completo, remova a mao antes de tentar migrar de novo"
            )
            return avisos
        avisos.append(f"[OK] {nome_spoke} removido do disco pelo rollback automatico")

    avisos.append(f"[OK] {desativar_modo_somente_leitura(raiz)}")
    return avisos


# --- Orquestracao ---------------------------------------------------------


def migrar(
    nome_spoke: str,
    data: str,
    github_repo_slug: str | None = None,
    tipo_projeto: str | None = None,
) -> list[str]:
    """Executa a migracao completa, Estrategia 2. Toda validacao roda
    antes de qualquer escrita ou operacao de git, incluindo a validacao
    de que a tabela de patches das personas casa exatamente, pra abortar
    o mais cedo possivel se o template evoluiu depois desta tabela ser
    escrita. Ordem de escrita depois da validacao segue o passo a passo
    da SPEC-043."""
    nome_spoke = confirmar_nome_spoke(nome_spoke)

    dados, erro = carregar_dominios_yaml(RAIZ)
    if dados is None:
        raise _falha(f"nao foi possivel ler DOMINIOS.yaml, {erro}")
    confirmar_topologia_unico(dados)
    confirmar_spoke_nao_existe(RAIZ, nome_spoke)
    confirmar_arvore_de_trabalho_limpa(RAIZ)
    dir_src, dir_tests = descobrir_dir_src_e_tests(dados)
    conteudo_hook_hub_antes = capturar_hook_guarda_hub(RAIZ)

    # Validacao completa da tabela de patches antes de qualquer escrita
    # ou operacao de git, ver "Decisao fechada, patch das personas
    # instanciadas sem depender da Fabrica" em SPEC-043.
    patches_validados = validar_patches_personas(RAIZ, dir_src, dir_tests)

    # Hash de seguranca, Revisao Ceptica SPEC-043, Vetor 3. Arvore de
    # trabalho ja confirmada limpa acima, HEAD aqui e exatamente o estado
    # pre migracao, usado so pelo rollback de melhor esforco se algo
    # falhar depois do modo somente leitura ja ativo, ver
    # _reverter_melhor_esforco.
    hash_pre_migracao = _hash_atual(RAIZ)

    relatorio: list[str] = []
    relatorio.append(f"[OK] modo somente leitura, {ativar_modo_somente_leitura(RAIZ)}")

    try:
        caminho_backup = criar_backup(RAIZ, data)
        relatorio.append(f"[OK] backup completo gravado em {caminho_backup.name}")

        _, avisos_subtree = criar_spoke_via_subtree_split(RAIZ, nome_spoke, dir_src, dir_tests)
        relatorio.append(
            f"[OK] {nome_spoke} criado via git subtree split, historico de "
            f"{dir_src} e {dir_tests} preservado"
        )
        relatorio.extend(avisos_subtree)

        texto_dominios_novo = reescrever_dominios_yaml(
            dir_src, dir_tests, nome_spoke, github_repo_slug, tipo_projeto
        )
        ARQUIVO_DOMINIOS.write_text(texto_dominios_novo, encoding="utf-8")
        relatorio.append("[OK] DOMINIOS.yaml reescrito, topologia hub, spoke registrado")

        relatorio.extend(escrever_patches_personas(patches_validados))

        spoke_dir = RAIZ / nome_spoke
        _, mensagem_hook = spoke_registrador.instalar_hook_guarda(spoke_dir)
        relatorio.append(f"[OK] {mensagem_hook}")
        confirmar_hook_guarda_hub_intacto(RAIZ, conteudo_hook_hub_antes)
        relatorio.append("[OK] hook de guarda commit-msg do hub confirmado intacto")
        gravou_gitignore = spoke_registrador.garantir_gitignore(nome_spoke)
        relatorio.append(
            f"[OK] .gitignore ganhou entrada nova pra {nome_spoke}/"
            if gravou_gitignore
            else f"[OK] .gitignore ja ignorava {nome_spoke}/"
        )
        dados_apos = carregar_dominios_yaml(RAIZ)[0]
        _, mensagem_ci = spoke_registrador.escrever_ci_yml(spoke_dir, dados_apos or {})
        relatorio.append(mensagem_ci)

        relatorio.append("\n[>>> validacao final, squad_validator]")
        codigo_validador = squad_validator.main([])
        if codigo_validador != 0:
            raise _falha(
                "squad_validator.py nao passou limpo apos a migracao, "
                "rollback automatico sera tentado, migracao NAO concluida, "
                "nenhuma linha de marco foi gravada no ledger"
            )

        # Correcao de Rumo de SPEC-043, linha marco so e gravada depois do
        # validador confirmar sucesso, nunca antes. Ledger e append only,
        # uma linha gravada aqui em cima de uma migracao que o validador
        # ainda ia reprovar ficaria presa pra sempre como falso registro de
        # migracao fechada.
        linha_marco = gravar_linha_marco_ledger(RAIZ, data, nome_spoke)
        relatorio.append(f"[OK] linha marco de migracao gravada no ledger, {linha_marco}")
    except Exception as erro_original:
        # Correcao de Rumo de SPEC-043, "Estado Zumbi", Revisao Ceptica
        # Vetor 3. Qualquer excecao daqui pra baixo, ErroMigracao ou nao,
        # deixava o hub travado no modo somente leitura pra sempre antes
        # desta correcao. Rollback de melhor esforco primeiro, nunca
        # garantido, so entao decide qual mensagem final mostrar.
        avisos_rollback = _reverter_melhor_esforco(RAIZ, nome_spoke, hash_pre_migracao)
        reverteu = bool(avisos_rollback) and avisos_rollback[0].startswith("[OK]")
        if reverteu:
            raise _falha(
                "migracao abortada e revertida automaticamente, hub e modo "
                "somente leitura restaurados ao estado anterior a migracao, "
                f"causa original, {erro_original}"
            ) from erro_original
        raise _falha(
            "migracao abortada, rollback automatico tambem falhou, modo "
            "somente leitura permanece ativo, resolva a mao, backup "
            f"disponivel em .squad/management/BACKUP_PRE_MIGRACAO_{data}.bundle, "
            f"causa original, {erro_original}"
        ) from erro_original

    relatorio.append(f"[OK] {desativar_modo_somente_leitura(RAIZ)}")
    relatorio.append(f"[MIGRACAO OK] {nome_spoke} migrado de unico para hub")
    return relatorio


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Migra squad de repositorio unico para hub e spokes, SPEC-043"
    )
    parser.add_argument("--spoke", required=True, help="nome do spoke novo a criar")
    parser.add_argument("--data", required=True, help="data AAAA-MM-DD da migracao")
    parser.add_argument("--github-repo-slug", default=None)
    parser.add_argument("--tipo-projeto", default=None)
    argumentos = parser.parse_args(argv)

    reconfigurar = getattr(sys.stdout, "reconfigure", None)
    if reconfigurar is not None:
        reconfigurar(errors="replace")

    try:
        relatorio = migrar(
            argumentos.spoke,
            argumentos.data,
            argumentos.github_repo_slug,
            argumentos.tipo_projeto,
        )
    except ErroMigracao as erro:
        print(str(erro))
        return 1

    for linha in relatorio:
        print(linha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
