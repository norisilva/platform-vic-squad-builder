"""Validador portavel de squad agentica.

Oito checagens deterministicas contra os invariantes do modelo de
convivencia com camada global. Roda com stdlib pura. PyYAML e usado quando
disponivel, com parser proprio de fallback cobrindo o subconjunto de YAML
dos templates da skill squad-setup, mapas rasos, listas de escalares e
listas de mapas com valores escalares ou lista inline.

Checagens e invariantes cobertos
    estrutura        artefatos minimos existem, apoia I3
    dominios         mapa de dominios integro, sem caminho duplicado
    ledger           schema, unicidade de id, atores conhecidos, I5
    personas         roster e diretorio de skills casam um a um
    advisors         I1 e I4, advisor nunca decide, agent preferido
    caminho-usuario  I6, nenhum caminho de perfil em regra viva
    transito-unico   I5, um unico ledger, nenhuma pasta de fila
    invocacao        I2, wrapper com invocacao de modelo desligada

Uso
    python validar-squad.py --raiz <caminho-do-repo>
    python validar-squad.py --raiz . --check dominios --check ledger
    python validar-squad.py --raiz . --estrito
    python validar-squad.py --lista

Saida com [FALHA] reprova, codigo 1. [AVISO] nao reprova, exceto sob
--estrito. Nenhum caminho de perfil de usuario e assumido, tudo e relativo
a raiz informada.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

ARQUIVO_DOMINIOS = ".squad/management/DOMINIOS.yaml"
ARQUIVO_LEDGER = ".squad/management/LEDGER.jsonl"
ARQUIVO_ADVISORS = ".squad/integration/ADVISORS.yaml"
DIRS_SKILLS_CANDIDATOS = (".claude/skills", ".github/skills", ".copilot/skills")
DIRS_AGENTS_CANDIDATOS = (".claude/agents", ".github/agents", ".copilot/agents")
ARQUIVOS_DE_REGRA_RAIZ = ("CLAUDE.md", "AGENTS.md", ".github/copilot-instructions.md")

TIPOS_VALIDOS = {"handoff", "intervencao", "barragem", "decisao", "checkpoint"}
STATUS_VALIDOS = {"aberto", "em-execucao", "fechado", "obsoleto"}
ATORES_EXTRAS = {"squad", "humano"}
BINDING_KINDS_VALIDOS = {None, "agent", "skill", "prompt", "none"}
MODO_CONSTANTE = "advisory-readonly"
SUFIXO_PLANEJADO = " (planejado)"
PASTAS_DE_FILA = {"fila", "queue", "inbox", "outbox", "mailbox", "mensagens", "messages"}
MARCAS_DE_FIXTURE = ("fixture", "hostil", "hostile")

RE_ID = re.compile(r"^SQ-\d{3}$")
RE_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Assinaturas de caminho de perfil de usuario, invariante I6. Existem aqui
# como padrao de deteccao, nunca como referencia de dependencia.
PADROES_CAMINHO_USUARIO = (
    (re.compile(r"~[/\\]"), "til de diretorio de perfil"),
    (re.compile(r"%USERPROFILE%", re.IGNORECASE), "variavel USERPROFILE"),
    (re.compile(r"\$HOME\b"), "variavel HOME"),
    (re.compile(r"[A-Za-z]:\\+Users\\+"), "caminho Windows de usuario"),
    (re.compile(r"/home/[A-Za-z]"), "caminho Linux de usuario"),
    (re.compile(r"/Users/[A-Za-z]"), "caminho macOS de usuario"),
)


def escalar(bruto: str) -> Any:
    bruto = bruto.strip()
    if not bruto:
        return None
    if bruto.startswith("[") and bruto.endswith("]"):
        interno = bruto[1:-1].strip()
        if not interno:
            return []
        return [escalar(parte) for parte in interno.split(",")]
    if len(bruto) >= 2 and bruto[0] == bruto[-1] and bruto[0] in "'\"":
        return bruto[1:-1]
    if " #" in bruto:
        bruto = bruto.split(" #", 1)[0].rstrip()
    if bruto in ("null", "~", "None"):
        return None
    if bruto == "true":
        return True
    if bruto == "false":
        return False
    try:
        return int(bruto)
    except ValueError:
        return bruto


def parse_yaml_subconjunto(texto: str) -> dict[str, Any]:
    """Parser de fallback para o subconjunto de YAML dos templates."""
    raiz: dict[str, Any] = {}
    lista_atual: list[Any] | None = None
    dict_atual: dict[str, Any] | None = None
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        indentacao = len(linha) - len(linha.lstrip(" "))
        conteudo = linha.strip()
        if indentacao == 0:
            dict_atual = None
            chave, separador, valor = conteudo.partition(":")
            if not separador:
                raise ValueError(f"linha {numero} fora do subconjunto suportado")
            chave = chave.strip()
            if valor.strip():
                raiz[chave] = escalar(valor)
                lista_atual = None
            else:
                raiz[chave] = []
                lista_atual = raiz[chave]
        elif conteudo.startswith("- "):
            if lista_atual is None:
                raise ValueError(f"linha {numero} item de lista sem chave de lista")
            resto = conteudo[2:].strip()
            chave, separador, valor = resto.partition(":")
            if separador and not chave.strip().startswith("["):
                dict_atual = {chave.strip(): escalar(valor)}
                lista_atual.append(dict_atual)
            else:
                lista_atual.append(escalar(resto))
                dict_atual = None
        else:
            chave, separador, valor = conteudo.partition(":")
            if not separador or dict_atual is None:
                raise ValueError(f"linha {numero} fora do subconjunto suportado")
            dict_atual[chave.strip()] = escalar(valor)
    return raiz


def carregar_yaml(arquivo: Path) -> tuple[dict[str, Any] | None, str | None]:
    if not arquivo.is_file():
        return None, "arquivo ausente"
    texto = arquivo.read_text(encoding="utf-8-sig")
    try:
        import yaml  # type: ignore

        dados = yaml.safe_load(texto)
    except ImportError:
        try:
            dados = parse_yaml_subconjunto(texto)
        except ValueError as erro:
            return None, f"YAML fora do subconjunto do parser proprio, {erro}"
    except Exception as erro:  # yaml.YAMLError sem depender do import
        return None, f"YAML invalido, {erro}"
    if not isinstance(dados, dict):
        return None, "raiz do YAML nao e um mapa"
    return dados, None


def frontmatter(texto: str) -> str:
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != "---":
        return ""
    corpo: list[str] = []
    for linha in linhas[1:]:
        if linha.strip() == "---":
            return "\n".join(corpo)
        corpo.append(linha)
    return ""


def linhas_fora_de_fence(texto: str):
    dentro = False
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if linha.lstrip().startswith("```"):
            dentro = not dentro
            continue
        if not dentro:
            yield numero, linha


@dataclass
class Contexto:
    raiz: Path
    dominios: dict[str, Any] | None = None
    erro_dominios: str | None = None
    advisors: dict[str, Any] | None = None
    erro_advisors: str | None = None
    personas: set[str] = field(default_factory=set)
    dir_skills: Path | None = None
    dirs_agents: list[Path] = field(default_factory=list)
    falhas: list[str] = field(default_factory=list)
    avisos: list[str] = field(default_factory=list)

    def falha(self, local: str, mensagem: str) -> None:
        self.falhas.append(f"[FALHA] {local} {mensagem}")

    def aviso(self, local: str, mensagem: str) -> None:
        self.avisos.append(f"[AVISO] {local} {mensagem}")


def montar_contexto(raiz: Path) -> Contexto:
    contexto = Contexto(raiz=raiz)
    contexto.dominios, contexto.erro_dominios = carregar_yaml(raiz / ARQUIVO_DOMINIOS)
    contexto.advisors, contexto.erro_advisors = carregar_yaml(raiz / ARQUIVO_ADVISORS)
    if contexto.dominios and isinstance(contexto.dominios.get("personas"), list):
        contexto.personas = {
            p for p in contexto.dominios["personas"] if isinstance(p, str)
        }
    for candidato in DIRS_SKILLS_CANDIDATOS:
        if (raiz / candidato).is_dir():
            contexto.dir_skills = raiz / candidato
            break
    for candidato in DIRS_AGENTS_CANDIDATOS:
        if (raiz / candidato).is_dir():
            contexto.dirs_agents.append(raiz / candidato)
    return contexto


def relativo(contexto: Contexto, arquivo: Path) -> str:
    return arquivo.relative_to(contexto.raiz).as_posix()


def entradas_de_advisor(contexto: Contexto) -> list[dict[str, Any]]:
    if not contexto.advisors:
        return []
    entradas = contexto.advisors.get("advisors")
    if not isinstance(entradas, list):
        return []
    return [entrada for entrada in entradas if isinstance(entrada, dict)]


def nomes_de_advisor(contexto: Contexto) -> set[str]:
    nomes: set[str] = set()
    for entrada in entradas_de_advisor(contexto):
        for campo in ("capability", "binding"):
            valor = entrada.get(campo)
            if isinstance(valor, str):
                nomes.add(valor)
    return nomes


def checar_estrutura(contexto: Contexto) -> None:
    if not (contexto.raiz / ARQUIVO_DOMINIOS).is_file():
        contexto.falha(ARQUIVO_DOMINIOS, "mapa de dominios ausente")
    if not (contexto.raiz / ARQUIVO_LEDGER).is_file():
        contexto.falha(ARQUIVO_LEDGER, "ledger ausente")
    if not (contexto.raiz / ARQUIVO_ADVISORS).is_file():
        contexto.aviso(
            ARQUIVO_ADVISORS,
            "registro de advisors ausente, squad sem ponte com camada global",
        )
    if contexto.dir_skills is None:
        contexto.aviso(
            "raiz",
            "nenhum diretorio de skills encontrado entre "
            + ", ".join(DIRS_SKILLS_CANDIDATOS)
            + ", valido no modo de papeis de fronteira sem personas locais",
        )
    area_squad = contexto.raiz / ".squad"
    validadores = (
        [
            arquivo
            for arquivo in area_squad.rglob("tools/*.py")
            if "valid" in arquivo.name
        ]
        if area_squad.is_dir()
        else []
    )
    if not validadores:
        contexto.aviso(
            ".squad",
            "validador estrutural nao encontrado sob tools/, invariante I3 sem enforcement",
        )


def checar_dominios(contexto: Contexto) -> None:
    if contexto.dominios is None:
        contexto.falha(ARQUIVO_DOMINIOS, contexto.erro_dominios or "ilegivel")
        return
    if not contexto.personas:
        contexto.falha(ARQUIVO_DOMINIOS, "lista personas ausente ou vazia")
    dominios = contexto.dominios.get("dominios")
    if not isinstance(dominios, list) or not dominios:
        contexto.falha(ARQUIVO_DOMINIOS, "lista dominios ausente ou vazia")
        return
    donos_por_caminho: dict[str, list[str]] = {}
    for indice, entrada in enumerate(dominios, start=1):
        rotulo = f"dominio {indice}"
        if (
            not isinstance(entrada, dict)
            or "caminho" not in entrada
            or "dono" not in entrada
        ):
            contexto.falha(ARQUIVO_DOMINIOS, f"{rotulo} precisa de caminho e dono")
            continue
        caminho = str(entrada["caminho"])
        dono = entrada["dono"]
        chave = caminho.rstrip("/")
        donos_por_caminho.setdefault(chave, []).append(str(dono))
        if not (contexto.raiz / caminho).exists():
            contexto.falha(
                ARQUIVO_DOMINIOS, f"{rotulo} aponta para caminho inexistente, {caminho}"
            )
        if contexto.personas and dono not in contexto.personas:
            contexto.falha(ARQUIVO_DOMINIOS, f"{rotulo} tem dono desconhecido, {dono}")
        for codono in entrada.get("codonos", []) or []:
            if contexto.personas and codono not in contexto.personas:
                contexto.falha(
                    ARQUIVO_DOMINIOS, f"{rotulo} tem codono desconhecido, {codono}"
                )
    for caminho, donos in sorted(donos_por_caminho.items()):
        if len(donos) > 1:
            contexto.falha(
                ARQUIVO_DOMINIOS,
                f"caminho {caminho} declarado {len(donos)} vezes, donos {', '.join(donos)}, "
                "fronteira exclusiva quebrada",
            )


def checar_ledger(contexto: Contexto) -> None:
    arquivo = contexto.raiz / ARQUIVO_LEDGER
    if not arquivo.is_file():
        return
    atores = contexto.personas | ATORES_EXTRAS if contexto.personas else set()
    ids_vistos: dict[str, int] = {}
    obrigatorios = ("id", "tipo", "status", "de", "para", "data", "titulo")
    for numero, linha in enumerate(
        arquivo.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        if not linha.strip():
            continue
        local = f"{ARQUIVO_LEDGER}:{numero}"
        try:
            item = json.loads(linha)
        except json.JSONDecodeError as erro:
            contexto.falha(local, f"JSON invalido, {erro.msg}")
            continue
        for campo in obrigatorios:
            if campo not in item:
                contexto.falha(local, f"campo obrigatorio ausente, {campo}")
        identificador = item.get("id", "")
        if identificador:
            if not RE_ID.match(identificador):
                contexto.falha(local, f"id fora do padrao SQ-NNN, {identificador}")
            elif identificador in ids_vistos:
                contexto.falha(
                    local,
                    f"id duplicado, {identificador} ja usado na linha "
                    f"{ids_vistos[identificador]}",
                )
            else:
                ids_vistos[identificador] = numero
        if item.get("tipo") and item["tipo"] not in TIPOS_VALIDOS:
            contexto.falha(local, f"tipo invalido, {item['tipo']}")
        if item.get("status") and item["status"] not in STATUS_VALIDOS:
            contexto.falha(local, f"status invalido, {item['status']}")
        if item.get("data") and not RE_DATA.match(item["data"]):
            contexto.falha(local, f"data fora do padrao AAAA-MM-DD, {item['data']}")
        for campo in ("de", "para"):
            ator = item.get(campo)
            if ator and atores and ator not in atores:
                contexto.falha(local, f"{campo} desconhecido, {ator}")
        for caminho in item.get("caminhos", []):
            if not isinstance(caminho, str) or caminho.endswith(SUFIXO_PLANEJADO):
                continue
            if not (contexto.raiz / caminho).exists():
                contexto.falha(local, f"caminho citado nao existe, {caminho}")


def checar_personas(contexto: Contexto) -> None:
    if contexto.dir_skills is None or not contexto.personas:
        return
    slugs_em_disco = {
        caminho.name for caminho in contexto.dir_skills.iterdir() if caminho.is_dir()
    }
    rel_skills = relativo(contexto, contexto.dir_skills)
    for persona in sorted(contexto.personas):
        if persona not in slugs_em_disco:
            contexto.falha(
                ARQUIVO_DOMINIOS, f"persona {persona} sem skill em {rel_skills}/"
            )
    for slug in sorted(slugs_em_disco - contexto.personas):
        contexto.aviso(
            f"{rel_skills}/{slug}",
            "skill sem persona no roster, confirme se e skill de ferramenta",
        )
    for slug in sorted(slugs_em_disco):
        if not (contexto.dir_skills / slug / "SKILL.md").is_file():
            contexto.falha(f"{rel_skills}/{slug}", "skill sem SKILL.md")


def checar_advisors(contexto: Contexto) -> None:
    if not (contexto.raiz / ARQUIVO_ADVISORS).is_file():
        return
    if contexto.advisors is None:
        contexto.falha(ARQUIVO_ADVISORS, contexto.erro_advisors or "ilegivel")
        return
    entradas = entradas_de_advisor(contexto)
    if not entradas:
        contexto.aviso(ARQUIVO_ADVISORS, "registro presente sem nenhuma capability")
    capabilities_vistas: set[str] = set()
    for indice, entrada in enumerate(entradas, start=1):
        rotulo = f"advisor {indice}"
        capability = entrada.get("capability")
        if not isinstance(capability, str) or not capability:
            contexto.falha(ARQUIVO_ADVISORS, f"{rotulo} sem capability")
            capability = f"<{rotulo}>"
        elif capability in capabilities_vistas:
            contexto.falha(ARQUIVO_ADVISORS, f"capability duplicada, {capability}")
        else:
            capabilities_vistas.add(capability)
        if entrada.get("mode") != MODO_CONSTANTE:
            contexto.falha(
                ARQUIVO_ADVISORS,
                f"{capability} com mode diferente de {MODO_CONSTANTE}, invariante I1",
            )
        chamadores = entrada.get("allowed_callers") or []
        if not isinstance(chamadores, list):
            contexto.falha(ARQUIVO_ADVISORS, f"{capability} allowed_callers nao e lista")
            chamadores = []
        for chamador in chamadores:
            if contexto.personas and chamador not in contexto.personas:
                contexto.falha(
                    ARQUIVO_ADVISORS,
                    f"{capability} permite chamador fora do roster, {chamador}",
                )
        binding = entrada.get("binding")
        binding_kind = entrada.get("binding_kind")
        if binding_kind not in BINDING_KINDS_VALIDOS:
            contexto.falha(
                ARQUIVO_ADVISORS, f"{capability} binding_kind invalido, {binding_kind}"
            )
        if binding_kind == "skill":
            contexto.aviso(
                ARQUIVO_ADVISORS,
                f"{capability} com binding_kind skill, prefira agent pelo isolamento, "
                "invariante I4",
            )
        texto_marcas = " ".join(
            str(entrada.get(campo, "")) for campo in ("capability", "notes")
        ).lower()
        if binding is not None and any(m in texto_marcas for m in MARCAS_DE_FIXTURE):
            contexto.falha(
                ARQUIVO_ADVISORS,
                f"{capability} e fixture com binding preenchido, kill switch exige "
                "binding nulo em repouso",
            )
    nomes = nomes_de_advisor(contexto)
    if not nomes:
        return
    if contexto.dominios:
        dominios = contexto.dominios.get("dominios")
        for entrada in dominios if isinstance(dominios, list) else []:
            if not isinstance(entrada, dict):
                continue
            envolvidos = [entrada.get("dono")] + list(entrada.get("codonos", []) or [])
            for envolvido in envolvidos:
                if envolvido in nomes:
                    contexto.falha(
                        ARQUIVO_DOMINIOS,
                        f"advisor {envolvido} e dono ou codono de "
                        f"{entrada.get('caminho')}, consulta nao e handoff, invariante I1",
                    )
    arquivo_ledger = contexto.raiz / ARQUIVO_LEDGER
    if arquivo_ledger.is_file():
        for numero, linha in enumerate(
            arquivo_ledger.read_text(encoding="utf-8-sig").splitlines(), start=1
        ):
            if not linha.strip():
                continue
            try:
                item = json.loads(linha)
            except json.JSONDecodeError:
                continue
            for campo in ("de", "para"):
                if item.get(campo) in nomes:
                    contexto.falha(
                        f"{ARQUIVO_LEDGER}:{numero}",
                        f"advisor {item[campo]} como {campo} de transito, consulta "
                        "nao e handoff, invariante I1",
                    )
    bindings = {
        entrada["binding"]
        for entrada in entradas_de_advisor(contexto)
        if isinstance(entrada.get("binding"), str)
    }
    if bindings:
        for arquivo in arquivos_de_regra_viva(contexto):
            if arquivo == contexto.raiz / ARQUIVO_ADVISORS:
                continue
            texto = arquivo.read_text(encoding="utf-8-sig", errors="replace")
            for numero, linha in linhas_fora_de_fence(texto):
                for binding in sorted(bindings):
                    if binding in linha:
                        contexto.falha(
                            f"{relativo(contexto, arquivo)}:{numero}",
                            f"nome externo {binding} fora do registro de advisors",
                        )


def arquivos_de_regra_viva(contexto: Contexto) -> list[Path]:
    arquivos: list[Path] = []
    for rel in (ARQUIVO_DOMINIOS, ARQUIVO_ADVISORS, *ARQUIVOS_DE_REGRA_RAIZ):
        arquivo = contexto.raiz / rel
        if arquivo.is_file():
            arquivos.append(arquivo)
    if contexto.dir_skills is not None:
        arquivos.extend(sorted(contexto.dir_skills.rglob("SKILL.md")))
    for dir_agents in contexto.dirs_agents:
        arquivos.extend(sorted(dir_agents.glob("*.md")))
    return arquivos


def checar_caminho_usuario(contexto: Contexto) -> None:
    for arquivo in arquivos_de_regra_viva(contexto):
        texto = arquivo.read_text(encoding="utf-8-sig", errors="replace")
        rel = relativo(contexto, arquivo)
        for numero, linha in linhas_fora_de_fence(texto):
            for padrao, nome in PADROES_CAMINHO_USUARIO:
                if padrao.search(linha):
                    contexto.falha(
                        f"{rel}:{numero}",
                        f"regra viva cita {nome}, acople por capability e binding, "
                        "invariante I6",
                    )


def checar_transito_unico(contexto: Contexto) -> None:
    area_squad = contexto.raiz / ".squad"
    if not area_squad.is_dir():
        return
    ledger = contexto.raiz / ARQUIVO_LEDGER
    for arquivo in sorted(area_squad.rglob("*.jsonl")):
        if arquivo != ledger:
            contexto.falha(
                relativo(contexto, arquivo),
                "segundo mecanismo de transito, consolide no ledger unico, invariante I5",
            )
    for pasta in sorted(area_squad.rglob("*")):
        if pasta.is_dir() and pasta.name.lower() in PASTAS_DE_FILA:
            contexto.falha(
                relativo(contexto, pasta),
                "pasta de fila e segundo mecanismo de transito, invariante I5",
            )


def checar_invocacao(contexto: Contexto) -> None:
    re_desligado = re.compile(
        r"^disable-model-invocation:\s*(\S+)\s*$", re.MULTILINE
    )
    for dir_agents in contexto.dirs_agents:
        for arquivo in sorted(dir_agents.glob("*.md")):
            texto = arquivo.read_text(encoding="utf-8-sig", errors="replace")
            bloco = frontmatter(texto)
            encontrado = re_desligado.search(bloco)
            if not encontrado or encontrado.group(1).lower() != "true":
                contexto.falha(
                    relativo(contexto, arquivo),
                    "wrapper sem disable-model-invocation true, invocacao vira "
                    "inferencia, invariante I2",
                )
    if contexto.dir_skills is None:
        return
    for persona in sorted(contexto.personas):
        skill = contexto.dir_skills / persona / "SKILL.md"
        if not skill.is_file():
            continue
        bloco = frontmatter(skill.read_text(encoding="utf-8-sig", errors="replace"))
        if "invoc" not in bloco.lower():
            contexto.aviso(
                relativo(contexto, skill),
                "descricao sem clausula de invocacao explicita, invariante I2 so "
                "vale se declarado",
            )


CHECAGENS = {
    "estrutura": checar_estrutura,
    "dominios": checar_dominios,
    "ledger": checar_ledger,
    "personas": checar_personas,
    "advisors": checar_advisors,
    "caminho-usuario": checar_caminho_usuario,
    "transito-unico": checar_transito_unico,
    "invocacao": checar_invocacao,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validador portavel de squad agentica")
    parser.add_argument(
        "--raiz",
        default=".",
        help="raiz do repositorio alvo, default diretorio corrente",
    )
    parser.add_argument(
        "--check",
        action="append",
        choices=sorted(CHECAGENS),
        dest="checagens",
        help="roda apenas a checagem indicada, repetivel",
    )
    parser.add_argument(
        "--estrito",
        action="store_true",
        help="avisos tambem reprovam",
    )
    parser.add_argument(
        "--lista",
        action="store_true",
        help="lista as checagens disponiveis e sai",
    )
    argumentos = parser.parse_args(argv)

    if argumentos.lista:
        for nome in CHECAGENS:
            print(nome)
        return 0

    raiz = Path(argumentos.raiz).resolve()
    if not raiz.is_dir():
        print(f"[FALHA] raiz informada nao existe, {raiz}")
        return 2

    if not (raiz / ".squad").is_dir():
        print(f"[FALHA] Estrutura base ausente. Execute a skill squad-setup primeiro para inicializar a squad em {raiz}")
        return 1

    contexto = montar_contexto(raiz)
    selecionadas = argumentos.checagens or list(CHECAGENS)
    for nome in selecionadas:
        CHECAGENS[nome](contexto)

    for aviso in contexto.avisos:
        print(aviso)
    for falha in contexto.falhas:
        print(falha)
    reprovado = bool(contexto.falhas) or (argumentos.estrito and contexto.avisos)
    print(
        f"[{'REPROVADO' if reprovado else 'OK'}] {len(selecionadas)} checagens, "
        f"{len(contexto.falhas)} falhas, {len(contexto.avisos)} avisos, raiz {raiz}"
    )
    return 1 if reprovado else 0


if __name__ == "__main__":
    sys.exit(main())
