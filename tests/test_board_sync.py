"""Testes de board_sync.py, SPEC-039.

Mesmo padrao de importlib contra copia sintetica em tmp_path que
test_spoke_registrador.py ja usa. Fixture simula um hub vivo com spokes
reais em metadata.spokes, cobrindo roteamento de repo por card, item-add
condicional de Project e label do Jira. Nenhum teste chama gh nem jira de
verdade, tudo roda via --dry-run ou contra geracao de arquivo local,
mesma disciplina que squad_migrator.py e spoke_registrador.py ja seguem.
"""

import base64
import importlib.util
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR_REAL = REPO_ROOT / "template" / ".squad" / "management" / "tools"

# servico-catalogo tem slug proprio, dono diferente do hub de proposito,
# mesmo exemplo que a propria SPEC-039 documenta. servico-sem-slug esta
# registrado mas sem github_repo_slug, cobre o card cujo spoke existe
# porem incompleto. servico-fantasma nunca aparece aqui, cobre o card
# cujo spoke nao foi registrado.
DOMINIOS_HUB = """\
metadata:
  version: "1.0"
  github_repo_slug: "acme/hub-squad"
  topologia: "hub"
  board: "github"
  spokes:
    servico-catalogo:
      github_repo_slug: "parceiro-exemplo/servico-catalogo"
    servico-sem-slug: {}
personas:
  - vic-arch
dominios:
  - caminho: .squad/management/
    dono: vic-arch
"""

DOMINIOS_HUB_COM_PROJECT = """\
metadata:
  version: "1.0"
  github_repo_slug: "acme/hub-squad"
  topologia: "hub"
  board: "github"
  github_project_number: 3
  spokes:
    servico-catalogo:
      github_repo_slug: "parceiro-exemplo/servico-catalogo"
personas:
  - vic-arch
dominios:
  - caminho: .squad/management/
    dono: vic-arch
"""

# metadata sem a chave spokes inteira, cobre o card com servico contra um
# DOMINIOS.yaml que nunca chegou a declarar nenhum spoke, resolver_repo_card
# nao pode estourar KeyError nem TypeError nesse caso, so ErroRoteamento
# tratada.
DOMINIOS_HUB_SEM_BLOCO_SPOKES = """\
metadata:
  version: "1.0"
  github_repo_slug: "acme/hub-squad"
  topologia: "hub"
  board: "github"
personas:
  - vic-arch
dominios:
  - caminho: .squad/management/
    dono: vic-arch
"""

# YAML deliberadamente malformado, colchete de fluxo nunca fechado, cobre
# a propagacao do motivo especifico que carregar_dominios_yaml devolve
# quando o arquivo existe mas nao pode ser interpretado.
DOMINIOS_HUB_YAML_INVALIDO = """\
metadata: [
"""


def _preparar_hub(tmp_path: Path, dominios_yaml_texto: str) -> Path:
    hub = tmp_path / "hub"
    tools_dir = hub / ".squad" / "management" / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    for nome in ("board_sync.py", "dominios_loader.py"):
        (tools_dir / nome).write_bytes((TOOLS_DIR_REAL / nome).read_bytes())
    (hub / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        dominios_yaml_texto, encoding="utf-8"
    )
    return hub


def _carregar_modulo(hub: Path):
    caminho_script = hub / ".squad" / "management" / "tools" / "board_sync.py"
    nome_unico = f"board_sync_teste_{id(hub)}"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def _escrever_cards(hub: Path, cards: list) -> Path:
    caminho = hub / "cards_manifest.json"
    caminho.write_text(json.dumps(cards), encoding="utf-8")
    return caminho


def test_dry_run_roteia_card_com_servico_pro_spoke_e_card_sem_servico_pro_hub(tmp_path, capsys):
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card do hub", "descricao": "x", "persona": "vic-arch", "prioridade": "P1"},
        {"titulo": "Card do spoke", "descricao": "x", "persona": "vic-dev", "prioridade": "P1", "servico": "servico-catalogo"},
    ])

    modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    saida = capsys.readouterr().out
    assert "gh issue create -R acme/hub-squad" in saida
    assert "gh issue create -R parceiro-exemplo/servico-catalogo" in saida
    # DOMINIOS_HUB nao tem github_project_number, item-add nunca aparece
    # aqui, ver os dois testes dedicados abaixo.
    assert "gh project item-add" not in saida
    # Card sem servico nao ganha --label, card com servico ganha, paridade
    # com o label do Jira sem afetar o roteamento do card do hub.
    linha_hub = next(l for l in saida.splitlines() if "Card do hub" in l)
    linha_spoke = next(l for l in saida.splitlines() if "Card do spoke" in l)
    assert "--label" not in linha_hub
    assert '--label "servico-catalogo"' in linha_spoke


def test_dry_run_mostra_item_add_condicional_quando_project_number_presente(tmp_path, capsys):
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB_COM_PROJECT)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card do hub", "descricao": "x", "persona": "vic-arch", "prioridade": "P1"},
    ])

    modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    saida = capsys.readouterr().out
    assert "gh project item-add 3 --owner acme --url" in saida


def test_ausencia_de_project_number_pula_item_add_sem_erro(tmp_path, capsys):
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card do hub", "descricao": "x", "persona": "vic-arch", "prioridade": "P1"},
    ])

    modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    saida = capsys.readouterr().out
    assert "gh issue create -R acme/hub-squad" in saida
    assert "gh project item-add" not in saida
    assert "AVISO" not in saida
    assert "Erro" not in saida


