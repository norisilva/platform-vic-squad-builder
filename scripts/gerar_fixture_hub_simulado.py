"""Gerador reproduzivel do fixture fixtures/hub-simulado/, SPEC-041.

Nunca editar fixtures/hub-simulado/ a mao. Este script e a fonte unica,
mesmo padrao que SPEC-045 ja fechou pra projects/loja-virtual, SPEC-041
Decisao fechada 3. Chama scripts/squad_builder.py pra montar o esqueleto
do hub a partir de fixtures/hub-simulado/squad_config.source.json, cria
os tres spokes locais com git init real, chama
template/.squad/management/tools/spoke_registrador.py pra registrar cada
um, grava as linhas de exemplo do LEDGER.jsonl, e fecha validando o
resultado contra squad_validator.py real, nunca contra fixture montado a
mao.

Uso:
    python scripts/gerar_fixture_hub_simulado.py

Alvo fixo, fixtures/hub-simulado/, sem parametro de caminho. Fixture
unica, nao generico. Teste de escala real fica fora do escopo deste
script, ver SPEC-041, Decisao fechada 2.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ALVO = REPO_ROOT / "fixtures" / "hub-simulado"
CONFIG_FONTE = ALVO / "squad_config.source.json"

# Nome do spoke, dono/repo do GitHub quando o spoke declara um, tipo de
# projeto quando o spoke declara um, SPEC-037. Sempre metadado, nunca
# remote de verdade, ver SPEC-041 Decisao fechada 1. servico-pagamento-novo
# escolhido de proposito, superstring literal de servico-pagamento,
# exercita o bug de substring solta que checar_spokes_gitignore ja
# corrigiu, ver Decisao fechada 2. Servico-pagamento ganha tipo_projeto
# pra existir cobertura real de ci.yml nascendo com job por stack
# declarado, os outros dois continuam sem o campo, cobrindo os dois
# caminhos na mesma fixture.
SPOKES = [
    ("servico-pagamento", None, "python_backend"),
    ("servico-pagamento-novo", None, None),
    ("servico-catalogo", "parceiro-exemplo/servico-catalogo", None),
]

CONTEUDO_SRC = '''"""Servico de mentira, fixture SPEC-041. Nunca roda em producao."""


def status() -> str:
    return "ok"
'''

CONTEUDO_TESTS = '''"""Teste trivial de fixture, SPEC-041. Fora da suite do squad-consultor."""


def test_trivial():
    assert True
'''

# Uma linha de handoff por spoke, SPEC-041 "Escopo detalhado do fixture".
# Status fechado de proposito, registro do passado, isento da checagem de
# caminho vivo de ledger_validator, mesmo assim aponta pra arquivo real
# que este proprio script acaba de criar, caminho feliz estruturalmente
# rico, nunca handoff proposital falho.
LEDGER_LINHAS = [
    '{"id":"SQ-002","tipo":"handoff","status":"fechado","de":"vic-arch","para":"vic-dev","data":"2026-08-23","titulo":"Fundacao do spoke servico-pagamento criada","caminhos":["servico-pagamento/src/"],"ref":"","detalhe":"Hub registrou o spoke, git init real, pronto pro dev entregar dominio."}',
    '{"id":"SQ-003","tipo":"handoff","status":"fechado","de":"vic-dev","para":"vic-qa","data":"2026-08-23","titulo":"Endpoint de status entregue em servico-pagamento-novo","caminhos":["servico-pagamento-novo/src/main.py"],"ref":"","detalhe":"TDD verde, funcao status pronta pra QA validar o segundo spoke."}',
    '{"id":"SQ-004","tipo":"handoff","status":"fechado","de":"vic-arch","para":"vic-dev","data":"2026-08-23","titulo":"Fundacao do spoke servico-catalogo criada, dono externo registrado","caminhos":["servico-catalogo/src/"],"ref":"","detalhe":"github_repo_slug de dono diferente do hub, caso multi dono de SPEC-039."}',
]


def _rodar(cmd: list[str], cwd: Path) -> None:
    print(f"\n[>>> {' '.join(cmd)}]")
    resultado = subprocess.run(cmd, cwd=cwd)
    if resultado.returncode != 0:
        print(f"[FALHA] comando retornou {resultado.returncode}, abortando geracao", file=sys.stderr)
        sys.exit(resultado.returncode)


def _remover_apenas_leitura(func, caminho, _exc_info):
    """onerror do shutil.rmtree. Objeto de git no Windows nasce so
    leitura, rmtree sozinho estoura PermissionError e para no meio,
    deixando .git/objects pra tras em silencio se ignore_errors=True
    mascarar o erro. Destrava o atributo e tenta de novo."""
    os.chmod(caminho, stat.S_IWRITE)
    func(caminho)


def limpar_estado_anterior() -> None:
    """Idempotencia. Uma execucao anterior que morreu no meio do caminho
    pode deixar os tres spokes fisicos no disco, cada um com `.git`
    proprio, mesmo depois que squad_instantiator.py resetou
    DOMINIOS.yaml, .gitignore e LEDGER.jsonl para o zero-spoke do
    template puro. Sobra assim faz montar_esqueleto_do_hub() falhar na
    checagem spokes-orfaos do proprio squad_builder.py, porque o disco
    tem spoke que o DOMINIOS.yaml recem-copiado nao conhece. Mesmo
    espirito do fix ja aplicado em gerar_fixture_unico_migrado.py, ver
    memoria geradores-fixture-sao-destrutivos-em-cima-de-checkout-existente.
    Limpa tudo que este gerador proprio recria do zero antes de
    comecar, pra rodar de novo sempre bater limpo em cima de qualquer
    resto."""
    for nome, _github_repo_slug, _tipo_projeto in SPOKES:
        spoke_dir = ALVO / nome
        if spoke_dir.exists():
            shutil.rmtree(spoke_dir, onerror=_remover_apenas_leitura)


def montar_esqueleto_do_hub() -> None:
    builder = REPO_ROOT / "scripts" / "squad_builder.py"
    _rodar(
        [sys.executable, str(builder), "--config", str(CONFIG_FONTE), "--target", str(ALVO)],
        cwd=REPO_ROOT,
    )


def criar_spoke_no_disco(nome: str) -> Path:
    spoke_dir = ALVO / nome
    (spoke_dir / "src").mkdir(parents=True, exist_ok=True)
    (spoke_dir / "tests").mkdir(parents=True, exist_ok=True)
    (spoke_dir / "src" / "main.py").write_text(CONTEUDO_SRC, encoding="utf-8", newline="\n")
    (spoke_dir / "tests" / "test_main.py").write_text(CONTEUDO_TESTS, encoding="utf-8", newline="\n")

    # Identidade de commit gravada local ao proprio spoke, nunca --global,
    # pra este script ficar reproduzivel em qualquer maquina sem depender
    # da config git pessoal de quem roda.
    _rodar(["git", "init"], cwd=spoke_dir)
    _rodar(["git", "config", "user.name", "Fixture Hub Simulado"], cwd=spoke_dir)
    _rodar(["git", "config", "user.email", "fixture@squad-consultor.local"], cwd=spoke_dir)
    _rodar(["git", "add", "-A"], cwd=spoke_dir)
    _rodar(["git", "commit", "-m", f"Commit inicial do spoke {nome}, fixture SPEC-041"], cwd=spoke_dir)
    return spoke_dir


def registrar_spoke(nome: str, github_repo_slug: str | None, tipo_projeto: str | None) -> None:
    registrador = ALVO / ".squad" / "management" / "tools" / "spoke_registrador.py"
    cmd = [sys.executable, str(registrador), "--caminho", nome]
    if github_repo_slug:
        cmd += ["--github-repo-slug", github_repo_slug]
    if tipo_projeto:
        cmd += ["--tipo-projeto", tipo_projeto]
    _rodar(cmd, cwd=ALVO)


def gravar_ledger_de_exemplo() -> None:
    ledger = ALVO / ".squad" / "management" / "LEDGER.jsonl"
    with ledger.open("a", encoding="utf-8", newline="\n") as arquivo:
        for linha in LEDGER_LINHAS:
            arquivo.write(linha + "\n")


def verificar_fixture() -> None:
    validador = ALVO / ".squad" / "management" / "tools" / "squad_validator.py"
    # Cenario V8_spokes de SPEC-041, as quatro checagens especificas de hub.
    _rodar(
        [
            sys.executable, str(validador),
            "--check", "spokes-orfaos",
            "--check", "spokes-gitignore",
            "--check", "spokes-git",
            "--check", "spokes-ci",
        ],
        cwd=ALVO,
    )
    # Checagem completa por cima, cobre o LEDGER.jsonl estendido e o
    # esqueleto do hub inteiro, nao so os tres pontos especificos de hub.
    _rodar([sys.executable, str(validador)], cwd=ALVO)


def main() -> None:
    limpar_estado_anterior()
    montar_esqueleto_do_hub()
    for nome, github_repo_slug, tipo_projeto in SPOKES:
        criar_spoke_no_disco(nome)
        registrar_spoke(nome, github_repo_slug, tipo_projeto)
    gravar_ledger_de_exemplo()
    verificar_fixture()
    print("\n[FIXTURE OK] fixtures/hub-simulado/ gerado, tres spokes registrados, validador limpo.")


if __name__ == "__main__":
    main()
