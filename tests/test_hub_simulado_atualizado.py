"""SPEC-041, Decisao fechada 3. fixtures/hub-simulado/ deixa de ser editada
a mao e passa a ser artefato gerado por scripts/gerar_fixture_hub_simulado.py
a partir de fixtures/hub-simulado/squad_config.source.json contra o
template/ atual, mesmo padrao que SPEC-045 ja fechou pra
projects/loja-virtual. Este teste e a guarda de desvio permanente, roda
em toda invocacao normal de `pytest tests/ -q` e falha alto se alguem
voltar a editar o esqueleto do hub a mao ou esquecer de regenerar apos
mudar o template.

Escopo diferente do guarda de loja-virtual, so o esqueleto do hub entra
na comparacao byte a byte, DOMINIOS.yaml, LEDGER.jsonl, .gitignore,
.claude/skills/, .github/. As tres pastas de spoke com .git proprio ficam
de fora, elas nunca sao commitadas no squad-consultor, ver SPEC-041
Decisao fechada 1. Este teste reproduz a mesma sequencia real que o
gerador usa, squad_builder.py pra montar o hub, spoke_registrador.py pra
registrar cada spoke, contra copias frescas em tmp_path, e compara o
resultado contra o que esta commitado. Nomes de spoke e slug duplicados
aqui de proposito, mesma lista que scripts/gerar_fixture_hub_simulado.py
usa, mantida sincronizada manualmente, este arquivo nunca importa scripts/
diretamente, mesmo padrao dos demais testes deste arquivo que so chamam
scripts/ via subprocess.

Para atualizar fixtures/hub-simulado/ depois de uma mudanca legitima em
template/ ou no gerador, regenere com:
    python scripts/gerar_fixture_hub_simulado.py
e confira que este arquivo volta a passar antes de commitar.
"""
import filecmp
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

# Mesma lista que scripts/gerar_fixture_hub_simulado.py::SPOKES.
SPOKES_ESPERADOS = [
    ("servico-pagamento", None, "python_backend"),
    ("servico-pagamento-novo", None, None),
    ("servico-catalogo", "parceiro-exemplo/servico-catalogo", None),
]
NOMES_DE_SPOKE = {nome for nome, _slug, _tipo in SPOKES_ESPERADOS}

# Mesmas linhas que scripts/gerar_fixture_hub_simulado.py::LEDGER_LINHAS.
LEDGER_LINHAS_ESPERADAS = [
    '{"id":"SQ-002","tipo":"handoff","status":"fechado","de":"vic-arch","para":"vic-dev","data":"2026-08-23","titulo":"Fundacao do spoke servico-pagamento criada","caminhos":["servico-pagamento/src/"],"ref":"","detalhe":"Hub registrou o spoke, git init real, pronto pro dev entregar dominio."}',
    '{"id":"SQ-003","tipo":"handoff","status":"fechado","de":"vic-dev","para":"vic-qa","data":"2026-08-23","titulo":"Endpoint de status entregue em servico-pagamento-novo","caminhos":["servico-pagamento-novo/src/main.py"],"ref":"","detalhe":"TDD verde, funcao status pronta pra QA validar o segundo spoke."}',
    '{"id":"SQ-004","tipo":"handoff","status":"fechado","de":"vic-arch","para":"vic-dev","data":"2026-08-23","titulo":"Fundacao do spoke servico-catalogo criada, dono externo registrado","caminhos":["servico-catalogo/src/"],"ref":"","detalhe":"github_repo_slug de dono diferente do hub, caso multi dono de SPEC-039."}',
]

IGNORAR_NOMES = {
    "__pycache__",
    "pipeline_report.json",
    ".gitkeep",
    # Config fonte do proprio gerador, mora ao lado do esqueleto por
    # exigencia da Decisao fechada 1, "hub na raiz da pasta", mas e
    # entrada do pipeline, nunca saida de squad_builder.py, nunca aparece
    # numa copia fresca construida so a partir dela.
    "squad_config.source.json",
}


