# Testes da SPEC-066, preparo de ambiente do instalador visual.
# Cobrem checar_ambiente, instalar_requirements, salvar_github_token e
# verificar_autenticacao_gh, sempre com subprocess, shutil.which e
# os.environ simulados, nunca instalando nada nem autenticando de
# verdade na maquina de teste.

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import instalar_gui  # noqa: E402


class _Resultado:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def _fake_run_por_comando(mapa):
    # Roteia subprocess.run pra um resultado ou excecao conforme algum
    # token reconhecivel do comando, pip, gh ou setx, sem depender da
    # ordem de chamada dentro de checar_ambiente ou salvar_github_token.
    def _run(cmd, **kwargs):
        for chave in ("pip", "gh", "setx"):
            if chave in cmd:
                resultado_ou_erro = mapa.get(chave, _Resultado())
                if isinstance(resultado_ou_erro, Exception):
                    raise resultado_ou_erro
                return resultado_ou_erro
        return _Resultado()
    return _run


def test_checar_ambiente_reporta_tudo_presente(monkeypatch):
    monkeypatch.setattr(subprocess, "run", _fake_run_por_comando({
        "pip": _Resultado(0),
        "gh": _Resultado(0),
    }))
    monkeypatch.setattr(instalar_gui.shutil, "which", lambda nome: "/usr/bin/gh")
    monkeypatch.setattr(instalar_gui, "verificar_versao_python", lambda: True)
    monkeypatch.setattr(instalar_gui, "verificar_dependencias_projeto", lambda: True)

    estado = instalar_gui.checar_ambiente()

    assert estado == {"python": True, "pip": True, "dependencias": True, "gh": True, "github_auth": True}


def test_checar_ambiente_reporta_tudo_ausente(monkeypatch):
    monkeypatch.setattr(subprocess, "run", _fake_run_por_comando({
        "pip": subprocess.CalledProcessError(1, "pip"),
    }))
    monkeypatch.setattr(instalar_gui.shutil, "which", lambda nome: None)
    monkeypatch.setattr(instalar_gui, "verificar_versao_python", lambda: False)
    monkeypatch.setattr(instalar_gui, "verificar_dependencias_projeto", lambda: False)

    estado = instalar_gui.checar_ambiente()

    assert estado == {"python": False, "pip": False, "dependencias": False, "gh": False, "github_auth": False}


def test_checar_ambiente_gh_instalado_mas_nao_autenticado(monkeypatch):
    # Caso real que motivou a correcao, gh presente mas gh auth status
    # falha, GITHUB_PAT ou qualquer nome fora de GH_TOKEN/GITHUB_TOKEN
    # nao autentica nada sozinho.
    monkeypatch.setattr(subprocess, "run", _fake_run_por_comando({
        "pip": _Resultado(0),
        "gh": _Resultado(1),
    }))
    monkeypatch.setattr(instalar_gui.shutil, "which", lambda nome: "/usr/bin/gh")
    monkeypatch.setattr(instalar_gui, "verificar_versao_python", lambda: True)
    monkeypatch.setattr(instalar_gui, "verificar_dependencias_projeto", lambda: True)

    estado = instalar_gui.checar_ambiente()

    assert estado == {"python": True, "pip": True, "dependencias": True, "gh": True, "github_auth": False}


def test_verificar_versao_python_abaixo_do_minimo(monkeypatch):
    monkeypatch.setattr(instalar_gui.sys, "version_info", (3, 8, 0))
    assert instalar_gui.verificar_versao_python() is False


def test_verificar_versao_python_no_minimo_ou_acima(monkeypatch):
    monkeypatch.setattr(instalar_gui.sys, "version_info", (3, 11, 9))
    assert instalar_gui.verificar_versao_python() is True


def test_verificar_dependencias_projeto_sem_arquivo_retorna_falso(tmp_path):
    caminho = tmp_path / "requirements.txt"  # nao criado
    assert instalar_gui.verificar_dependencias_projeto(caminho) is False


def test_verificar_dependencias_projeto_le_o_arquivo_de_verdade(tmp_path, monkeypatch):
    # Nao mais uma lista fixa de "import yaml, pytest" dentro do
    # instalador, o que estiver escrito no requirements.txt e o que e
    # checado, inclusive pin de versao e comentario.
    caminho = tmp_path / "requirements.txt"
    caminho.write_text("pacote-que-nao-existe==1.0\n# comentario\n\n", encoding="utf-8")

    assert instalar_gui.verificar_dependencias_projeto(caminho) is False

    import importlib.metadata as metadata
    monkeypatch.setattr(metadata, "distribution", lambda nome: object())

    assert instalar_gui.verificar_dependencias_projeto(caminho) is True


def test_imprimir_diagnostico_ambiente_retorna_true_so_com_tudo_ok(monkeypatch, capsys):
    monkeypatch.setattr(instalar_gui, "checar_ambiente", lambda: {
        "python": True, "pip": True, "dependencias": True, "gh": True, "github_auth": True,
    })
    assert instalar_gui.imprimir_diagnostico_ambiente() is True
    saida = capsys.readouterr().out
    assert "OK" in saida and "FALTA" not in saida


def test_imprimir_diagnostico_ambiente_retorna_false_se_algo_faltar(monkeypatch, capsys):
    monkeypatch.setattr(instalar_gui, "checar_ambiente", lambda: {
        "python": True, "pip": True, "dependencias": False, "gh": True, "github_auth": True,
    })
    assert instalar_gui.imprimir_diagnostico_ambiente() is False
    saida = capsys.readouterr().out
    assert "FALTA Dependencias do projeto" in saida


