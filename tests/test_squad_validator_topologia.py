"""SPEC-040, Fase 1, deteccao de topologia em squad_validator.py.

Carrega o script real via importlib contra uma raiz sintetica em
tmp_path, mesmo padrao de squad_validator.py real, RAIZ resolve pela
posicao do proprio arquivo, entao a copia precisa morar exatamente em
<raiz>/.squad/management/tools/squad_validator.py pra RAIZ apontar pra
<raiz>. dominios_loader.py precisa da mesma copia ao lado, e um import
real do proprio squad_validator.py.
"""

import importlib.util
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR_REAL = REPO_ROOT / "template" / ".squad" / "management" / "tools"

DOMINIOS_BASE = """\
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


def _com_topologia(valor: str) -> str:
    return DOMINIOS_BASE.replace(
        'metadata:\n  version: "1.0"',
        f'metadata:\n  version: "1.0"\n  topologia: "{valor}"',
    )


def test_topologia_ausente_vira_unico_por_default_silencioso(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_BASE)
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()

    assert contexto.topologia == "unico"
    assert contexto.spokes == []


def test_topologia_ausente_nao_gera_falha_em_checar_dominios(tmp_path):
    raiz = _preparar_raiz(tmp_path, DOMINIOS_BASE)
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_dominios(contexto, falhas)

    assert falhas == []


def test_topologia_unico_explicita_nao_gera_falha(tmp_path):
    raiz = _preparar_raiz(tmp_path, _com_topologia("unico"))
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    assert contexto.topologia == "unico"
    assert contexto.spokes == []

    falhas: list[str] = []
    modulo.checar_dominios(contexto, falhas)
    assert falhas == []


def test_topologia_hub_valida_popula_spokes_do_disco(tmp_path):
    raiz = _preparar_raiz(tmp_path, _com_topologia("hub"))
    (raiz / "src").mkdir()

    # spoke real, subpasta direta com .git proprio
    spoke = raiz / "servico-pagamento"
    spoke.mkdir()
    (spoke / ".git").mkdir()

    # pasta comecando com ponto nunca conta como spoke, mesmo com .git
    oculta = raiz / ".oculta"
    oculta.mkdir()
    (oculta / ".git").mkdir()

    # pasta comum sem .git proprio nunca conta como spoke
    (raiz / "pasta-comum").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()

    assert contexto.topologia == "hub"
    assert contexto.spokes == ["servico-pagamento"]


def test_topologia_hub_sem_nenhum_spoke_no_disco_continua_hub(tmp_path):
    # Justificativa da SPEC, hub recem montado pelo Fluxo 1 antes de
    # qualquer spoke ser registrado pelo Fluxo 2 nao pode virar "unico"
    # por inferencia de disco vazio.
    raiz = _preparar_raiz(tmp_path, _com_topologia("hub"))
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()

    assert contexto.topologia == "hub"
    assert contexto.spokes == []


def test_topologia_valor_invalido_nao_normaliza_silenciosamente(tmp_path):
    raiz = _preparar_raiz(tmp_path, _com_topologia("monolito"))
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()

    # Nunca cai pra "unico" por default silencioso, valor malformado
    # precisa sobreviver ate checar_dominios pra virar falha estrutural.
    assert contexto.topologia == "monolito"


def test_topologia_valor_invalido_nao_string_tambem_sobrevive_intacto(tmp_path):
    # Achado de code review, o comentario do dataclass promete "nunca
    # normaliza sozinho", mas so valia pra string. Inteiro, lista e
    # booleano caiam no default "unico" em silencio dentro de
    # montar_contexto, contradizendo o proprio comentario.
    casos = [
        ("topologia: 5", 5),
        ("topologia: true", True),
        ("topologia: [hub]", ["hub"]),
    ]
    for yaml_valor, esperado in casos:
        texto = DOMINIOS_BASE.replace(
            'metadata:\n  version: "1.0"',
            f'metadata:\n  version: "1.0"\n  {yaml_valor}',
        )
        raiz = _preparar_raiz(tmp_path / yaml_valor.replace(" ", "_").replace(":", ""), texto)
        (raiz / "src").mkdir()

        modulo = _carregar_modulo(raiz)
        contexto = modulo.montar_contexto()

        assert contexto.topologia == esperado, (
            f"valor {yaml_valor!r} deveria sobreviver intacto, veio {contexto.topologia!r}"
        )


def test_topologia_valor_invalido_gera_falha_estrutural_em_checar_dominios(tmp_path):
    raiz = _preparar_raiz(tmp_path, _com_topologia("monolito"))
    (raiz / "src").mkdir()

    modulo = _carregar_modulo(raiz)
    contexto = modulo.montar_contexto()
    falhas: list[str] = []
    modulo.checar_dominios(contexto, falhas)

    assert any("metadata.topologia" in falha and "monolito" in falha for falha in falhas)