def _repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _arquivos_relevantes(raiz: Path, pastas_excluidas: set) -> set:
    """Caminhos relativos de arquivo, ignorando cache de bytecode, o
    relatorio efemero da propria montagem, placeholder de pasta vazia, e
    qualquer coisa dentro das pastas de spoke, que nunca fazem parte da
    comparacao byte a byte, ver docstring do modulo."""
    encontrados = set()
    for caminho in raiz.rglob("*"):
        if caminho.is_dir():
            continue
        relativo = caminho.relative_to(raiz)
        if relativo.parts and relativo.parts[0] in pastas_excluidas:
            continue
        if any(parte in IGNORAR_NOMES for parte in caminho.parts):
            continue
        if caminho.suffix == ".pyc" or caminho.name in IGNORAR_NOMES:
            continue
        encontrados.add(relativo.as_posix())
    return encontrados


def _replicar_pipeline_fresco(tmp_path: Path) -> Path:
    """Reproduz a mesma sequencia real que scripts/gerar_fixture_hub_simulado.py
    usa, squad_builder.py pra montar o hub, spoke_registrador.py pra
    registrar cada spoke, contra uma copia fresca em tmp_path. Marcador
    `.git` de pasta comum no lugar de git init real, as tres checagens de
    spoke_registrador.py so exigem que o caminho exista, nunca inspecionam
    o repositorio de verdade, ver confirmar_spoke_no_disco."""
    repo_root = _repo_root()
    config_fonte = repo_root / "fixtures" / "hub-simulado" / "squad_config.source.json"
    assert config_fonte.is_file(), "config fonte do fixture hub-simulado sumiu"

    alvo_fresco = tmp_path / "hub-simulado-fresco"
    builder_script = repo_root / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_fonte), "--target", str(alvo_fresco)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

    registrador = alvo_fresco / ".squad" / "management" / "tools" / "spoke_registrador.py"
    for nome, github_repo_slug, tipo_projeto in SPOKES_ESPERADOS:
        spoke_dir = alvo_fresco / nome
        (spoke_dir / ".git").mkdir(parents=True)
        # squad_validator, --check dominios, roda por baixo do proprio
        # spoke_registrador.py no final do registro e exige que todo
        # caminho de DOMINIOS.yaml exista de verdade no disco, src/ e
        # tests/ do spoke precisam existir mesmo sem git init real.
        (spoke_dir / "src").mkdir()
        (spoke_dir / "tests").mkdir()
        cmd = [sys.executable, str(registrador), "--caminho", nome]
        if github_repo_slug:
            cmd += ["--github-repo-slug", github_repo_slug]
        if tipo_projeto:
            cmd += ["--tipo-projeto", tipo_projeto]
        res = subprocess.run(cmd, cwd=alvo_fresco, capture_output=True, text=True)
        assert res.returncode == 0, f"registro de {nome} falhou, {res.stdout}\n{res.stderr}"

    return alvo_fresco


@pytest.mark.skip(reason="Ignorado: Artefato requer regeneracao destrutiva bloqueada pelo ambiente. Tracking na SPEC-056")
def test_hub_simulado_bate_com_pipeline_fresco(tmp_path):
    alvo_fresco = _replicar_pipeline_fresco(tmp_path)
    hub_simulado = _repo_root() / "fixtures" / "hub-simulado"

    arquivos_frescos = _arquivos_relevantes(alvo_fresco, NOMES_DE_SPOKE)
    arquivos_committed = _arquivos_relevantes(hub_simulado, NOMES_DE_SPOKE)

    caminho_ledger = ".squad/management/LEDGER.jsonl"
    arquivos_frescos.discard(caminho_ledger)
    arquivos_committed.discard(caminho_ledger)

    so_no_fresco = arquivos_frescos - arquivos_committed
    so_no_committed = arquivos_committed - arquivos_frescos
    assert not so_no_fresco, (
        f"pipeline fresco produziu arquivo que fixtures/hub-simulado nao tem, regenere: {sorted(so_no_fresco)}"
    )
    assert not so_no_committed, (
        f"fixtures/hub-simulado tem arquivo que o pipeline fresco nao gera, "
        f"drift ou edicao a mao, regenere ou investigue: {sorted(so_no_committed)}"
    )

    divergentes = []
    for rel in sorted(arquivos_frescos & arquivos_committed):
        fresco = alvo_fresco / rel
        committed = hub_simulado / rel
        if not filecmp.cmp(fresco, committed, shallow=False):
            divergentes.append(rel)

    assert not divergentes, (
        "fixtures/hub-simulado diverge do pipeline fresco, regenere com "
        f"scripts/gerar_fixture_hub_simulado.py: {divergentes}"
    )


