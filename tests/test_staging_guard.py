"""Testes de staging_guard.py, SPEC-004 e SPEC-036.

Cobre o bug real de SPEC-004, squad instanciada que nao e sua propria
raiz de repositorio git, por exemplo aninhada dentro de um monorepo ou
de um ambiente de teste, recebia de git diff --cached --name-only
caminhos relativos a raiz fisica do .git, que nunca batiam com os
prefixos do DOMINIOS.yaml daquela squad.

Cobre tambem o mecanismo de SPEC-036, hub e spoke como dois .git reais
aninhados, commit disparado de dentro do spoke precisa achar o
DOMINIOS.yaml e o LEDGER.jsonl do hub subindo a arvore, nunca do hub
sozinho, cada .git e fronteira propria pro git.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (
    REPO_ROOT / "template" / ".squad" / "management" / "tools" / "staging_guard.py"
)

DOMINIOS_YAML = """\
dominios:
  - caminho: "src/"
    dono: vic-dev
  - caminho: ".squad/code_review/"
    dono: vic-reviewer
"""


def _git(cwd: Path, *args: str):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


def _preparar_squad(raiz: Path):
    (raiz / ".squad" / "management").mkdir(parents=True, exist_ok=True)
    (raiz / ".squad" / "management" / "DOMINIOS.yaml").write_text(DOMINIOS_YAML, encoding="utf-8")
    (raiz / "src").mkdir(parents=True, exist_ok=True)
    (raiz / ".squad" / "code_review").mkdir(parents=True, exist_ok=True)


def _rodar_guard(cwd_repo_git: Path, squad_root: Path):
    script_copiado = squad_root / ".squad" / "management" / "tools" / "staging_guard.py"
    script_copiado.parent.mkdir(parents=True, exist_ok=True)
    script_copiado.write_bytes(SCRIPT.read_bytes())
    resultado = subprocess.run(
        [sys.executable, str(script_copiado)],
        cwd=cwd_repo_git,
        capture_output=True,
        text=True,
    )
    return resultado


def test_squad_e_propria_raiz_git_caminho_unico_sem_dono_ainda_falha(tmp_path):
    # Caso ja coberto antes da correcao, precisa continuar funcionando.
    raiz = tmp_path / "squad"
    _preparar_squad(raiz)
    _git(raiz, "init", "-q")
    (raiz / "sem_dono.txt").write_text("x", encoding="utf-8")
    _git(raiz, "add", "sem_dono.txt")

    resultado = _rodar_guard(raiz, raiz)
    assert resultado.returncode == 1
    assert "sem dono" in resultado.stdout


def test_squad_e_propria_raiz_git_dominio_unico_passa(tmp_path):
    raiz = tmp_path / "squad"
    _preparar_squad(raiz)
    _git(raiz, "init", "-q")
    (raiz / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(raiz, "add", "src/Arquivo.java")

    resultado = _rodar_guard(raiz, raiz)
    assert resultado.returncode == 0


def test_squad_aninhada_sem_git_proprio_reconhece_dominio_unico(tmp_path):
    # Regressao direta do bug, squad vive dentro de um monorepo maior,
    # sem .git proprio. git diff --cached --name-only devolve caminho
    # prefixado, "squad/src/Arquivo.java", que precisa ser normalizado
    # de volta pra "src/Arquivo.java" antes de casar com DOMINIOS.yaml.
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "squad/src/Arquivo.java")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    assert "caminho sem dono" not in resultado.stdout


def test_squad_aninhada_sem_git_proprio_ainda_detecta_cruzamento_de_dominio(tmp_path):
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    (squad_root / ".squad" / "code_review" / "regra.yaml").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "squad/src/Arquivo.java", "squad/.squad/code_review/regra.yaml")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 1
    assert "cruza dominios" in resultado.stdout
    # o caminho exibido no diagnostico precisa estar normalizado, sem o
    # prefixo "squad/", senao o operador nao acha o arquivo real
    assert "squad/src/Arquivo.java" not in resultado.stdout
    assert "src/Arquivo.java" in resultado.stdout


def test_arquivo_fora_da_arvore_da_squad_no_mesmo_monorepo_e_ignorado(tmp_path):
    monorepo = tmp_path / "monorepo"
    monorepo.mkdir()
    _git(monorepo, "init", "-q")
    squad_root = monorepo / "squad"
    _preparar_squad(squad_root)
    (monorepo / "outro_projeto").mkdir()
    (monorepo / "outro_projeto" / "coisa.txt").write_text("x", encoding="utf-8")
    (squad_root / "src" / "Arquivo.java").write_text("x", encoding="utf-8")
    _git(monorepo, "add", "outro_projeto/coisa.txt", "squad/src/Arquivo.java")

    resultado = _rodar_guard(monorepo, squad_root)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


# SPEC-036. Testes de unidade de resolver_raiz_squad, sem depender de git
# nenhum, so estrutura de pasta em tmp_path, mesmo padrao de importlib
# contra copia sintetica que test_squad_validator_hub_checks.py ja usa.

def _carregar_modulo_staging_guard(script_path: Path = SCRIPT):
    nome_unico = f"staging_guard_teste_{id(script_path)}_{script_path.stat().st_mtime_ns}"
    spec = importlib.util.spec_from_file_location(nome_unico, script_path)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def test_resolver_raiz_squad_acha_no_proprio_diretorio(tmp_path):
    modulo = _carregar_modulo_staging_guard()
    (tmp_path / ".squad" / "management").mkdir(parents=True)
    (tmp_path / ".squad" / "management" / "LEDGER.jsonl").write_text("", encoding="utf-8")

    assert modulo.resolver_raiz_squad(tmp_path) == tmp_path.resolve()


def test_resolver_raiz_squad_sobe_um_nivel_caso_real_de_spoke(tmp_path):
    # Modelo de pasta de SPEC-032, spoke e sempre filho direto do hub,
    # subir um nivel e o caso estrutural real que SPEC-036 precisa cobrir.
    hub = tmp_path / "hub"
    (hub / ".squad" / "management").mkdir(parents=True)
    (hub / ".squad" / "management" / "LEDGER.jsonl").write_text("", encoding="utf-8")
    spoke = hub / "servico-pagamento"
    spoke.mkdir()

    modulo = _carregar_modulo_staging_guard()
    assert modulo.resolver_raiz_squad(spoke) == hub.resolve()


def test_resolver_raiz_squad_respeita_limite_de_tres_niveis(tmp_path):
    hub = tmp_path / "hub"
    (hub / ".squad" / "management").mkdir(parents=True)
    (hub / ".squad" / "management" / "LEDGER.jsonl").write_text("", encoding="utf-8")
    fundo = hub / "a" / "b" / "c" / "d"
    fundo.mkdir(parents=True)

    modulo = _carregar_modulo_staging_guard()
    # quatro niveis acima de "d" pra chegar no hub, "c", "b", "a" e hub,
    # alem do limite fechado em SPEC-036, "Decisao fechada 1"
    assert modulo.resolver_raiz_squad(fundo) is None


def test_resolver_raiz_squad_nao_acha_nada_devolve_none(tmp_path):
    isolado = tmp_path / "isolado"
    isolado.mkdir()
    modulo = _carregar_modulo_staging_guard()
    assert modulo.resolver_raiz_squad(isolado) is None


# SPEC-036. Hub e spoke como dois .git reais aninhados, cenario de ponta
# a ponta, commit disparado de dentro do spoke via subprocess, mesmo
# staging_guard.py fisico do hub, nunca uma copia dentro do spoke.
#
# Fixture propria deste arquivo, sem codonos entre src/ e tests/ de
# proposito, pra exercitar cruzamento de dominio de verdade. Diferente
# do default real que spoke_registrador.py grava, tests/ com codono
# vic-dev, ver tests/test_spoke_registrador.py, onde esse overlap e
# testado a parte.
DOMINIOS_HUB_SPOKE = """\
metadata:
  version: "1.0"
  topologia: "hub"
