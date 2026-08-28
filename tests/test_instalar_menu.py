# Testes da SPEC-060, golden path do instalador. Travam o default novo
# do menu de formato, a semantica virada da escolha, os textos que nao
# podem voltar a recomendar formato cruzado e o passo a passo final.

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalar  # noqa: E402
import instalar_gui  # noqa: E402


def _responder_menu(monkeypatch, respostas):
    it = iter(respostas)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(it))


def test_enter_vazio_instala_copilot_por_padrao(monkeypatch, tmp_path):
    _responder_menu(monkeypatch, [""])
    clientes = instalar.obter_clientes(tmp_path, is_global=False)
    assert clientes == [("copilot", tmp_path / ".github")]


def test_opcao_1_e_copilot_e_opcao_2_e_claude(tmp_path):
    assert instalar.obter_clientes(tmp_path, False, escolha="1") == [
        ("copilot", tmp_path / ".github")
    ]
    assert instalar.obter_clientes(tmp_path, False, escolha="2") == [
        ("claude", tmp_path / ".claude")
    ]


def test_ambos_instala_copilot_primeiro(tmp_path):
    clientes = instalar.obter_clientes(tmp_path, False, escolha="3")
    assert clientes == [
        ("copilot", tmp_path / ".github"),
        ("claude", tmp_path / ".claude"),
    ]


def test_global_usa_pasta_copilot_propria(tmp_path):
    clientes = instalar.obter_clientes(tmp_path, True, escolha="3")
    assert clientes == [
        ("copilot", tmp_path / ".copilot"),
        ("claude", tmp_path / ".claude"),
    ]


def test_gui_segue_mesma_semantica_de_escolha(tmp_path):
    assert instalar_gui.obter_clientes(tmp_path, False, "1") == [
        ("copilot", tmp_path / ".github")
    ]
    assert instalar_gui.obter_clientes(tmp_path, False, "2") == [
        ("claude", tmp_path / ".claude")
    ]
    assert instalar_gui.obter_clientes(tmp_path, True, "1") == [
        ("copilot", tmp_path / ".copilot")
    ]


def test_menu_nao_recomenda_formato_claude_nem_formato_universal(
    monkeypatch, tmp_path, capsys
):
    _responder_menu(monkeypatch, [""])
    instalar.obter_clientes(tmp_path, is_global=False)
    saida = capsys.readouterr().out
    assert "funcionará para ambos" not in saida
    assert "Recomendado para quem usa Claude" not in saida
    assert "1 - Formato Copilot" in saida
    assert "2 - Formato Claude" in saida


def test_menu_avisa_perda_de_funcao_em_formato_cruzado(monkeypatch, tmp_path, capsys):
    _responder_menu(monkeypatch, [""])
    instalar.obter_clientes(tmp_path, is_global=False)
    saida = capsys.readouterr().out
    assert "parecer funcionar" in saida
    assert "delegação automática" in saida


def test_primeiros_passos_copilot_ensina_seletor_e_convida_docs(capsys, tmp_path):
    instalar.imprimir_primeiros_passos([("copilot", tmp_path / ".github")])
    saida = capsys.readouterr().out
    assert "squad-triagem" in saida
    assert "seletor" in saida
    assert "não é opcional" in saida
    assert "quero montar uma squad nova do zero" in saida
    assert "index.html" in saida
    assert "prompts_respostas_fabrica.demo" in saida


def test_primeiros_passos_claude_sem_exigencia_de_seletor(capsys, tmp_path):
    instalar.imprimir_primeiros_passos([("claude", tmp_path / ".claude")])
    saida = capsys.readouterr().out
    assert "squad-triagem" in saida
    assert "seletor" not in saida
    assert "index.html" in saida


def test_primeiros_passos_ambos_traz_lembrete_de_conflito(capsys, tmp_path):
    instalar.imprimir_primeiros_passos(
        [("copilot", tmp_path / ".github"), ("claude", tmp_path / ".claude")]
    )
    saida = capsys.readouterr().out
    assert "conflito" in saida


def test_primeiros_passos_global_orienta_instalacao_por_projeto(capsys, tmp_path):
    instalar.imprimir_primeiros_passos(
        [("copilot", tmp_path / ".copilot")], is_global=True
    )
    saida = capsys.readouterr().out
    assert "--destino" in saida
    assert "index.html" in saida
    assert "seletor" not in saida


def test_instalacao_termina_com_primeiros_passos(tmp_path, capsys):
    instalar.instalar([("copilot", tmp_path / ".github")], is_global=False)
    saida = capsys.readouterr().out
    assert "Instalação concluída com sucesso!" in saida
    assert "Primeiros passos no GitHub Copilot" in saida