def test_servico_sem_spoke_correspondente_aborta_com_erro_explicito(tmp_path, capsys):
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card fantasma", "descricao": "x", "persona": "vic-arch", "prioridade": "P1", "servico": "servico-fantasma"},
    ])

    with pytest.raises(SystemExit) as excinfo:
        modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    assert excinfo.value.code == 7
    saida_erro = capsys.readouterr().err
    assert "servico-fantasma" in saida_erro
    assert "nao tem spoke registrado" in saida_erro


def test_spoke_registrado_sem_github_repo_slug_tambem_aborta(tmp_path, capsys):
    """Extensao alem do contrato literal da SPEC-039, que so descreve
    falha explicita pra servico sem spoke registrado. Spoke registrado mas
    sem github_repo_slug preenchido, servico-sem-slug na fixture acima, e
    o mesmo tipo de dado incompleto, resolver como string vazia ou None
    criaria `gh issue create -R ""`, mesma classe de bug que
    escrever_ci_yml ja trata como falha explicita em spoke_registrador.py."""
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card sem slug", "descricao": "x", "persona": "vic-arch", "prioridade": "P1", "servico": "servico-sem-slug"},
    ])

    with pytest.raises(SystemExit) as excinfo:
        modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    assert excinfo.value.code == 7
    saida_erro = capsys.readouterr().err
    assert "servico-sem-slug" in saida_erro
    assert "sem github_repo_slug preenchido" in saida_erro


def test_nenhuma_issue_impressa_quando_um_servico_da_lista_e_invalido(tmp_path, capsys):
    """Prova a resolucao em duas passadas, card valido antes do invalido
    na lista nunca chega a imprimir a issue dele, aborta antes de
    qualquer efeito colateral, mesma disciplina de squad_migrator.py e
    spoke_registrador.py, todas as checagens rodam antes da primeira
    escrita."""
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card valido primeiro", "descricao": "x", "persona": "vic-arch", "prioridade": "P1"},
        {"titulo": "Card fantasma depois", "descricao": "x", "persona": "vic-arch", "prioridade": "P1", "servico": "servico-fantasma"},
    ])

    with pytest.raises(SystemExit):
        modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    saida = capsys.readouterr().out
    assert "gh issue create" not in saida


def test_metadata_sem_bloco_spokes_aborta_gracioso_sem_excecao_crua(tmp_path, capsys):
    """DOMINIOS.yaml valido mas sem metadata.spokes nenhum, servico ainda
    assim precisa cair em ErroRoteamento tratada, nunca KeyError nem
    TypeError, mesmo contrato de resolver_repo_card pra qualquer nivel
    ausente na cadeia metadata -> spokes -> spoke -> github_repo_slug."""
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB_SEM_BLOCO_SPOKES)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card orfao", "descricao": "x", "persona": "vic-arch", "prioridade": "P1", "servico": "servico-catalogo"},
    ])

    with pytest.raises(SystemExit) as excinfo:
        modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    assert excinfo.value.code == 7
    saida_erro = capsys.readouterr().err
    assert "nao tem spoke registrado" in saida_erro


def test_dominios_yaml_corrompido_propaga_motivo_especifico_no_erro(tmp_path, capsys):
    """Segunda melhoria da auditoria ceptica, o motivo que
    carregar_dominios_yaml calcula pra YAML invalido nao pode se perder,
    a mensagem final de ErroRoteamento precisa citar o motivo real, nao
    so a mensagem generica de arquivo ausente ou ilegivel."""
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB_YAML_INVALIDO)
    modulo = _carregar_modulo(hub)
    caminho_cards = _escrever_cards(hub, [
        {"titulo": "Card com yaml quebrado", "descricao": "x", "persona": "vic-arch", "prioridade": "P1", "servico": "servico-catalogo"},
    ])

    with pytest.raises(SystemExit) as excinfo:
        modulo.process_cards(caminho_cards, "github", "acme/hub-squad", dry_run=True)

    assert excinfo.value.code == 7
    saida_erro = capsys.readouterr().err
    assert "YAML invalido" in saida_erro


def test_jira_label_usa_valor_literal_do_servico_sem_concatenar_prefixo(tmp_path):
    """generate_jira_script nunca roda no caminho --dry-run, so imprime
    resumo nesse modo, coberto indiretamente pelo teste de item-add acima
    pro lado github. Chamado direto aqui pra inspecionar o script gerado,
    nao chama jira nem qualquer processo externo, so escreve arquivo
    local, mesma seguranca do --dry-run pros outros testes."""
    hub = _preparar_hub(tmp_path, DOMINIOS_HUB)
    modulo = _carregar_modulo(hub)
    cards = [
        {"titulo": "Card do hub", "descricao": "x", "persona": "vic-arch", "prioridade": "P1"},
        {"titulo": "Card do spoke", "descricao": "x", "persona": "vic-dev", "prioridade": "P1", "servico": "servico-pagamento"},
    ]

    modulo.generate_jira_script(cards, hub)

    script = (hub / "jira_sync.sh").read_text(encoding="utf-8")
    assert "LABEL_1=" not in script
    assert "LABEL_2=" in script
    assert '--label "$LABEL_2"' in script
    assert base64.b64encode(b"servico-pagamento").decode("ascii") in script