personas:
  - vic-dev
  - vic-qa
  - vic-arch
dominios:
  - caminho: "servico-pagamento/src/"
    dono: vic-dev
  - caminho: "servico-pagamento/tests/"
    dono: vic-qa
  - caminho: ".squad/management/"
    dono: vic-arch
"""


def _preparar_hub_e_spoke(tmp_path: Path, nome_spoke: str = "servico-pagamento") -> tuple[Path, Path]:
    hub = tmp_path / "hub"
    tools_dir = hub / ".squad" / "management" / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    (tools_dir / "staging_guard.py").write_bytes(SCRIPT.read_bytes())
    (hub / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        DOMINIOS_HUB_SPOKE, encoding="utf-8"
    )
    (hub / ".squad" / "management" / "LEDGER.jsonl").write_text(
        '{"id":"SQ-001","tipo":"handoff","status":"fechado","de":"vic-arch",'
        '"para":"vic-pm","data":"2026-08-17","titulo":"x","caminhos":[],'
        '"ref":"","detalhe":"x"}\n',
        encoding="utf-8",
    )
    spoke = hub / nome_spoke
    (spoke / "src").mkdir(parents=True)
    (spoke / "tests").mkdir(parents=True)
    _git(spoke, "init", "-q")
    return hub, spoke


def _rodar_guard_no_spoke(spoke: Path, mensagem: str | None = None) -> subprocess.CompletedProcess:
    script_hub = spoke.parent / ".squad" / "management" / "tools" / "staging_guard.py"
    comando = [sys.executable, str(script_hub)]
    if mensagem is not None:
        arquivo_msg = spoke / "MSG"
        arquivo_msg.write_text(mensagem, encoding="utf-8")
        comando.append("MSG")
    return subprocess.run(comando, cwd=spoke, capture_output=True, text=True)


def test_hub_e_spoke_commit_cruzando_dominio_sem_marcador_bloqueia(tmp_path):
    hub, spoke = _preparar_hub_e_spoke(tmp_path)
    (spoke / "src" / "Pagamento.java").write_text("x", encoding="utf-8")
    (spoke / "tests" / "PagamentoTest.java").write_text("x", encoding="utf-8")
    _git(spoke, "add", "src/Pagamento.java", "tests/PagamentoTest.java")

    resultado = _rodar_guard_no_spoke(spoke, mensagem="ajuste sem marcador")

    assert resultado.returncode == 1, resultado.stdout + resultado.stderr
    assert "cruza dominios" in resultado.stdout
    # caminho exibido precisa levar o prefixo do spoke, senao o operador
    # nao acha o arquivo real a partir da raiz do hub
    assert "servico-pagamento/src/Pagamento.java" in resultado.stdout
    assert "servico-pagamento/tests/PagamentoTest.java" in resultado.stdout


def test_hub_e_spoke_commit_com_marcador_libera(tmp_path):
    hub, spoke = _preparar_hub_e_spoke(tmp_path)
    (spoke / "src" / "Pagamento.java").write_text("x", encoding="utf-8")
    (spoke / "tests" / "PagamentoTest.java").write_text("x", encoding="utf-8")
    _git(spoke, "add", "src/Pagamento.java", "tests/PagamentoTest.java")

    resultado = _rodar_guard_no_spoke(spoke, mensagem="[handoff] endpoint pronto pra QA")

    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_hub_e_spoke_dominio_unico_passa_sem_marcador(tmp_path):
    hub, spoke = _preparar_hub_e_spoke(tmp_path)
    (spoke / "src" / "Pagamento.java").write_text("x", encoding="utf-8")
    _git(spoke, "add", "src/Pagamento.java")

    resultado = _rodar_guard_no_spoke(spoke, mensagem="sem cruzamento, sem marcador")

    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_hub_sozinho_sem_spoke_continua_funcionando_pos_spec_036(tmp_path):
    # Regressao direta, garante que decidir a raiz por subida de arvore
    # nao quebrou o caso mais comum, hub committando a propria arvore,
    # nivel zero da subida bate direto.
    hub, _spoke = _preparar_hub_e_spoke(tmp_path)
    _git(hub, "init", "-q")
    (hub / ".squad" / "management" / "outro.txt").write_text("x", encoding="utf-8")
    _git(hub, "add", ".squad/management/outro.txt")

    script_hub = hub / ".squad" / "management" / "tools" / "staging_guard.py"
    resultado = subprocess.run(
        [sys.executable, str(script_hub)], cwd=hub, capture_output=True, text=True
    )

    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_hub_nao_encontrado_alem_do_limite_mostra_mensagem_exata(tmp_path):
    # Commit disparado de um repositorio git isolado, sem hub nenhum na
    # vizinhanca, mensagem de FALHA precisa ser a exata fechada em
    # SPEC-036, "Decisao fechada 1".
    isolado = tmp_path / "isolado"
    isolado.mkdir()
    _git(isolado, "init", "-q")
    (isolado / "arquivo.txt").write_text("x", encoding="utf-8")
    _git(isolado, "add", "arquivo.txt")

    script_copiado = isolado / "staging_guard.py"
    script_copiado.write_bytes(SCRIPT.read_bytes())
    resultado = subprocess.run(
        [sys.executable, str(script_copiado)], cwd=isolado, capture_output=True, text=True
    )

    assert resultado.returncode == 1
    assert "nao achou o hub" in resultado.stdout
    assert "subiu 3 pastas" in resultado.stdout
    assert ".squad/management/LEDGER.jsonl" in resultado.stdout
