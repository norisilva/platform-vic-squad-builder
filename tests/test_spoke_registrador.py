"""Testes de spoke_registrador.py, SPEC-038 Fluxo 2.

Mesmo padrao de importlib contra copia sintetica em tmp_path que
test_squad_validator_hub_checks.py ja usa. Fixture simula um hub vivo,
DOMINIOS.yaml com metadata.topologia hub mais o rodape de comentarios e
formatacao real do arquivo, recebendo a acao de registrar um spoke.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR_REAL = REPO_ROOT / "template" / ".squad" / "management" / "tools"

# Espelha o formato real de template/.squad/management/DOMINIOS.yaml
# depois do Fluxo 1 rodar, comentario de cabecalho, metadata comentada
# linha a linha, dominios sem prefixo de spoke ainda. Usado pra provar
# que a edicao cirurgica preserva tudo isso intacto.
DOMINIOS_HUB_VIVO = """\
# Mapa de dominios da squad. Fonte unica de propriedade de caminho.
# Regra de casamento: prefixo mais longo vence. Caminho sem dono exige
# marcador [estrutural] na mensagem de commit quando a guarda existir.
versao: 1
atualizado_em: "2026-08-23"
metadata:
  version: "1.0"
  last_updated: "auto"
  tipo_projeto: "microservicos"
  github_repo_slug: "acme/hub-squad"
  # comentario indentado de proposito, precisa sobreviver a edicao
  topologia: "hub"
  board: "github"
personas:
  - vic-arch
  - vic-pm
  - vic-dev
  - vic-qa
  - vic-reviewer
dominios:
  - caminho: .squad/planning/
    dono: vic-pm
  - caminho: .squad/management/
    dono: vic-arch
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


def _git(cwd: Path, *args: str):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    )


def _preparar_hub(tmp_path: Path, dominios_yaml_texto: str = DOMINIOS_HUB_VIVO) -> Path:
    hub = tmp_path / "hub"
    tools_dir = hub / ".squad" / "management" / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    for nome in ("squad_validator.py", "dominios_loader.py", "spoke_registrador.py", "staging_guard.py"):
        (tools_dir / nome).write_bytes((TOOLS_DIR_REAL / nome).read_bytes())
    (hub / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        dominios_yaml_texto, encoding="utf-8"
    )
    (hub / ".squad" / "management" / "LEDGER.jsonl").write_text(
        '{"id":"SQ-001","tipo":"handoff","status":"fechado","de":"vic-arch",'
        '"para":"vic-pm","data":"2026-08-17","titulo":"x","caminhos":[],'
        '"ref":"","detalhe":"x"}\n',
        encoding="utf-8",
    )
    # checar_dominios exige que todo caminho listado exista de verdade no
    # disco, os dois caminhos fixos da fixture precisam ter pasta real.
    (hub / ".squad" / "planning").mkdir(parents=True, exist_ok=True)
    return hub


def _criar_spoke_git(hub: Path, nome: str) -> Path:
    spoke = hub / nome
    (spoke / "src").mkdir(parents=True, exist_ok=True)
    (spoke / "tests").mkdir(parents=True, exist_ok=True)
    _git(spoke, "init", "-q")
    return spoke


