"""Testes de squad_migrator.py, SPEC-043.

Reusa fixtures/loja-virtual/squad_config.source.json, ja topologia unico,
como ponto de partida real via scripts/squad_builder.py, mesma tecnica que
tests/test_loja_virtual_atualizada.py e
scripts/gerar_fixture_hub_simulado.py ja usam, em vez de fixture sintetica
mantida a mao que arriscaria divergir do template real.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR_REAL = REPO_ROOT / "template" / ".squad" / "management" / "tools"
CONFIG_FONTE_UNICO = REPO_ROOT / "fixtures" / "loja-virtual" / "squad_config.source.json"


def _construir_squad_unico(destino: Path) -> Path:
    builder = REPO_ROOT / "scripts" / "squad_builder.py"
    resultado = subprocess.run(
        [sys.executable, str(builder), "--config", str(CONFIG_FONTE_UNICO), "--target", str(destino)],
        capture_output=True,
        text=True,
    )
    assert resultado.returncode == 0, f"{resultado.stdout}\n{resultado.stderr}"
    return destino


def _carregar_modulo(hub: Path):
    caminho_script = hub / ".squad" / "management" / "tools" / "squad_migrator.py"
    nome_unico = f"squad_migrator_teste_{id(hub)}"
    spec = importlib.util.spec_from_file_location(nome_unico, caminho_script)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome_unico] = modulo
    spec.loader.exec_module(modulo)
    return modulo


def _git(cwd: Path, *args: str, check: bool = True):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=check
    )


@pytest.fixture
def identidade_git(monkeypatch):
    """Env vars de identidade validas pra todo commit desta sessao de
    teste, hub e spoke novo inclusos, sem depender da config global de
    git de quem roda a suite. subprocess sem env= explicito herda o
    ambiente do processo pai, entao squad_migrator.py enxerga o mesmo
    ambiente sem precisar de nenhuma mudanca propria."""
    monkeypatch.setenv("GIT_AUTHOR_NAME", "Teste Squad Migrator")
    monkeypatch.setenv("GIT_AUTHOR_EMAIL", "teste@squad-consultor.local")
    monkeypatch.setenv("GIT_COMMITTER_NAME", "Teste Squad Migrator")
    monkeypatch.setenv("GIT_COMMITTER_EMAIL", "teste@squad-consultor.local")


# --- Testes unitarios, sem subtree split real ------------------------------


def test_descobrir_dir_src_e_tests_acha_pelos_donos(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)
    dados = yaml.safe_load((hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8"))

    dir_src, dir_tests = modulo.descobrir_dir_src_e_tests(dados)

    assert dir_src == "src/"
    assert dir_tests == "tests/"


def test_descobrir_dir_src_e_tests_falha_sem_entrada_vic_dev(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)
    dados = {"dominios": [{"caminho": "tests/", "dono": "vic-qa", "codonos": ["vic-dev"]}]}

    with pytest.raises(modulo.ErroMigracao, match="DIR_SRC"):
        modulo.descobrir_dir_src_e_tests(dados)


def test_confirmar_topologia_unico_recusa_hub(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)

    with pytest.raises(modulo.ErroMigracao, match="topologia unico"):
        modulo.confirmar_topologia_unico({"metadata": {"topologia": "hub"}})


def test_validar_patches_personas_casa_com_squad_recem_construida(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)

    resultados = modulo.validar_patches_personas(hub, "src/", "tests/")

    assert len(resultados) == len(modulo.TABELA_PATCHES)
    vic_arch = hub / ".claude" / "skills" / "vic-arch" / "SKILL.md"
    texto_novo = resultados[vic_arch]
    assert "vive nos repositorios spoke" in texto_novo
    assert "`src/`" not in texto_novo
    assert "skill `registrar-spoke` diretamente sob sua autoridade" in texto_novo


def test_validar_patches_personas_aborta_sem_escrever_quando_texto_diverge(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)
    vic_dev = hub / ".claude" / "skills" / "vic-dev" / "SKILL.md"
    texto_original = vic_dev.read_text(encoding="utf-8")
    vic_dev.write_text(texto_original.replace("codono de", "co-dono de"), encoding="utf-8")

    with pytest.raises(modulo.ErroMigracao, match="vic-dev/SKILL.md"):
        modulo.validar_patches_personas(hub, "src/", "tests/")

    # nada foi escrito, arquivo continua com o texto adulterado, nenhum outro
    # arquivo da tabela foi tocado tambem, fase de validacao nunca escreve
    assert vic_dev.read_text(encoding="utf-8") == texto_original.replace("codono de", "co-dono de")


def test_reescrever_dominios_yaml_remove_entradas_antigas_e_adiciona_spoke(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)

    texto_novo = modulo.reescrever_dominios_yaml("src/", "tests/", "servico-x", "acme/servico-x", "python_backend")

    dados = yaml.safe_load(texto_novo)
    assert dados["metadata"]["topologia"] == "hub"
    caminhos = [entrada["caminho"] for entrada in dados["dominios"]]
    assert "src/" not in caminhos
    assert "tests/" not in caminhos
    assert "servico-x/src/" in caminhos
    assert "servico-x/tests/" in caminhos
    assert dados["metadata"]["spokes"]["servico-x"]["github_repo_slug"] == "acme/servico-x"
    assert dados["metadata"]["spokes"]["servico-x"]["tipo_projeto"] == "python_backend"


def test_modo_somente_leitura_bloqueia_commit_e_restaura_hook_original(tmp_path, identidade_git):
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    (hub / ".git" / "hooks").mkdir(parents=True, exist_ok=True)
    hook_original = hub / ".git" / "hooks" / "pre-commit"
    hook_original.write_text("#!/bin/sh\necho hook original\n", encoding="utf-8")
    modulo = _carregar_modulo(hub)

    modulo.ativar_modo_somente_leitura(hub)
    assert (hub / ".squad" / "management" / "MIGRACAO_EM_ANDAMENTO").is_file()

    _git(hub, "add", "-A")
    resultado = subprocess.run(
        ["git", "commit", "-m", "tentativa durante migracao"],
        cwd=hub, capture_output=True, text=True,
    )
    assert resultado.returncode != 0
    assert "migracao em andamento" in (resultado.stdout + resultado.stderr).lower()

    mensagem = modulo.desativar_modo_somente_leitura(hub)
    assert "restaurado" in mensagem
    assert not (hub / ".squad" / "management" / "MIGRACAO_EM_ANDAMENTO").exists()
    assert hook_original.read_text(encoding="utf-8") == "#!/bin/sh\necho hook original\n"

    resultado_pos = subprocess.run(
        ["git", "commit", "-m", "commit normal depois da migracao"],
        cwd=hub, capture_output=True, text=True,
    )
    # hook original devolvido nao e squad_validator.py, so imprime e sai 0
    assert resultado_pos.returncode == 0


def test_montar_linha_marco_migracao_tipo_migracao_e_ascii(tmp_path):
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)

    linha = modulo.montar_linha_marco_migracao(hub, "2026-08-23", "servico-x")
    item = json.loads(linha)

    assert item["tipo"] == "migracao"
    assert modulo.RE_ID.match(item["id"])
    assert linha.isascii()


def test_confirmar_arvore_de_trabalho_limpa_recusa_com_mudanca_pendente(tmp_path, identidade_git):
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-m", "inicial")
    (hub / "src" / "novo.py").write_text("x = 1\n", encoding="utf-8")
    modulo = _carregar_modulo(hub)

    with pytest.raises(modulo.ErroMigracao, match="nao commitada"):
        modulo.confirmar_arvore_de_trabalho_limpa(hub)


# --- Teste de integracao completo, git subtree split real ------------------


def test_migracao_completa_preserva_historico_do_hub_e_isola_o_spoke(tmp_path, identidade_git):
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    (hub / "src" / "servico.py").write_text("def status():\n    return 'ok'\n", encoding="utf-8")
    _git(hub, "add", "src/servico.py")
    _git(hub, "commit", "-q", "-m", "feat: adiciona servico")

    (hub / "tests" / "test_servico.py").write_text("def test_status():\n    assert True\n", encoding="utf-8")
    _git(hub, "add", "tests/test_servico.py")
    _git(hub, "commit", "-q", "-m", "test: adiciona teste do servico")

    nota = hub / ".squad" / "management" / "general-rules" / "nota-migracao.md"
    nota.parent.mkdir(parents=True, exist_ok=True)
    nota.write_text("Nota interna da squad, nunca deveria ir pro spoke.\n", encoding="utf-8")
    _git(hub, "add", ".squad/management/general-rules/nota-migracao.md")
    _git(hub, "commit", "-q", "-m", "docs: nota de arquitetura")

    hashes_antes = _git(hub, "log", "--format=%H").stdout.strip().splitlines()
    assert len(hashes_antes) == 4

    modulo = _carregar_modulo(hub)
    relatorio = modulo.migrar("servico-x", "2026-08-23")

    assert any("MIGRACAO OK" in linha for linha in relatorio)

    # Hub, os quatro commits originais sobrevivem com o MESMO hash, historico
    # nunca reescrito, mais um commit novo por cima removendo src/ e tests/.
    hashes_depois = _git(hub, "log", "--format=%H").stdout.strip().splitlines()
    assert len(hashes_depois) == 5
    assert hashes_depois[1:] == hashes_antes
    assert not (hub / "src").exists()
    assert not (hub / "tests").exists()

    # Spoke, so os dois commits que de fato tocaram src/ ou tests/ aparecem,
    # nunca o commit inicial nem o commit que so tocou .squad/, isolamento
    # do subtree, Diretiva de Teste Extra.
    spoke = hub / "servico-x"
    assert (spoke / ".git").is_dir()
    mensagens_spoke = set(_git(spoke, "log", "--all", "--format=%s").stdout.strip().splitlines())
    assert "feat: adiciona servico" in mensagens_spoke
    assert "test: adiciona teste do servico" in mensagens_spoke
    assert "Commit inicial da squad" not in mensagens_spoke
    assert "docs: nota de arquitetura" not in mensagens_spoke
    assert (spoke / "src" / "servico.py").read_text(encoding="utf-8") == "def status():\n    return 'ok'\n"
    assert (spoke / "tests" / "test_servico.py").read_text(encoding="utf-8") == "def test_status():\n    assert True\n"

    # DOMINIOS.yaml, ledger, personas, validador.
    dados = yaml.safe_load((hub / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8"))
    assert dados["metadata"]["topologia"] == "hub"

    linhas_ledger = (hub / ".squad" / "management" / "LEDGER.jsonl").read_text(encoding="utf-8").splitlines()
    ultima = json.loads(linhas_ledger[-1])
    assert ultima["tipo"] == "migracao"

    vic_arch_texto = (hub / ".claude" / "skills" / "vic-arch" / "SKILL.md").read_text(encoding="utf-8")
    assert "vive nos repositorios spoke" in vic_arch_texto

    codigo = modulo.squad_validator.main([])
    assert codigo == 0

    assert not (hub / ".squad" / "management" / "MIGRACAO_EM_ANDAMENTO").exists()


def test_migracao_recusa_squad_ja_hub(tmp_path, identidade_git):
    hub_simulado = REPO_ROOT / "fixtures" / "hub-simulado"
    hub = tmp_path / "hub"
    hub.mkdir()
    for nome in ("squad_validator.py", "dominios_loader.py", "spoke_registrador.py", "staging_guard.py"):
        destino_tools = hub / ".squad" / "management" / "tools"
        destino_tools.mkdir(parents=True, exist_ok=True)
        (destino_tools / nome).write_bytes((TOOLS_DIR_REAL / nome).read_bytes())
    (hub / ".squad" / "management" / "tools" / "squad_migrator.py").write_bytes(
        (TOOLS_DIR_REAL / "squad_migrator.py").read_bytes()
    )
    (hub / ".squad" / "management").mkdir(parents=True, exist_ok=True)
    (hub / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        (hub_simulado / ".squad" / "management" / "DOMINIOS.yaml").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    modulo = _carregar_modulo(hub)
    with pytest.raises(modulo.ErroMigracao, match="topologia unico"):
        modulo.migrar("servico-y", "2026-08-23")


# --- Cobertura adicional, achados de auditoria tecnica desta rodada --------
# Ver SPEC-043, "Correcao de Rumo desta rodada".


def test_validador_falha_antes_do_patch_de_personas_e_passa_limpo_depois(tmp_path, identidade_git, capsys):
    """Prova a Armadilha do Validador de ponta a ponta com codigo real de
    producao, nunca contexto montado a mao. Reproduz os passos de
    migrar() ate o passo 4 usando as funcoes publicas do proprio
    squad_migrator.py, para exatamente antes do passo 5, roda o validador
    e confirma que reprova por causa da prosa nao patcheada citando
    src/ e tests/ que ja nao existem mais no hub, aplica o patch, roda o
    validador de novo e confirma que passa limpo."""
    hub = _construir_squad_unico(tmp_path / "hub")
    (hub / "src" / "principal.py").write_text("def hello():\n    return 'oi'\n", encoding="utf-8")
    (hub / "tests" / "test_principal.py").write_text("def test_hello():\n    assert True\n", encoding="utf-8")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    modulo = _carregar_modulo(hub)
    dados, erro = modulo.carregar_dominios_yaml(hub)
    assert erro is None
    dir_src, dir_tests = modulo.descobrir_dir_src_e_tests(dados)
    patches_validados = modulo.validar_patches_personas(hub, dir_src, dir_tests)

    modulo.ativar_modo_somente_leitura(hub)
    modulo.criar_backup(hub, "2026-08-23")
    modulo.criar_spoke_via_subtree_split(hub, "servico-x", dir_src, dir_tests)
    texto_dominios_novo = modulo.reescrever_dominios_yaml(
        dir_src, dir_tests, "servico-x", None, None
    )
    (hub / ".squad" / "management" / "DOMINIOS.yaml").write_text(
        texto_dominios_novo, encoding="utf-8"
    )
    # Passo 6 completo de proposito, pra isolar o patch de personas, passo
    # 5, como a UNICA variavel entre a rodada que falha e a que passa.
    spoke_dir = hub / "servico-x"
    modulo.spoke_registrador.instalar_hook_guarda(spoke_dir)
    modulo.confirmar_hook_guarda_hub_intacto(hub, modulo.capturar_hook_guarda_hub(hub))
    modulo.spoke_registrador.garantir_gitignore("servico-x")
    dados_apos = modulo.carregar_dominios_yaml(hub)[0]
    modulo.spoke_registrador.escrever_ci_yml(spoke_dir, dados_apos or {})

    # Passo 5 ainda nao rodou. src/ e tests/ ja sumiram do hub, mas as
    # personas continuam com o texto do ramo unico, ainda citando os dois.
    codigo_antes = modulo.squad_validator.main([])
    saida_antes = capsys.readouterr().out
    assert codigo_antes != 0
    assert "diretorio citado nao existe" in saida_antes

    modulo.escrever_patches_personas(patches_validados)

    codigo_depois = modulo.squad_validator.main([])
    saida_depois = capsys.readouterr().out
    assert codigo_depois == 0
    assert "[OK]" in saida_depois

    modulo.desativar_modo_somente_leitura(hub)


def test_migracao_preserva_linhas_antigas_do_ledger_byte_a_byte(tmp_path, identidade_git):
    """Regra dura de SPEC-043, linha de ledger gravada antes da migracao
    nunca e editada nem reescrita. Linha extra gravada de proposito antes
    do commit inicial pra ter uma linha real e conhecida pra comparar
    byte a byte, em vez de confiar no que quer que squad_builder.py grave
    por padrao."""
    hub = _construir_squad_unico(tmp_path / "hub")
    (hub / "src" / "principal.py").write_text("def hello():\n    return 'oi'\n", encoding="utf-8")
    (hub / "tests" / "test_principal.py").write_text("def test_hello():\n    assert True\n", encoding="utf-8")
    arquivo_ledger = hub / ".squad" / "management" / "LEDGER.jsonl"
    linha_extra = (
        '{"id":"SQ-002","tipo":"decisao","status":"fechado","de":"vic-arch",'
        '"para":"vic-arch","data":"2026-08-20","titulo":"Linha antiga de teste",'
        '"caminhos":[],"ref":"","detalhe":"Nunca deve ser reescrita pela migracao."}'
    )
    with arquivo_ledger.open("a", encoding="utf-8", newline="\n") as saida:
        saida.write(linha_extra + "\n")

    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    linhas_antes = arquivo_ledger.read_text(encoding="utf-8").splitlines()
    assert linha_extra in linhas_antes

    modulo = _carregar_modulo(hub)
    modulo.migrar("servico-x", "2026-08-23")

    linhas_depois = arquivo_ledger.read_text(encoding="utf-8").splitlines()
    assert linhas_depois[: len(linhas_antes)] == linhas_antes
    assert len(linhas_depois) == len(linhas_antes) + 1
    ultima = json.loads(linhas_depois[-1])
    assert ultima["tipo"] == "migracao"


def test_migracao_reverte_automaticamente_e_libera_commit_se_validador_reprovar(
    tmp_path, identidade_git, monkeypatch
):
    """Correcao de Rumo de SPEC-043, "Estado Zumbi", Revisao Ceptica
    Vetor 3. Antes desta correcao, qualquer falha depois do modo somente
    leitura ja ativo deixava a squad travada pra sempre, hub metade
    migrado, nenhum commit novo permitido nem pra corrigir a mao, so o
    ledger ficava protegido. Forca reprovacao do validador via
    monkeypatch pra isolar o comportamento de controle de fluxo em si,
    independente de qual checagem real reprovaria, e confirma rollback
    completo, hub de volta ao commit anterior a migracao com src/ e
    tests/ restaurados, spoke criado removido do disco, ledger nunca
    ganha linha nova, modo somente leitura desativado, commit novo volta
    a funcionar."""
    hub = _construir_squad_unico(tmp_path / "hub")
    (hub / "src" / "principal.py").write_text("def hello():\n    return 'oi'\n", encoding="utf-8")
    (hub / "tests" / "test_principal.py").write_text("def test_hello():\n    assert True\n", encoding="utf-8")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    hash_antes = _git(hub, "rev-parse", "HEAD").stdout.strip()
    arquivo_ledger = hub / ".squad" / "management" / "LEDGER.jsonl"
    linhas_antes = arquivo_ledger.read_text(encoding="utf-8").splitlines()

    modulo = _carregar_modulo(hub)
    monkeypatch.setattr(modulo.squad_validator, "main", lambda argv=None: 1)

    with pytest.raises(modulo.ErroMigracao, match="revertida automaticamente"):
        modulo.migrar("servico-x", "2026-08-23")

    # ledger nunca ganhou linha nova
    linhas_depois = arquivo_ledger.read_text(encoding="utf-8").splitlines()
    assert linhas_depois == linhas_antes

    # rollback completo, hub de volta ao estado anterior a migracao
    assert not (hub / ".squad" / "management" / "MIGRACAO_EM_ANDAMENTO").exists()
    assert _git(hub, "rev-parse", "HEAD").stdout.strip() == hash_antes
    assert (hub / "src" / "principal.py").is_file()
    assert (hub / "tests" / "test_principal.py").is_file()
    assert not (hub / "servico-x").exists()

    # modo somente leitura desativado de verdade, commit novo funciona
    (hub / "novo.txt").write_text("x\n", encoding="utf-8")
    _git(hub, "add", "-A")
    resultado = subprocess.run(
        ["git", "commit", "-m", "commit depois do rollback automatico"],
        cwd=hub, capture_output=True, text=True,
    )
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


def test_criar_backup_grava_bundle_git_restauravel(tmp_path, identidade_git):
    """Cobertura dedicada do passo 2, alem da checagem indireta de
    existencia que ja rodava so via fixture. Bundle valido de verdade,
    verificado pelo proprio git, e restauravel via clone real, nunca so
    checagem de que o arquivo existe no disco."""
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    modulo = _carregar_modulo(hub)
    destino = modulo.criar_backup(hub, "2026-08-23")

    assert destino.is_file()
    assert destino.name == "BACKUP_PRE_MIGRACAO_2026-08-23.bundle"

    resultado_verify = _git(hub, "bundle", "verify", str(destino))
    assert resultado_verify.returncode == 0

    clone_dir = tmp_path / "restaurado"
    resultado_clone = subprocess.run(
        ["git", "clone", "-q", str(destino), str(clone_dir)],
        capture_output=True,
        text=True,
    )
    assert resultado_clone.returncode == 0
    hash_original = _git(hub, "rev-parse", "HEAD").stdout.strip()
    hash_restaurado = _git(clone_dir, "rev-parse", "HEAD").stdout.strip()
    assert hash_restaurado == hash_original


def test_migracao_instala_hook_commit_msg_correto_no_spoke(tmp_path, identidade_git):
    """Cobertura dedicada do passo 6 lado spoke, alem do sucesso indireto
    de squad_validator.main([]) == 0 que ja provava isso so por
    tabela. Confere o conteudo do hook em si."""
    hub = _construir_squad_unico(tmp_path / "hub")
    (hub / "src" / "principal.py").write_text("def hello():\n    return 'oi'\n", encoding="utf-8")
    (hub / "tests" / "test_principal.py").write_text("def test_hello():\n    assert True\n", encoding="utf-8")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")

    modulo = _carregar_modulo(hub)
    modulo.migrar("servico-x", "2026-08-23")

    hook = hub / "servico-x" / ".git" / "hooks" / "commit-msg"
    assert hook.is_file()
    conteudo = hook.read_text(encoding="utf-8")
    assert modulo.spoke_registrador.MARCADOR_HOOK in conteudo
    assert "staging_guard.py" in conteudo
    assert '"$1"' in conteudo


def test_ativar_modo_somente_leitura_recusa_se_ja_estiver_ativo(tmp_path, identidade_git):
    """Achado de auditoria, ativar_modo_somente_leitura nao conferia
    idempotencia antes desta correcao, reexecucao depois de uma falha
    anterior sobrescrevia o backup do hook pre-commit original de
    verdade com o hook temporario da tentativa anterior."""
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    (hub / ".git" / "hooks").mkdir(parents=True, exist_ok=True)
    hook_original = hub / ".git" / "hooks" / "pre-commit"
    hook_original.write_text("#!/bin/sh\necho hook original\n", encoding="utf-8")
    modulo = _carregar_modulo(hub)

    modulo.ativar_modo_somente_leitura(hub)
    backup_path = hub / ".git" / "hooks" / f"pre-commit{modulo.SUFIXO_BACKUP_HOOK}"
    conteudo_backup_antes = backup_path.read_text(encoding="utf-8")
    assert conteudo_backup_antes == "#!/bin/sh\necho hook original\n"

    with pytest.raises(modulo.ErroMigracao, match="MIGRACAO_EM_ANDAMENTO"):
        modulo.ativar_modo_somente_leitura(hub)

    # backup do hook original de verdade nunca foi sobrescrito pela
    # segunda tentativa
    assert backup_path.read_text(encoding="utf-8") == conteudo_backup_antes

    modulo.desativar_modo_somente_leitura(hub)


def test_confirmar_hook_guarda_hub_intacto_detecta_alteracao_e_sumico(tmp_path, identidade_git):
    """Cobertura dedicada do passo 6 lado hub, mecanismo novo desta
    rodada. Hub com hook commit-msg existente, confirma passagem quando
    nada muda, falha explicita quando o conteudo muda, falha explicita
    quando o arquivo some."""
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    hooks_dir = hub / ".git" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    hook_commit_msg = hooks_dir / "commit-msg"
    hook_commit_msg.write_text(
        '#!/bin/sh\npython .squad/management/tools/staging_guard.py "$1"\n',
        encoding="utf-8",
    )
    modulo = _carregar_modulo(hub)

    conteudo_antes = modulo.capturar_hook_guarda_hub(hub)
    assert conteudo_antes is not None

    modulo.confirmar_hook_guarda_hub_intacto(hub, conteudo_antes)

    hook_commit_msg.write_text("#!/bin/sh\necho mexido\n", encoding="utf-8")
    with pytest.raises(modulo.ErroMigracao, match="alterado"):
        modulo.confirmar_hook_guarda_hub_intacto(hub, conteudo_antes)

    hook_commit_msg.unlink()
    with pytest.raises(modulo.ErroMigracao, match="sumiu"):
        modulo.confirmar_hook_guarda_hub_intacto(hub, conteudo_antes)


def test_confirmar_hook_guarda_hub_intacto_nao_exige_hook_que_nunca_existiu(tmp_path, identidade_git):
    """Hub sem hook commit-msg configurado e cenario real, squad
    instanciada sem passar pela pipeline completa de hooks, ou fixture de
    teste. Migracao nunca deveria exigir um hook que nunca existiu."""
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    modulo = _carregar_modulo(hub)

    conteudo_antes = modulo.capturar_hook_guarda_hub(hub)
    assert conteudo_antes is None

    modulo.confirmar_hook_guarda_hub_intacto(hub, conteudo_antes)


def test_reescrever_dominios_yaml_usa_dir_src_customizado_nunca_hardcoded(tmp_path):
    """Correcao de Rumo de SPEC-043, DOMINIOS.yaml desacoplado de
    spoke_registrador.py. Antes desta correcao, reescrever_dominios_yaml
    sempre gravava servico-x/src/ e servico-x/tests/ literais, ignorando
    os valores reais passados, porque reusava
    spoke_registrador.inserir_entradas_dominios sem adaptacao. DIR_SRC e
    DIR_TESTS diferentes do literal src//tests/ sao cenario real,
    configuravel na entrevista original via source_dir/tests_dir.

    DOMINIOS.yaml da squad construida precisa de fato declarar backend/ e
    backend-tests/ como os caminhos de dono vic-dev/vic-qa pra este teste
    ser realista, no fluxo real migrar() sempre le dir_src/dir_tests do
    proprio DOMINIOS.yaml antes de chamar reescrever_dominios_yaml, ver
    descobrir_dir_src_e_tests, nunca inventa um valor que nao esta no
    arquivo."""
    hub = _construir_squad_unico(tmp_path / "hub")
    dominios_path = hub / ".squad" / "management" / "DOMINIOS.yaml"
    dominios_path.write_text(
        dominios_path.read_text(encoding="utf-8")
        .replace("- caminho: src/", "- caminho: backend/")
        .replace("- caminho: tests/", "- caminho: backend-tests/"),
        encoding="utf-8",
    )
    modulo = _carregar_modulo(hub)

    texto_novo = modulo.reescrever_dominios_yaml(
        "backend/", "backend-tests/", "servico-x", "acme/servico-x", "python_backend"
    )

    dados = yaml.safe_load(texto_novo)
    caminhos = [entrada["caminho"] for entrada in dados["dominios"]]
    assert "servico-x/backend/" in caminhos
    assert "servico-x/backend-tests/" in caminhos
    assert "servico-x/src/" not in caminhos
    assert "servico-x/tests/" not in caminhos
    assert "backend/" not in caminhos
    assert "backend-tests/" not in caminhos


def test_remover_entradas_dominios_aborta_quando_nao_acha_a_entrada_pra_remover(tmp_path):
    """Revisao Ceptica SPEC-043, Vetor 2. Antes desta correcao,
    _remover_entradas_dominios nunca conferia quantas entradas de fato
    removeu, mesma disciplina que _flip_topologia_para_hub ja aplicava ao
    lado. DOMINIOS.yaml editado a mao fora do formato de linha exato
    esperado, aspas em volta do caminho no exemplo abaixo, fazia a funcao
    devolver o texto original sem remover nada, em silencio."""
    hub = _construir_squad_unico(tmp_path / "hub")
    modulo = _carregar_modulo(hub)
    texto = (
        "dominios:\n"
        '  - caminho: "src/"\n'
        "    dono: vic-dev\n"
    )

    with pytest.raises(modulo.ErroMigracao, match="src/"):
        modulo._remover_entradas_dominios(texto, {"src/"})


def test_migracao_nao_deixa_tag_do_hub_vazar_pro_spoke(tmp_path, identidade_git):
    """Revisao Ceptica SPEC-043, Vetor 1. Hub com tag anotada antes da
    migracao, cenario real, todo monorepo com release tem tag. Confirma
    que --no-tags no fetch e o check de pos condicao dentro de
    criar_spoke_via_subtree_split seguram a linha, spoke novo termina sem
    nenhuma tag, e que a tag original do hub nunca e tocada."""
    hub = _construir_squad_unico(tmp_path / "hub")
    _git(hub, "init", "-q")
    _git(hub, "add", "-A")
    _git(hub, "commit", "-q", "-m", "Commit inicial da squad")
    _git(hub, "tag", "-a", "v1.0.0", "-m", "release de mentira, nunca deveria ir pro spoke")

    (hub / "src" / "servico.py").write_text("def status():\n    return 'ok'\n", encoding="utf-8")
    _git(hub, "add", "src/servico.py")
    _git(hub, "commit", "-q", "-m", "feat: adiciona servico")

    (hub / "tests" / "test_servico.py").write_text("def test_status():\n    assert True\n", encoding="utf-8")
    _git(hub, "add", "tests/test_servico.py")
    _git(hub, "commit", "-q", "-m", "test: adiciona teste do servico")

    modulo = _carregar_modulo(hub)
    relatorio = modulo.migrar("servico-x", "2026-08-23")
    assert any("MIGRACAO OK" in linha for linha in relatorio)

    spoke = hub / "servico-x"
    assert _git(spoke, "tag", "-l").stdout.strip() == ""
    assert "v1.0.0" in _git(hub, "tag", "-l").stdout.strip().splitlines()
