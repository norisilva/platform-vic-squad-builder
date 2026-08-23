"""SPEC-038, Fluxo 1, correcao de rumo pos revisao. Testes de unidade do
motor de bloco condicional `{{#if_hub}}`, isolados do disco, chamando
`_validar_marcadores_if_hub` e `_resolver_condicionais_hub` direto, sem
passar por `squad_builder.py` nem escrever arquivo nenhum.

Achado real que motiva este arquivo, `RE_IF_HUB` sozinha e uma unica
regex DOTALL nao gulosa, ela casa da abertura ate o PROXIMO
`{{/if_hub}}` que aparecer no texto, mesmo que pertenca a um segundo
bloco mais abaixo. Bloco 1 sem fechamento seguido de bloco 2 bem formado
funde os dois num casamento so e apaga o paragrafo do bloco 1 inteiro
mais o texto entre eles, em silencio, sem nenhum token orfao sobrando
pro checador do fim de `main()` pegar. `_validar_marcadores_if_hub` e a
pre-passada que fecha essa lacuna, validando os tres marcadores par a
par ANTES da regex de resolucao rodar. Testada aqui isolada porque a
suite de ponta a ponta so prova que os doze arquivos reais de hoje, todos
balanceados 1 pra 1 pra 1, saem corretos, nunca alimenta o motor com
entrada malformada de proposito.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import squad_instantiator as si  # noqa: E402


def test_bloco_unico_com_else_resolve_ramo_hub():
    conteudo = "antes {{#if_hub}}texto hub{{else}}texto unico{{/if_hub}} depois"
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")
    assert si._resolver_condicionais_hub(conteudo, eh_hub=True) == "antes texto hub depois"


def test_bloco_unico_com_else_resolve_ramo_unico():
    conteudo = "antes {{#if_hub}}texto hub{{else}}texto unico{{/if_hub}} depois"
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")
    assert si._resolver_condicionais_hub(conteudo, eh_hub=False) == "antes texto unico depois"


def test_bloco_sem_else_ramo_hub_usa_o_texto_do_if():
    conteudo = "antes {{#if_hub}}so existe no hub{{/if_hub}} depois"
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")
    assert si._resolver_condicionais_hub(conteudo, eh_hub=True) == "antes so existe no hub depois"


def test_bloco_sem_else_ramo_unico_vira_texto_vazio():
    """Sem {{else}}, a SPEC declara que o ramo unico vira texto vazio,
    nunca sobra do texto do bloco hub nem erro."""
    conteudo = "antes {{#if_hub}}so existe no hub{{/if_hub}} depois"
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")
    assert si._resolver_condicionais_hub(conteudo, eh_hub=False) == "antes  depois"


def test_multiplos_blocos_bem_formados_nao_vazam_um_no_outro():
    """Dois blocos independentes no mesmo arquivo, cada um com o proprio
    par abertura/fechamento. Prova que o ramo escolhido de um bloco nunca
    contamina o outro, nem no sentido hub nem no sentido unico."""
    conteudo = (
        "Paragrafo 1. {{#if_hub}}A{{else}}B{{/if_hub}} meio.\n"
        "Paragrafo 2. {{#if_hub}}C{{else}}D{{/if_hub}} fim."
    )
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")

    resolvido_hub = si._resolver_condicionais_hub(conteudo, eh_hub=True)
    assert resolvido_hub == "Paragrafo 1. A meio.\nParagrafo 2. C fim."
    assert "B" not in resolvido_hub
    assert "D" not in resolvido_hub

    resolvido_unico = si._resolver_condicionais_hub(conteudo, eh_hub=False)
    assert resolvido_unico == "Paragrafo 1. B meio.\nParagrafo 2. D fim."
    assert "A" not in resolvido_unico
    assert "C" not in resolvido_unico


def test_arquivo_sem_nenhum_marcador_passa_ileso():
    conteudo = "prosa comum, nenhum bloco condicional aqui.\n"
    si._validar_marcadores_if_hub(conteudo, "arquivo.md")
    assert si._resolver_condicionais_hub(conteudo, eh_hub=True) == conteudo
    assert si._resolver_condicionais_hub(conteudo, eh_hub=False) == conteudo


def test_bloco_sem_fechamento_seguido_de_bloco_bem_formado_estoura_erro():
    """O repro real da revisao. Bloco 1, aberto na linha 1, perde o
    {{/if_hub}}, bloco 2 mais abaixo esta perfeito. RE_IF_HUB sozinha
    fundiria os dois em silencio, casando a abertura da linha 1 com o
    {{/if_hub}} do bloco 2. A pre-passada recusa antes disso acontecer,
    citando a abertura pendente da linha 1 e a nova abertura da linha 2
    que a esbarrou, mesmo diagnostico de aninhamento indevido, e e
    exatamente isso, o parser sequencial nunca sabe se o autor esqueceu
    de fechar o bloco 1 ou tentou aninhar de proposito, os dois cenarios
    sao a mesma violacao de ordem."""
    conteudo = (
        "Paragrafo 1. {{#if_hub}}A{{else}}B sem fechamento\n"
        "Paragrafo 2. {{#if_hub}}C{{else}}D{{/if_hub}} fim."
    )
    with pytest.raises(ValueError, match=r"arquivo\.md:2.*linha 1"):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_fechamento_sem_abertura_estoura_erro():
    conteudo = "texto solto {{/if_hub}} depois"
    with pytest.raises(ValueError, match=r"arquivo\.md:1"):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_else_sem_abertura_estoura_erro():
    conteudo = "texto solto {{else}} depois"
    with pytest.raises(ValueError):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_segundo_else_no_mesmo_bloco_estoura_erro():
    conteudo = "{{#if_hub}}A{{else}}B{{else}}C{{/if_hub}}"
    with pytest.raises(ValueError):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_abertura_duplicada_sem_fechamento_previo_estoura_erro():
    """Aninhamento indevido, segundo {{#if_hub}} abre antes do primeiro
    fechar. Nao suportado, deve recusar, nunca tentar resolver aninhado."""
    conteudo = "{{#if_hub}}A{{#if_hub}}B{{/if_hub}}{{/if_hub}}"
    with pytest.raises(ValueError):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_bloco_pendente_no_fim_do_arquivo_estoura_erro():
    conteudo = "prosa antes {{#if_hub}}nunca fecha ate o fim do arquivo"
    with pytest.raises(ValueError, match=r"arquivo\.md:1"):
        si._validar_marcadores_if_hub(conteudo, "arquivo.md")


def test_mensagem_de_erro_cita_arquivo_e_linha():
    conteudo = "linha 1\nlinha 2\n{{/if_hub}} sem abertura\n"
    with pytest.raises(ValueError, match=r"caminho/do/arquivo\.md:3"):
        si._validar_marcadores_if_hub(conteudo, "caminho/do/arquivo.md")
