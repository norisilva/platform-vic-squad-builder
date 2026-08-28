"""SPEC-062, teste de unidade do marcador de formato de cliente gravado por
instalar.py em `.squad-consultor/formato_cliente.json`.

Roda instalar.instalar(...) de verdade contra um diretorio temporario, sem
mock, e confere por leitura do arquivo gerado os quatro cenarios do item 3
do Plano de testes de SPEC-062, Claude, Copilot, Ambos e modo global.
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalar  # noqa: E402


def _marcador(repo_root: Path) -> Path:
    return repo_root / instalar.ENGINE_DIR / "formato_cliente.json"


def test_marcador_gravado_com_cliente_claude():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        clientes = [("claude", base / ".claude")]
        instalar.instalar(clientes, is_global=False)
        conteudo = json.loads(_marcador(base).read_text(encoding="utf-8"))
        assert conteudo == {"clientes": ["claude"]}


def test_marcador_gravado_com_cliente_copilot():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        clientes = [("copilot", base / ".github")]
        instalar.instalar(clientes, is_global=False)
        conteudo = json.loads(_marcador(base).read_text(encoding="utf-8"))
        assert conteudo == {"clientes": ["copilot"]}


def test_marcador_gravado_com_ambos_um_unico_arquivo():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        clientes = [("claude", base / ".claude"), ("copilot", base / ".github")]
        instalar.instalar(clientes, is_global=False)
        marcador = _marcador(base)
        conteudo = json.loads(marcador.read_text(encoding="utf-8"))
        assert conteudo == {"clientes": ["claude", "copilot"]}
        # Guard motores_instalados reaproveitado, um unico repo_root, um
        # unico arquivo gravado, nao dois sobrescrevendo um ao outro.
        assert marcador.exists()


def test_modo_global_nao_grava_marcador():
    with tempfile.TemporaryDirectory() as temp_dir:
        base = Path(temp_dir)
        clientes = [("claude", base / ".claude"), ("copilot", base / ".copilot")]
        instalar.instalar(clientes, is_global=True)
        assert not _marcador(base).exists()
