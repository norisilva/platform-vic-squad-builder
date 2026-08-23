"""SPEC-040, Fase 2, as tres checagens estruturais novas de squad hub e
spokes, spokes-orfaos, spokes-gitignore, spokes-git.

Mesmo padrao de carregamento de test_squad_validator_topologia.py,
importlib contra copia sintetica em tmp_path. Cada checagem testada
isolada, chamando a funcao direto, mais um teste de integracao via CLI
confirmando que as tres entraram de verdade no dict CHECAGENS.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR_REAL = REPO_ROOT / "template" / ".squad" / "management" / "tools"

DOMINIOS_HUB = """\
metadata:
  version: "1.0"
  topologia: "hub"
personas:
  - vic-dev
dominios:
  - caminho: "servico-pagamento/src/"
    dono: vic-dev
"""

DOMINIOS_UNICO = """\
metadata:
  version: "1.0"
personas:
  - vic-dev
dominios:
  - caminho: "src/"
    dono: vic-dev
"""


def _preparar_raiz(tmp_path: Path, dominios_yaml_texto: str) -> Path:
    raiz = tmp_path / "hub"
    tools_dir = raiz / ".squad" / "management" / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    (tools_dir / "squad_validator.py").write_bytes(
        (TOOLS_DIR_REAL / "squad_validator.py").read_bytes()
    )
    (tools_dir / "dominios_loader.py").write_bytes(
        (TOOLS_DIR_REAL / "dominios_loader.py").read_bytes()
    )
    (raiz / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        dominios_yaml_texto, encoding="utf-8"
    )
    return raiz


def _carregar_modulo(raiz: Path):
    caminho_script = raiz / ".squad" / "management" / "tools" / "squad_validator.py"
    nome_unico = f"squad_validator_teste_{id(raiz)}"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    # dataclass com "from __future__ import annotations" resolve tipo via
    # sys.modules[cls.__module__], precisa estar registrado antes do exec.
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def _criar_spoke(raiz: Path, nome: str, com_git: bool = True) -> Path:
    spoke = raiz / nome
    spoke.mkdir(parents=True, exist_ok=True)
    if com_git:
        (spoke / ".git").mkdir()
    (spoke / "src").mkdir(exist_ok=True)
    return spoke


def _rodar_tres_checagens(modulo, contexto) -> list[str]:
    falhas: list[str] = []
    modulo.checar_spokes_orfaos(contexto, falhas)
    modulo.checar_spokes_gitignore(contexto, falhas)
    modulo.checar_spokes_git(contexto, falhas)
    return falhas


def test_hub_saudavel_sem_nenhuma_falha(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    _criar_spoke(raiz, "servico-pagamento")
    (raiz / ".gitignore").write_text("servico-pagamento/\n", encoding="utf-8")

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas = _rodar_tres_checagens(modulo, contexto)

    assert falhas == []


def test_spoke_orfao_sem_entrada_correspondente_em_dominios(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    _criar_spoke(raiz, "servico-pagamento")
    _criar_spoke(raiz, "servico-catalogo")  # existe no disco, sem entrada em DOMINIOS.yaml
    (raiz / ".gitignore").write_text(
        "servico-pagamento/\nservico-catalogo/\n", encoding="utf-8"
    )

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_spokes_orfaos(contexto, falhas)

    assert any(
        "servico-catalogo" in falha and "orfao" in falha for falha in falhas
    )
    assert not any("servico-pagamento" in falha for falha in falhas)


def test_gitignore_nao_aceita_substring_de_outro_spoke_como_entrada(tmp_path):
    # Achado de code review, "spoke in linha" era substring solta, nao
    # prefixo nem token exato. "pagamento" e substring de
    # "novo-pagamento", entao uma linha .gitignore so com
    # "novo-pagamento/" fazia a checagem aceitar "pagamento" como se
    # tivesse entrada propria, falso negativo real.
    dominios = """\
metadata:
  version: "1.0"
  topologia: "hub"
personas:
  - vic-dev
dominios:
  - caminho: "pagamento/src/"
    dono: vic-dev
  - caminho: "novo-pagamento/src/"
    dono: vic-dev
"""
    raiz = _preparar_raiz(tmp_path, dominios)
    _criar_spoke(raiz, "pagamento")
    _criar_spoke(raiz, "novo-pagamento")
    (raiz / ".gitignore").write_text("novo-pagamento/\n", encoding="utf-8")

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_spokes_gitignore(contexto, falhas)

    assert any("spoke pagamento sem entrada" in falha for falha in falhas), (
        f"esperava falha pra 'pagamento', falhas reais: {falhas}"
    )
    assert not any("spoke novo-pagamento sem entrada" in falha for falha in falhas), (
        f"novo-pagamento tem entrada propria, nao deveria falhar: {falhas}"
    )


def test_gitignore_sem_entrada_do_spoke_falha(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    _criar_spoke(raiz, "servico-pagamento")
    (raiz / ".gitignore").write_text("outra-coisa/\n", encoding="utf-8")

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_spokes_gitignore(contexto, falhas)

    assert any("servico-pagamento" in falha for falha in falhas)


def test_gitignore_ausente_com_spoke_no_disco_falha(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    _criar_spoke(raiz, "servico-pagamento")
    # nenhum .gitignore criado

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_spokes_gitignore(contexto, falhas)

    assert any("servico-pagamento" in falha for falha in falhas)


def test_spoke_sem_git_proprio_falha(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    # pasta com o nome do spoke existe, mas nunca virou repositorio git
    (raiz / "servico-pagamento").mkdir()
    (raiz / "servico-pagamento" / "src").mkdir()
    (raiz / ".gitignore").write_text("servico-pagamento/\n", encoding="utf-8")

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_spokes_git(contexto, falhas)

    assert any(
        "servico-pagamento" in falha and "identidade" in falha for falha in falhas
    )


def test_checagens_novas_nunca_rodam_pra_topologia_unico(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_UNICO)
    (raiz / "src").mkdir()
    # pasta parecida com spoke orfao, sem .gitignore, sem .git, nada
    # disso pode gerar falha porque a squad e repositorio unico
    (raiz / "pasta-suspeita").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    assert contexto.topologia == "unico"

    falhas = _rodar_tres_checagens(modulo, contexto)
    assert falhas == []


def test_cli_reconhece_as_tres_checagens_novas_no_dict_checagens(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_HUB)
    _criar_spoke(raiz, "servico-pagamento")
    (raiz / ".gitignore").write_text("servico-pagamento/\n", encoding="utf-8")

    script = raiz / ".squad" / "management" / "tools" / "squad_validator.py"
    resultado = subprocess.run(
        [
            sys.executable,
            str(script),
            "--check",
            "spokes-orfaos",
            "--check",
            "spokes-gitignore",
            "--check",
            "spokes-git",
        ],
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 0, f"{resultado.stdout}\n{resultado.stderr}"
    assert "[OK] 3 verificacoes" in resultado.stdout
