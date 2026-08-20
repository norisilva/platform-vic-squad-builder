"""Testes do validador deterministico do ledger.

Cada teste constroi um ledger sintetico numa raiz temporaria e afirma que a
falha certa aparece, ou que nenhuma aparece. A comparacao com HEAD e testada
direto na funcao pura, sem depender de git.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import ledger_validator as lv

ATORES = {"brad-arch", "brad-dev", "brad-qa", "squad", "humano"}

BOM = b"\xef\xbb\xbf"


def linha(**sobrescritas: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "id": "SQ-001",
        "tipo": "decisao",
        "status": "fechado",
        "de": "brad-arch",
        "para": "squad",
        "data": "2026-08-16",
        "titulo": "Linha de teste",
    }
    base.update(sobrescritas)
    return base


def serializar(*itens: dict[str, Any]) -> bytes:
    corpo = "".join(json.dumps(item) + "\n" for item in itens)
    return corpo.encode("utf-8")


def gravar(raiz: Path, conteudo: bytes) -> None:
    pasta = raiz / ".squad" / "management"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "LEDGER.jsonl").write_bytes(conteudo)


def validar(raiz: Path) -> list[str]:
    return lv.validar_ledger(raiz, ATORES, comparar_head=False)


def contem(falhas: list[str], trecho: str) -> bool:
    return any(trecho in falha for falha in falhas)


def test_ledger_integro_sem_falhas(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha()))
    assert validar(tmp_path) == []


def test_ledger_ausente(tmp_path: Path) -> None:
    falhas = validar(tmp_path)
    assert contem(falhas, "ledger ausente")


def test_bom_reprovado(tmp_path: Path) -> None:
    gravar(tmp_path, BOM + serializar(linha()))
    assert contem(validar(tmp_path), "BOM")


def test_crlf_reprovado(tmp_path: Path) -> None:
    conteudo = serializar(linha()).replace(b"\n", b"\r\n")
    gravar(tmp_path, conteudo)
    assert contem(validar(tmp_path), "CRLF")


def test_retorno_de_carro_no_meio_da_linha(tmp_path: Path) -> None:
    conteudo = serializar(linha()).replace(b"Linha de teste", b"antes\rdepois")
    gravar(tmp_path, conteudo)
    assert contem(validar(tmp_path), "retorno de carro")


def test_bytes_fora_de_utf8(tmp_path: Path) -> None:
    conteudo = serializar(linha(titulo="diretorio"))
    conteudo = conteudo.replace(b"diretorio", b"diret\xf3rio")
    gravar(tmp_path, conteudo)
    falhas = validar(tmp_path)
    assert contem(falhas, "fora de UTF-8")
    assert all(falha.isascii() for falha in falhas)


def test_acento_escapado_reprovado_no_valor(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(titulo="coordenacao")))
    assert validar(tmp_path) == []
    titulo_acentuado = "coordena" + chr(231) + chr(227) + "o"
    gravar(tmp_path, serializar(linha(titulo=titulo_acentuado)))
    assert contem(validar(tmp_path), "fora de ASCII no campo titulo")


def test_acento_em_bytes_crus_reprovado(tmp_path: Path) -> None:
    titulo_acentuado = "coordena" + chr(231) + chr(227) + "o"
    corpo = json.dumps(linha(titulo=titulo_acentuado), ensure_ascii=False)
    gravar(tmp_path, corpo.encode("utf-8") + b"\n")
    assert contem(validar(tmp_path), "caractere fora de ASCII")


def test_sem_newline_final(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha())[:-1])
    assert contem(validar(tmp_path), "sem newline final")


def test_linha_em_branco_no_meio(tmp_path: Path) -> None:
    conteudo = serializar(linha()) + b"\n" + serializar(linha(id="SQ-002"))
    gravar(tmp_path, conteudo)
    assert contem(validar(tmp_path), "linha em branco")


def test_json_invalido(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha()) + b"{quebrado\n")
    assert contem(validar(tmp_path), "JSON invalido")


def test_linha_nao_e_objeto(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha()) + b"[1, 2]\n")
    assert contem(validar(tmp_path), "nao e um objeto JSON")


def test_campo_desconhecido(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(extra="x")))
    assert contem(validar(tmp_path), "campo desconhecido, extra")


def test_campo_obrigatorio_ausente(tmp_path: Path) -> None:
    item = linha()
    del item["titulo"]
    gravar(tmp_path, serializar(item))
    assert contem(validar(tmp_path), "campo obrigatorio ausente, titulo")


def test_campo_obrigatorio_vazio(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(titulo="   ")))
    assert contem(validar(tmp_path), "vazio ou nao textual, titulo")


def test_campo_obrigatorio_nao_textual(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(titulo=7)))
    assert contem(validar(tmp_path), "vazio ou nao textual, titulo")


def test_tipo_invalido(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(tipo="pedido")))
    assert contem(validar(tmp_path), "tipo invalido, pedido")


def test_status_invalido(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(status="pendente")))
    assert contem(validar(tmp_path), "status invalido, pendente")


def test_data_invalida_no_calendario(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(data="2026-13-45")))
    assert contem(validar(tmp_path), "data invalida no calendario")


def test_data_fora_do_padrao(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(data="16/08/2026")))
    assert contem(validar(tmp_path), "data fora do padrao AAAA-MM-DD")


def test_data_sem_zero_a_esquerda_reprovada(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(data="2026-8-16")))
    assert contem(validar(tmp_path), "data fora do padrao AAAA-MM-DD")


def test_id_fora_do_padrao(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(id="SQ-1")))
    assert contem(validar(tmp_path), "id fora do padrao")


def test_id_duplicado(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(), linha(titulo="Outra")))
    falhas = validar(tmp_path)
    assert contem(falhas, "id duplicado, SQ-001")
    assert contem(falhas, "resolva o merge")


def test_sequencia_com_buraco(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(), linha(id="SQ-003")))
    assert contem(validar(tmp_path), "faltam SQ-002")


def test_ator_desconhecido(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(de="ninguem")))
    assert contem(validar(tmp_path), "de desconhecido, ninguem")


def test_caminho_morto_em_item_vivo(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(status="aberto", caminhos=["nao/existe.md"])))
    assert contem(validar(tmp_path), "caminho citado nao existe")


def test_caminho_morto_em_item_fechado_isento(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(status="fechado", caminhos=["nao/existe.md"])))
    assert validar(tmp_path) == []


def test_caminho_planejado_isento(tmp_path: Path) -> None:
    caminhos = ["novo/arquivo.md (planejado)"]
    gravar(tmp_path, serializar(linha(status="aberto", caminhos=caminhos)))
    assert validar(tmp_path) == []


def test_caminho_existente_em_item_vivo(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "nota.md").write_text("ok", encoding="utf-8")
    gravar(tmp_path, serializar(linha(status="aberto", caminhos=["docs/nota.md"])))
    assert validar(tmp_path) == []


def test_caminhos_nao_e_lista(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(caminhos="docs/nota.md")))
    assert contem(validar(tmp_path), "caminhos nao e uma lista")


def test_entrada_de_caminhos_nao_textual(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(caminhos=[7])))
    assert contem(validar(tmp_path), "entrada de caminhos vazia ou nao textual")


def test_ref_nao_textual(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(ref=9)))
    assert contem(validar(tmp_path), "campo ref nao e texto")


def _itens_de(*linhas_json: dict[str, Any]) -> tuple[dict[str, Any], dict[str, int]]:
    textos = [json.dumps(item) for item in linhas_json]
    _, itens, posicoes = lv.validar_itens(textos, ATORES, Path("."))
    return itens, posicoes


def test_head_delecao_proibida() -> None:
    itens, posicoes = _itens_de(linha(id="SQ-002", titulo="Sobrevivente"))
    texto_head = json.dumps(linha()) + "\n"
    falhas = lv.validar_contra_head(texto_head, itens, posicoes)
    assert contem(falhas, "SQ-001")
    assert contem(falhas, "delecao")


def test_head_campo_imutavel_alterado() -> None:
    itens, posicoes = _itens_de(linha(titulo="Titulo novo"))
    texto_head = json.dumps(linha(titulo="Titulo original")) + "\n"
    falhas = lv.validar_contra_head(texto_head, itens, posicoes)
    assert contem(falhas, "campo imutavel alterado em SQ-001, titulo")


def test_head_status_e_caminhos_mutaveis() -> None:
    atual = linha(status="fechado", caminhos=["a.md"], detalhe="novo")
    itens, posicoes = _itens_de(atual)
    antigo = linha(status="aberto", caminhos=["b.md"])
    texto_head = json.dumps(antigo) + "\n"
    assert lv.validar_contra_head(texto_head, itens, posicoes) == []


def test_head_indisponivel_degrada_sem_falha(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha()))
    assert lv.validar_ledger(tmp_path, ATORES, comparar_head=True) == []


def test_lixo_binario_nao_estoura(tmp_path: Path) -> None:
    gravar(tmp_path, b"\x00\xff\xfe\x00{\x9c lixo \r\x80\n\xef\xbb\xbf")
    falhas = validar(tmp_path)
    assert isinstance(falhas, list)
    assert falhas
    assert all(falha.isascii() for falha in falhas)


def gravar_dominios(raiz: Path, conteudo: bytes) -> None:
    pasta = raiz / ".squad" / "management"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "DOMINIOS.yaml").write_bytes(conteudo)


def test_atores_do_mapa_valido() -> None:
    atores, aviso = lv.atores_do_mapa({"personas": ["brad-arch", "brad-qa"]})
    assert aviso is None
    assert atores == {"brad-arch", "brad-qa", "squad", "humano"}


def test_atores_do_mapa_indisponivel() -> None:
    atores, aviso = lv.atores_do_mapa(None)
    assert atores == set()
    assert aviso is not None


def test_atores_do_mapa_persona_nao_textual() -> None:
    atores, aviso = lv.atores_do_mapa({"personas": ["a", {"nome": "b"}]})
    assert atores == set()
    assert aviso is not None
    assert "nao textual" in aviso


def test_carregar_atores_ausente(tmp_path: Path) -> None:
    atores, aviso = lv.carregar_atores(tmp_path)
    assert atores == set()
    assert aviso is not None
    assert "ausente" in aviso


def test_carregar_atores_dominios_corrompido(tmp_path: Path) -> None:
    gravar_dominios(tmp_path, b"personas:\n  - coordena\xe7\xe3o\n")
    atores, aviso = lv.carregar_atores(tmp_path)
    assert atores == set()
    assert aviso is not None
    assert "ilegivel" in aviso


def test_carregar_atores_persona_nao_textual(tmp_path: Path) -> None:
    gravar_dominios(tmp_path, b"personas:\n  - nome: nori\n")
    atores, aviso = lv.carregar_atores(tmp_path)
    assert atores == set()
    assert aviso is not None
    assert "nao textual" in aviso


def test_validar_ledger_erro_interno_vira_falha(
    tmp_path: Path, monkeypatch: Any
) -> None:
    gravar(tmp_path, serializar(linha()))

    def explode(bruto: bytes) -> tuple[list[str], list[str]]:
        raise RuntimeError("bug plantado")

    monkeypatch.setattr(lv, "validar_bytes", explode)
    falhas = lv.validar_ledger(tmp_path, ATORES, comparar_head=False)
    assert contem(falhas, "erro interno do validador")


def test_main_verde_devolve_zero(tmp_path: Path, monkeypatch: Any) -> None:
    gravar(tmp_path, serializar(linha(de="brad-arch")))
    gravar_dominios(tmp_path, b"personas:\n  - brad-arch\n")
    monkeypatch.setattr(lv, "RAIZ", tmp_path)
    assert lv.main(["--sem-git"]) == 0


def test_main_corrompido_devolve_um_sem_traceback(
    tmp_path: Path, monkeypatch: Any
) -> None:
    gravar(tmp_path, b"\xff{lixo}\n")
    gravar_dominios(tmp_path, b"personas:\n  - brad-arch\n")
    monkeypatch.setattr(lv, "RAIZ", tmp_path)
    assert lv.main(["--sem-git"]) == 1


def test_checar_ledger_persona_malformada_degrada(
    tmp_path: Path, monkeypatch: Any
) -> None:
    import squad_validator as sv

    gravar(tmp_path, serializar(linha(de="humano")))
    monkeypatch.setattr(sv, "RAIZ", tmp_path)
    contexto = sv.Contexto(dominios={"personas": ["a", {"nome": "b"}]})
    falhas: list[str] = []
    sv.checar_ledger(contexto, falhas)
    assert contem(falhas, "de e para nao validados")


def gravar_arquivo_morto(raiz: Path, conteudo: bytes) -> None:
    pasta = raiz / ".squad" / "management"
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "LEDGER_ARQUIVO.jsonl").write_bytes(conteudo)


def test_uniao_com_arquivo_morto_integra_sequencia(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(id="SQ-003", titulo="Viva")))
    gravar_arquivo_morto(
        tmp_path, serializar(linha(), linha(id="SQ-002", titulo="Outra"))
    )
    assert validar(tmp_path) == []


def test_buraco_na_uniao_reprovado(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(id="SQ-003", titulo="Viva")))
    gravar_arquivo_morto(tmp_path, serializar(linha()))
    assert contem(validar(tmp_path), "faltam SQ-002")


def test_id_duplicado_entre_vivo_e_arquivo_morto(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha()))
    gravar_arquivo_morto(tmp_path, serializar(linha(titulo="Copia")))
    assert contem(validar(tmp_path), "no ledger vivo e no arquivo morto")


def test_status_vivo_no_arquivo_morto_reprovado(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(id="SQ-002", titulo="Viva")))
    gravar_arquivo_morto(tmp_path, serializar(linha(status="aberto")))
    assert contem(validar(tmp_path), "status vivo no arquivo morto")


def test_bytes_do_arquivo_morto_cobrados(tmp_path: Path) -> None:
    gravar(tmp_path, serializar(linha(id="SQ-002", titulo="Viva")))
    gravar_arquivo_morto(tmp_path, serializar(linha()).replace(b"\n", b"\r\n"))
    falhas = validar(tmp_path)
    assert contem(falhas, "LEDGER_ARQUIVO.jsonl")
    assert contem(falhas, "CRLF")


def test_head_delecao_para_arquivo_morto_permitida() -> None:
    antigo = linha(status="aberto")
    texto_head = json.dumps(antigo) + "\n"
    vivos, posicoes = _itens_de(linha(id="SQ-002", titulo="Viva"))
    arquivados, _ = _itens_de(linha(status="fechado"))
    falhas = lv.validar_contra_head(texto_head, vivos, posicoes, arquivados)
    assert falhas == []


def test_head_delecao_sem_arquivo_morto_reprovada() -> None:
    texto_head = json.dumps(linha()) + "\n"
    vivos, posicoes = _itens_de(linha(id="SQ-002", titulo="Viva"))
    falhas = lv.validar_contra_head(texto_head, vivos, posicoes, {})
    assert contem(falhas, "delecao")


def test_head_expurgo_nao_pode_mudar_campo_imutavel() -> None:
    texto_head = json.dumps(linha(titulo="Original")) + "\n"
    vivos, posicoes = _itens_de(linha(id="SQ-002", titulo="Viva"))
    arquivados, _ = _itens_de(linha(titulo="Adulterado"))
    falhas = lv.validar_contra_head(texto_head, vivos, posicoes, arquivados)
    assert contem(falhas, "campo imutavel alterado em SQ-001")


def test_arquivo_morto_congelado_contra_head() -> None:
    congelada = linha()
    atuais, _ = _itens_de(linha(detalhe="mexido"))
    texto_head = json.dumps(congelada) + "\n"
    falhas = lv.validar_arquivo_morto_contra_head(texto_head, atuais)
    assert contem(falhas, "linha do arquivo morto alterada, SQ-001")


def test_arquivo_morto_nao_perde_linha_contra_head() -> None:
    texto_head = json.dumps(linha()) + "\n"
    falhas = lv.validar_arquivo_morto_contra_head(texto_head, {})
    assert contem(falhas, "linha do arquivo morto removida, SQ-001")