def test_verificar_autenticacao_gh_sem_gh_instalado_nao_chama_subprocess(monkeypatch):
    chamado = {"vezes": 0}
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: chamado.__setitem__("vezes", chamado["vezes"] + 1))
    monkeypatch.setattr(instalar_gui.shutil, "which", lambda nome: None)

    assert instalar_gui.verificar_autenticacao_gh() is False
    assert chamado["vezes"] == 0


def test_instalar_requirements_sem_arquivo_levanta_erro(monkeypatch, tmp_path):
    # pasta vazia, sem evals/requirements.txt dentro
    monkeypatch.setattr(instalar_gui, "__file__", str(tmp_path / "instalar_gui.py"))

    with pytest.raises(RuntimeError, match="Nao encontrei"):
        instalar_gui.instalar_requirements()


def test_instalar_requirements_chama_pip_com_user_e_arquivo_certo(monkeypatch):
    chamadas = {}

    def _fake_run(cmd, **kwargs):
        chamadas["cmd"] = cmd
        return _Resultado(0)

    monkeypatch.setattr(subprocess, "run", _fake_run)

    instalar_gui.instalar_requirements()

    cmd = chamadas["cmd"]
    assert cmd[0] == sys.executable
    assert cmd[1:4] == ["-m", "pip", "install"]
    assert "--user" in cmd
    assert cmd[-1].endswith("requirements.txt")


def test_instalar_requirements_default_usa_template_nao_evals(monkeypatch):
    chamadas = {}

    def _fake_run(cmd, **kwargs):
        chamadas["cmd"] = cmd
        return _Resultado(0)

    monkeypatch.setattr(subprocess, "run", _fake_run)

    instalar_gui.instalar_requirements()

    caminho = chamadas["cmd"][-1].replace("\\", "/")
    assert caminho.endswith("template/requirements.txt")


def test_instalar_requirements_dev_usa_evals(monkeypatch):
    chamadas = {}

    def _fake_run(cmd, **kwargs):
        chamadas["cmd"] = cmd
        return _Resultado(0)

    monkeypatch.setattr(subprocess, "run", _fake_run)

    instalar_gui.instalar_requirements(dev=True)

    caminho = chamadas["cmd"][-1].replace("\\", "/")
    assert caminho.endswith("evals/requirements.txt")


def test_instalar_requirements_propaga_falha_do_pip(monkeypatch):
    def _pip_falha(cmd, **kwargs):
        raise subprocess.CalledProcessError(1, cmd, output="", stderr="deu ruim")

    monkeypatch.setattr(subprocess, "run", _pip_falha)

    with pytest.raises(RuntimeError, match="deu ruim"):
        instalar_gui.instalar_requirements()


def test_salvar_github_token_vazio_nao_chama_setx(monkeypatch):
    chamado = {"vezes": 0}
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: chamado.__setitem__("vezes", chamado["vezes"] + 1))

    with pytest.raises(RuntimeError, match="Token vazio"):
        instalar_gui.salvar_github_token("   ")

    assert chamado["vezes"] == 0


def test_salvar_github_token_atualiza_processo_atual_e_confirma_com_gh(monkeypatch):
    monkeypatch.setattr(subprocess, "run", _fake_run_por_comando({
        "setx": _Resultado(0),
        "gh": _Resultado(0),
    }))
    monkeypatch.setattr(instalar_gui.shutil, "which", lambda nome: "/usr/bin/gh")
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    instalar_gui.salvar_github_token("ghp_exemplo123")

    assert instalar_gui.os.environ["GITHUB_TOKEN"] == "ghp_exemplo123"


def test_salvar_github_token_propaga_falha_do_setx(monkeypatch):
    def _setx_falha(*a, **k):
        raise subprocess.CalledProcessError(1, "setx")

    monkeypatch.setattr(subprocess, "run", _setx_falha)

    with pytest.raises(RuntimeError, match="Falha ao salvar GITHUB_TOKEN"):
        instalar_gui.salvar_github_token("ghp_exemplo123")


def test_criar_estrutura_sem_destino_levanta_erro():
    with pytest.raises(RuntimeError, match="Caminho da Fabrica"):
        instalar_gui.criar_estrutura("", ["a", "b"])


def test_criar_estrutura_cria_raiz_e_pastas_filhas(tmp_path):
    destino = tmp_path / "fabrica-vendas"

    instalar_gui.criar_estrutura(str(destino), ["microservice-pagamentos", "microservice-carrinho"])

    assert destino.is_dir()
    assert (destino / "microservice-pagamentos").is_dir()
    assert (destino / "microservice-carrinho").is_dir()


def test_criar_estrutura_e_idempotente_sobre_pastas_existentes(tmp_path):
    destino = tmp_path / "fabrica-vendas"
    (destino / "ja-existia").mkdir(parents=True)

    instalar_gui.criar_estrutura(str(destino), ["ja-existia", "nova"])

    assert (destino / "ja-existia").is_dir()
    assert (destino / "nova").is_dir()


def test_criar_estrutura_rejeita_nome_com_dois_pontos(tmp_path):
    destino = tmp_path / "fabrica-vendas"

    with pytest.raises(RuntimeError, match="Nome de pasta invalido"):
        instalar_gui.criar_estrutura(str(destino), ["../fora"])


def test_criar_estrutura_rejeita_nome_absoluto(tmp_path):
    destino = tmp_path / "fabrica-vendas"
    absoluto = str((tmp_path / "outra-pasta").resolve())

    with pytest.raises(RuntimeError, match="Nome de pasta invalido"):
        instalar_gui.criar_estrutura(str(destino), [absoluto])


def test_criar_estrutura_ignora_nomes_vazios(tmp_path):
    destino = tmp_path / "fabrica-vendas"

    instalar_gui.criar_estrutura(str(destino), ["  ", "real"])

    assert (destino / "real").is_dir()