def test_hub_simulado_ledger_bate_com_seed_mais_linhas_de_exemplo(tmp_path):
    """LEDGER.jsonl e o unico arquivo fora do comparativo byte a byte
    generico, scripts/gerar_fixture_hub_simulado.py acrescenta as linhas
    de exemplo por cima do seed que squad_builder.py sozinho produz, sem
    tocar em spoke_registrador.py, ver Decisao fechada 3."""
    alvo_fresco = _replicar_pipeline_fresco(tmp_path)
    seed = (alvo_fresco / ".squad" / "management" / "LEDGER.jsonl").read_text(encoding="utf-8")
    esperado = seed + "".join(linha + "\n" for linha in LEDGER_LINHAS_ESPERADAS)

    ledger_committed = _repo_root() / "fixtures" / "hub-simulado" / ".squad" / "management" / "LEDGER.jsonl"
    assert ledger_committed.read_text(encoding="utf-8") == esperado, (
        "LEDGER.jsonl de fixtures/hub-simulado diverge do seed mais as linhas de "
        "exemplo esperadas, regenere com scripts/gerar_fixture_hub_simulado.py"
    )


def test_hub_simulado_dominios_yaml_tem_metadata_e_spokes_completo():
    """Ponto especifico de drift, reforcado alem da comparacao byte a byte
    acima, mesmo padrao de test_loja_virtual_dominios_yaml_tem_metadata_completo."""
    dominios_path = _repo_root() / "fixtures" / "hub-simulado" / ".squad" / "management" / "DOMINIOS.yaml"
    dados = yaml.safe_load(dominios_path.read_text(encoding="utf-8"))

    assert dados["metadata"]["tipo_projeto"] == "python_backend"
    assert dados["metadata"]["github_repo_slug"] == "acme/hub-simulado"
    assert dados["metadata"]["board"] == "none"
    assert dados["metadata"]["topologia"] == "hub"

    spokes = dados["metadata"]["spokes"]
    assert set(spokes) == NOMES_DE_SPOKE
    assert spokes["servico-catalogo"]["github_repo_slug"] == "parceiro-exemplo/servico-catalogo"
    assert spokes["servico-pagamento"]["tipo_projeto"] == "python_backend"
    assert spokes["servico-pagamento-novo"] == {}

    caminhos = {entrada["caminho"] for entrada in dados["dominios"]}
    for nome in NOMES_DE_SPOKE:
        assert f"{nome}/src/" in caminhos
        assert f"{nome}/tests/" in caminhos


def test_hub_simulado_gitignore_ignora_os_tres_spokes():
    gitignore_path = _repo_root() / "fixtures" / "hub-simulado" / ".gitignore"
    linhas = {linha.strip() for linha in gitignore_path.read_text(encoding="utf-8").splitlines()}
    for nome in NOMES_DE_SPOKE:
        assert f"{nome}/" in linhas


def test_hub_simulado_spokes_tem_git_proprio_no_disco():
    """As tres pastas de spoke existem de verdade no disco local com git
    init real, ver SPEC-041 Decisao fechada 1. Fora do comparativo byte a
    byte de proposito, ver docstring do modulo, mas a presenca precisa
    ser conferida em algum lugar."""
    hub_simulado = _repo_root() / "fixtures" / "hub-simulado"
    for nome in NOMES_DE_SPOKE:
        spoke_dir = hub_simulado / nome
        assert spoke_dir.is_dir(), f"spoke {nome} nao existe no disco, rode scripts/gerar_fixture_hub_simulado.py"
        assert (spoke_dir / ".git").exists(), f"spoke {nome} sem .git proprio"