def _carregar_modulo(hub: Path):
    caminho_script = hub / ".squad" / "management" / "tools" / "spoke_registrador.py"
    nome_unico = f"spoke_registrador_teste_{id(hub)}"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def test_registro_feliz_grava_dominios_gitignore_e_hook(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    relatorio = modulo.registrar("servico-pagamento", "acme/servico-pagamento")

    assert any("DOMINIOS.yaml atualizado" in linha for linha in relatorio)
    assert any(".gitignore ganhou entrada" in linha for linha in relatorio)
    assert any("commit-msg instalado" in linha for linha in relatorio)

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert "caminho: servico-pagamento/src/" in texto_final
    assert "dono: vic-dev" in texto_final
    assert "caminho: servico-pagamento/tests/" in texto_final
    assert "codonos: [vic-dev]" in texto_final
    assert "servico-pagamento:" in texto_final
    assert 'github_repo_slug: "acme/servico-pagamento"' in texto_final

    gitignore = (hub / ".gitignore").read_text(encoding="utf-8")
    assert "servico-pagamento/" in gitignore.splitlines()

    hook = hub / "servico-pagamento" / ".git" / "hooks" / "commit-msg"
    assert hook.is_file()
    conteudo_hook = hook.read_text(encoding="utf-8")
    assert "staging_guard.py" in conteudo_hook
    assert "../.squad/management/tools/staging_guard.py" in conteudo_hook


def test_registro_preserva_comentarios_e_formatacao_original(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    modulo.registrar("servico-pagamento")

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert "# Mapa de dominios da squad." in texto_final
    assert "# comentario indentado de proposito" in texto_final
    assert 'atualizado_em: "2026-08-23"' in texto_final
    assert "caminho: .squad/planning/" in texto_final
    assert "caminho: .squad/management/" in texto_final
    # ordem original preservada, entradas novas vao no fim da lista
    indice_planning = texto_final.index(".squad/planning/")
    indice_management = texto_final.index(".squad/management/")
    indice_spoke = texto_final.index("servico-pagamento/src/")
    assert indice_planning < indice_management < indice_spoke


def test_registro_sem_github_repo_slug_e_opcional(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    relatorio = modulo.registrar("servico-pagamento")

    assert any("[OK]" in linha for linha in relatorio)
    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert "servico-pagamento: {}" in texto_final


def test_recusa_quando_topologia_nao_e_hub(tmp_path):
    hub = _preparar_hub(tmp_path, DOMINIOS_UNICO)
    (hub / "servico-pagamento").mkdir()
    _git(hub / "servico-pagamento", "init", "-q")
    texto_antes = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")

    modulo = _carregar_modulo(hub)
    try:
        modulo.registrar("servico-pagamento")
        assert False, "deveria ter recusado"
    except modulo.ErroRegistro as erro:
        mensagem = str(erro)
        assert "exige rodar dentro de um hub" in mensagem
        assert "metadata.topologia" in mensagem

    texto_depois = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert texto_antes == texto_depois


def test_recusa_quando_topologia_ausente(tmp_path):
    sem_topologia = """\
metadata:
  version: "1.0"
personas:
  - vic-dev
dominios:
  - caminho: "src/"
    dono: vic-dev
"""
    hub = _preparar_hub(tmp_path, sem_topologia)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    try:
        modulo.registrar("servico-pagamento")
        assert False, "deveria ter recusado"
    except modulo.ErroRegistro as erro:
        assert "exige rodar dentro de um hub" in str(erro)


def test_recusa_quando_pasta_do_spoke_nao_existe(tmp_path):
    hub = _preparar_hub(tmp_path)
    modulo = _carregar_modulo(hub)
    try:
        modulo.registrar("servico-fantasma")
        assert False, "deveria ter recusado"
    except modulo.ErroRegistro as erro:
        assert "pasta do spoke nao existe" in str(erro)


def test_recusa_quando_pasta_existe_sem_git(tmp_path):
    hub = _preparar_hub(tmp_path)
    (hub / "servico-pagamento").mkdir()

    modulo = _carregar_modulo(hub)
    try:
        modulo.registrar("servico-pagamento")
        assert False, "deveria ter recusado"
    except modulo.ErroRegistro as erro:
        assert "nao tem .git proprio" in str(erro)


def test_recusa_nome_de_spoke_com_barra(tmp_path):
    hub = _preparar_hub(tmp_path)
    modulo = _carregar_modulo(hub)
    try:
        modulo.registrar("servicos/pagamento")
        assert False, "deveria ter recusado"
    except modulo.ErroRegistro as erro:
        assert "nome de spoke invalido" in str(erro)


def test_idempotencia_nao_duplica_ao_rodar_duas_vezes(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    modulo.registrar("servico-pagamento", "acme/servico-pagamento")

    try:
        modulo.registrar("servico-pagamento", "acme/servico-pagamento")
        assert False, "segunda chamada deveria ter recusado"
    except modulo.ErroRegistro as erro:
        assert "ja tem entrada em DOMINIOS.yaml" in str(erro)

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert texto_final.count("caminho: servico-pagamento/src/") == 1
    assert texto_final.count("servico-pagamento:") == 1


def test_gitignore_nao_duplica_entrada_ja_existente(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")
    (hub / ".gitignore").write_text("servico-pagamento/\n", encoding="utf-8")

    modulo = _carregar_modulo(hub)
    relatorio = modulo.registrar("servico-pagamento")

    assert any("ja ignorava" in linha for linha in relatorio)
    gitignore = (hub / ".gitignore").read_text(encoding="utf-8")
    assert gitignore.count("servico-pagamento/") == 1


def test_dois_spokes_registrados_convivem_e_squad_validator_fecha_ok(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")
    _criar_spoke_git(hub, "servico-catalogo")

    modulo = _carregar_modulo(hub)
    modulo.registrar("servico-pagamento", "acme/servico-pagamento")
    modulo.registrar("servico-catalogo", "outraempresa/servico-catalogo")

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert "servico-pagamento/src/" in texto_final
    assert "servico-catalogo/src/" in texto_final
    assert 'github_repo_slug: "acme/servico-pagamento"' in texto_final
    assert 'github_repo_slug: "outraempresa/servico-catalogo"' in texto_final

    contexto = modulo.squad_validator.montar_contexto()
    falhas: list[str] = []
    modulo.squad_validator.checar_spokes_orfaos(contexto, falhas)
    modulo.squad_validator.checar_spokes_gitignore(contexto, falhas)
    modulo.squad_validator.checar_spokes_git(contexto, falhas)
    modulo.squad_validator.checar_dominios(contexto, falhas)
    assert falhas == [], falhas


def test_cli_roda_ponta_a_ponta_e_valida_no_final(tmp_path):
    hub = _preparar_hub(tmp_path)
    _criar_spoke_git(hub, "servico-pagamento")

    script = hub / ".squad" / "management" / "tools" / "spoke_registrador.py"
    resultado = subprocess.run(
        [sys.executable, str(script), "--caminho", "servico-pagamento"],
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 0, f"{resultado.stdout}\n{resultado.stderr}"
    assert "[OK]" in resultado.stdout
    assert "[OK] 4 verificacoes" in resultado.stdout


def test_cli_recusa_com_codigo_de_saida_1_sem_gravar_nada(tmp_path):
    hub = _preparar_hub(tmp_path, DOMINIOS_UNICO)
    (hub / "servico-pagamento").mkdir()
    _git(hub / "servico-pagamento", "init", "-q")

    script = hub / ".squad" / "management" / "tools" / "spoke_registrador.py"
    resultado = subprocess.run(
        [sys.executable, str(script), "--caminho", "servico-pagamento"],
        capture_output=True,
        text=True,
    )

    assert resultado.returncode == 1
    assert "[FALHA]" in resultado.stdout


# Achados da Revisao Ceptica contra a edicao cirurgica de YAML, ver
# discussao da SPEC-038 Fluxo 2. _fim_do_bloco parava de subir o bloco na
# primeira linha em branco ou comentario de coluna zero, entao a
# insercao caia no meio da lista dominios em vez do fim real. A largura
# de indentacao de metadata.spokes vinha fixada em dois espacos, hub
# formatado a mao com outra largura duplicava a chave spokes em vez de
# reconhecer a existente.

DOMINIOS_COM_ESPACAMENTO_E_COMENTARIO = """\
metadata:
  version: "1.0"
  topologia: "hub"
personas:
  - vic-arch
  - vic-dev
dominios:
  - caminho: .squad/planning/
    dono: vic-pm

  - caminho: .squad/management/
    dono: vic-arch
# comentario de secao sobre o proximo dominio
  - caminho: .squad/qa/
    dono: vic-qa
"""


def test_insercao_atravessa_linha_em_branco_e_comentario_ate_o_fim_real(tmp_path):
    hub = _preparar_hub(tmp_path, DOMINIOS_COM_ESPACAMENTO_E_COMENTARIO)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    modulo.registrar("servico-pagamento", "acme/servico-pagamento")

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert "# comentario de secao sobre o proximo dominio" in texto_final

    dados = yaml.safe_load(texto_final)
    caminhos = [entrada["caminho"] for entrada in dados["dominios"]]
    assert caminhos == [
        ".squad/planning/",
        ".squad/management/",
        ".squad/qa/",
        "servico-pagamento/src/",
        "servico-pagamento/tests/",
    ]


DOMINIOS_INDENTACAO_QUATRO_ESPACOS = """\
metadata:
    version: "1.0"
    topologia: "hub"
personas:
    - vic-arch
    - vic-dev
dominios:
    - caminho: .squad/planning/
      dono: vic-pm
    - caminho: .squad/management/
      dono: vic-arch
"""


def test_suporta_yaml_indentado_com_quatro_espacos(tmp_path):
    hub = _preparar_hub(tmp_path, DOMINIOS_INDENTACAO_QUATRO_ESPACOS)
    _criar_spoke_git(hub, "servico-pagamento")

    modulo = _carregar_modulo(hub)
    relatorio = modulo.registrar("servico-pagamento", "acme/servico-pagamento")
    assert any("DOMINIOS.yaml atualizado" in linha for linha in relatorio)

    texto_final = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    dados = yaml.safe_load(texto_final)
    assert (
        dados["metadata"]["spokes"]["servico-pagamento"]["github_repo_slug"]
        == "acme/servico-pagamento"
    )
    # oito espacos, dois niveis de quatro, chave da entrada do spoke
    assert texto_final.count("        servico-pagamento:") == 1

    # segundo spoke precisa reconhecer o bloco spokes ja existente,
    # escrito com a mesma largura, sem duplicar a chave
    _criar_spoke_git(hub, "servico-catalogo")
    modulo.registrar("servico-catalogo")

    texto_dois = (hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8")
    assert texto_dois.count("    spokes:") == 1
    dados_dois = yaml.safe_load(texto_dois)
    assert set(dados_dois["metadata"]["spokes"].keys()) == {
        "servico-pagamento",
        "servico-catalogo",
    }
