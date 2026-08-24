"""Parser deterministico do formulario BRD da persona vic-biz, SPEC-029.

Nunca roda LLM. So enxerga o formulario ja preenchido em disco. A funcao
validar implementa em codigo puro Python as mesmas regras publicadas em
schemas/brd.schema.json, hand-rolled, sem dependencia da biblioteca
jsonschema, mesmo principio de scripts/qa_context_validator.py na
Fabrica. Formulario invalido produz linhas PENDENTE e nunca escreve
nada em disco. Formulario valido produz brd.json e brd.md
deterministicos, o mesmo dicionario sempre produz o mesmo par de
arquivos, byte a byte.

Uso
    python brd_parser.py <arquivo_form> --out-dir .squad/planning/discovery
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from formulario_parser_common import (  # noqa: E402
    extrair_bloco_unico,
    extrair_todos_blocos,
    parse_chave_valor,
    remover_blocos,
)

CAMPOS_ESCALARES = ["titulo", "problema"]
CAMPOS_LISTA = ["objetivos_negocio", "escopo_incluido", "escopo_excluido", "restricoes"]
CAMPOS_LISTA_OBRIGATORIOS = ["objetivos_negocio", "escopo_incluido"]
PODER_DECISAO_VALIDOS = ["alto", "medio", "baixo"]
CAMPOS_CONHECIDOS = set(CAMPOS_ESCALARES) | set(CAMPOS_LISTA) | {"stakeholders", "metricas_sucesso"}


def slugificar(titulo: str) -> str:
    """Deterministico, o mesmo titulo sempre vira o mesmo slug, minusculo, sem acento, hifen."""
    normalizado = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode("ascii")
    minusculo = normalizado.lower().strip()
    com_hifen = re.sub(r"[^a-z0-9]+", "-", minusculo)
    return com_hifen.strip("-") or "iniciativa"


def _parse_lista(valor: str) -> list:
    if not valor:
        return []
    return [item.strip() for item in valor.split(";") if item.strip()]


def parse_form(texto: str) -> dict:
    """Le o formulario e devolve um dict cru, sem aplicar nenhuma regra de negocio.

    Campo ausente no formulario vira string vazia ou lista vazia no dict
    cru, a funcao validar e a unica responsavel por decidir o que e
    obrigatorio. Separar parse de validacao permite validar um brd.json
    ja existente em disco, sem depender de re-parsear o formulario
    original, util pra etapas futuras que so precisam confirmar que um
    brd.json valido ja existe.
    """
    corpo = extrair_bloco_unico(texto, "BRD_FORM_INICIO", "BRD_FORM_FIM")
    if corpo is None:
        return {"_erro_estrutural": "bloco BRD_FORM_INICIO/BRD_FORM_FIM nao encontrado"}

    blocos_stakeholder = extrair_todos_blocos(corpo, "STAKEHOLDER_INICIO", "STAKEHOLDER_FIM")
    blocos_metrica = extrair_todos_blocos(corpo, "METRICA_INICIO", "METRICA_FIM")

    corpo_escalar = remover_blocos(corpo, "STAKEHOLDER_INICIO", "STAKEHOLDER_FIM")
    corpo_escalar = remover_blocos(corpo_escalar, "METRICA_INICIO", "METRICA_FIM")
    dados_planos = parse_chave_valor(corpo_escalar)

    dados: dict = {}
    for campo in CAMPOS_ESCALARES:
        dados[campo] = dados_planos.get(campo, "").strip()
    for campo in CAMPOS_LISTA:
        dados[campo] = _parse_lista(dados_planos.get(campo, ""))

    dados["stakeholders"] = [parse_chave_valor(bloco) for bloco in blocos_stakeholder]
    dados["metricas_sucesso"] = [parse_chave_valor(bloco) for bloco in blocos_metrica]

    return dados


def validar(dados: dict) -> list:
    """Retorna lista de linhas PENDENTE, vazia se dados esta completo e valido.

    Mesma forma de scripts/qa_context_validator.py, funcao pura,
    reutilizavel tanto pelo parser do formulario quanto por uma etapa
    futura que precise confirmar um brd.json ja gravado em disco antes
    de comecar, ver README de .squad/planning/discovery/.
    """
    if "_erro_estrutural" in dados:
        return [f"PENDENTE: formulario ({dados['_erro_estrutural']})"]

    pendencias = []

    for campo in CAMPOS_ESCALARES:
        if not dados.get(campo, "").strip():
            pendencias.append(f"PENDENTE: {campo} (vazio)")

    for campo in CAMPOS_LISTA_OBRIGATORIOS:
        if not dados.get(campo):
            pendencias.append(f"PENDENTE: {campo} (vazio, use ; para separar itens)")

    stakeholders = dados.get("stakeholders", [])
    if not stakeholders:
        pendencias.append("PENDENTE: stakeholders (nenhum bloco STAKEHOLDER_INICIO/STAKEHOLDER_FIM encontrado, minimo 1)")
    for indice, stakeholder in enumerate(stakeholders, start=1):
        nome = stakeholder.get("nome", "").strip()
        papel = stakeholder.get("papel", "").strip()
        poder = stakeholder.get("poder_decisao", "").strip().lower()
        if not nome:
            pendencias.append(f"PENDENTE: stakeholder {indice} nome (vazio)")
        if not papel:
            pendencias.append(f"PENDENTE: stakeholder {indice} papel (vazio)")
        if poder not in PODER_DECISAO_VALIDOS:
            pendencias.append(f"PENDENTE: stakeholder {indice} poder_decisao (invalido, use um de {PODER_DECISAO_VALIDOS})")

    metricas = dados.get("metricas_sucesso", [])
    if not metricas:
        pendencias.append("PENDENTE: metricas_sucesso (nenhum bloco METRICA_INICIO/METRICA_FIM encontrado, minimo 1)")
    for indice, metrica in enumerate(metricas, start=1):
        nome = metrica.get("nome", "").strip()
        meta = metrica.get("meta", "").strip()
        if not nome:
            pendencias.append(f"PENDENTE: metrica {indice} nome (vazio)")
        if not meta:
            pendencias.append(f"PENDENTE: metrica {indice} meta (vazio)")

    desconhecidos = set(dados.keys()) - CAMPOS_CONHECIDOS
    if desconhecidos:
        pendencias.append(f"PENDENTE: campos desconhecidos ({sorted(desconhecidos)})")

    return pendencias


def normalizar(dados: dict) -> dict:
    """Aplica so normalizacao de formato, nunca decide o que e obrigatorio.

    Chamado apos validar() confirmar dados completos, garante que
    poder_decisao sempre sai em minusculo e que campos de texto nunca
    carregam espaco nas pontas no artefato final.
    """
    normalizado = {
        "titulo": dados["titulo"].strip(),
        "problema": dados["problema"].strip(),
        "objetivos_negocio": [item.strip() for item in dados["objetivos_negocio"]],
        "escopo_incluido": [item.strip() for item in dados["escopo_incluido"]],
        "escopo_excluido": [item.strip() for item in dados["escopo_excluido"]],
        "restricoes": [item.strip() for item in dados["restricoes"]],
        "stakeholders": [
            {
                "nome": s.get("nome", "").strip(),
                "papel": s.get("papel", "").strip(),
                "poder_decisao": s.get("poder_decisao", "").strip().lower(),
            }
            for s in dados["stakeholders"]
        ],
        "metricas_sucesso": [
            {"nome": m.get("nome", "").strip(), "meta": m.get("meta", "").strip()}
            for m in dados["metricas_sucesso"]
        ],
    }
    return normalizado


def renderizar_markdown(dados: dict) -> str:
    """Gera brd.md deterministico a partir do dict normalizado, mesma entrada sempre vira mesma saida."""
    linhas = [f"# BRD, {dados['titulo']}", "", "## Problema", "", dados["problema"], ""]

    linhas.append("## Objetivos de Negocio")
    linhas.append("")
    linhas.extend(f"- {item}" for item in dados["objetivos_negocio"])
    linhas.append("")

    linhas.append("## Stakeholders")
    linhas.append("")
    linhas.append("| nome | papel | poder de decisao |")
    linhas.append("|---|---|---|")
    linhas.extend(f"| {s['nome'].replace('|', '&#124;')} | {s['papel'].replace('|', '&#124;')} | {s['poder_decisao']} |" for s in dados["stakeholders"])
    linhas.append("")

    linhas.append("## Metricas de Sucesso")
    linhas.append("")
    linhas.append("| metrica | meta |")
    linhas.append("|---|---|")
    linhas.extend(f"| {m['nome'].replace('|', '&#124;')} | {m['meta'].replace('|', '&#124;')} |" for m in dados["metricas_sucesso"])
    linhas.append("")

    linhas.append("## Escopo Incluido")
    linhas.append("")
    linhas.extend(f"- {item}" for item in dados["escopo_incluido"])
    linhas.append("")

    linhas.append("## Escopo Excluido")
    linhas.append("")
    linhas.extend(f"- {item}" for item in dados["escopo_excluido"]) if dados["escopo_excluido"] else linhas.append("Nenhum item excluido registrado.")
    linhas.append("")

    linhas.append("## Restricoes")
    linhas.append("")
    linhas.extend(f"- {item}" for item in dados["restricoes"]) if dados["restricoes"] else linhas.append("Nenhuma restricao registrada.")
    linhas.append("")

    return "\n".join(linhas)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Parser deterministico do formulario BRD, SPEC-029.")
    parser.add_argument("arquivo_form", help="Caminho do formulario BRD preenchido")
    parser.add_argument("--out-dir", required=True, help="Pasta base de saida, tipicamente .squad/planning/discovery")
    args = parser.parse_args(argv)

    caminho_form = Path(args.arquivo_form)
    if not caminho_form.is_file():
        print(f"[ERRO] formulario nao encontrado, {caminho_form}", file=sys.stderr)
        return 2

    try:
        texto = caminho_form.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print(f"[ERRO] formulario de entrada deve estar salvo em UTF-8: {caminho_form}", file=sys.stderr)
        return 2

    dados_crus = parse_form(texto)
    pendencias = validar(dados_crus)

    if pendencias:
        for pendencia in pendencias:
            print(pendencia)
        return 1

    dados = normalizar(dados_crus)
    slug = slugificar(dados["titulo"])
    destino_dir = Path(args.out_dir) / slug
    destino_dir.mkdir(parents=True, exist_ok=True)

    brd_json_path = destino_dir / "brd.json"
    brd_md_path = destino_dir / "brd.md"

    if brd_json_path.exists():
        try:
            existente = json.loads(brd_json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existente = None  # se o existente ta quebrado, permite sobregravar
        if isinstance(existente, dict) and existente.get("titulo") != dados["titulo"]:
            print(f"[ERRO] colisao de slug: a pasta '{slug}' ja abriga iniciativa com titulo diferente ('{existente.get('titulo')}').", file=sys.stderr)
            return 3
        # existente None ou nao e objeto, por exemplo lista, permite sobregravar

    brd_json_path.write_text(json.dumps(dados, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    brd_md_path.write_text(renderizar_markdown(dados), encoding="utf-8")

    # Correcao de rumo, SPEC-045/046. SKILL.md ja prometia a mesma
    # disciplina de limpeza que intake_parser.py aplica a intake_form.tmp,
    # mas nenhum script de vic-biz apagava o formulario de fato ate aqui.
    # So apaga nome que segue a convencao *.tmp, nunca um arquivo real que
    # o humano nomeou por conta propria.
    if caminho_form.suffix == ".tmp":
        caminho_form.unlink(missing_ok=True)

    print(f"[OK] {brd_json_path} e {brd_md_path} gerados")
    return 0


if __name__ == "__main__":
    sys.exit(main())
