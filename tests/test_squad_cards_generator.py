"""SPEC-011 e SPEC-012.

squad_cards_generator.py so faz sentido depois que squad_builder.py ja
instanciou a squad, entao todo teste aqui monta o alvo de verdade
primeiro chamando squad_builder.py, sem mock, mesma disciplina de
test_pipeline_e2e.py.
"""

import sys
import json
import subprocess
import tempfile
from pathlib import Path


def get_config_data():
    return {
        "{{PATH_LEDGER}}": ".squad/management/LEDGER.jsonl",
        "{{PATH_DOMINIOS}}": ".squad/management/DOMINIOS.yaml",
        "{{PATH_ADVISORS}}": ".squad/integration/ADVISORS.yaml",
        "{{PATH_QUALITY_GATES}}": ".squad/management/general-rules/QUALITY_GATES.md",
        "{{PATH_PROCESS}}": ".squad/management/general-rules/PROCESS.md",
        "{{PATH_PROTOCOLO_WORKTREES}}": ".squad/management/PROTOCOLO_WORKTREES.md",
        "{{PATH_FEATURE_SPEC_TEMPLATE}}": ".squad/planning/templates/FEATURE_SPEC_TEMPLATE.md",
        "{{DIR_DOCS_FEATURES}}": "docs/features/",
        "{{DIR_DOCS_ARCH}}": "docs/architecture/",
        "{{DIR_DOCS_GUIDES}}": "docs/guides/",
        "{{DIR_SKILLS}}": ".claude/skills/",
        "{{DIR_AGENTS}}": ".claude/agents/",
        "{{DIR_SRC}}": "src/",
        "{{DIR_TESTS}}": "tests/",
        "{{DIR_QA}}": ".squad/qa/",
        "{{DIR_CODE_REVIEW}}": ".squad/code_review/",
        "{{DIR_TOOLS}}": ".squad/management/tools/",
        "{{NOME_DO_PROJETO}}": "Nome Real do Projeto",
        "{{GITHUB_REPO_SLUG}}": "owner/repo-teste",
        "{{TIPO_PROJETO}}": "python_backend",
        "{{BOARD}}": "none",
        "{{TOPOLOGIA_REPOSITORIO}}": "unico",
    }


CARDS_FUNDACIONAIS_ESPERADOS = {
    ("Discovery & BPMN", "vic-biz", "business/discovery"),
    ("Desenho de Solucao & Integracoes", "vic-solution-arch", "architecture/solution"),
    ("Workflow, Roadmap & DoD/DoR de Produto", "vic-pm", "agile/governance"),
    ("DoR/DoD Tecnico & Padroes base", "vic-arch", "architecture/code"),
}

DOMINIOS_VALIDOS = {"code_review", "qa"} | {dominio for _titulo, _persona, dominio in CARDS_FUNDACIONAIS_ESPERADOS}


def _repo_root():
    return Path(__file__).resolve().parent.parent


def _build_squad(temp_dir: Path) -> Path:
    target_dir = Path(temp_dir) / "alvo"
    config_path = Path(temp_dir) / "squad_config.json"
    config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

    builder_script = _repo_root() / "scripts" / "squad_builder.py"
    res = subprocess.run(
        [sys.executable, str(builder_script), "--config", str(config_path), "--target", str(target_dir)],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
    return target_dir


def test_cards_generator_golden_via_target():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        cwd_antes = Path.cwd()
        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert "[PIPELINE OK]" in res.stdout

        # BUG-008, o gerador nunca pode gravar uma segunda copia solta do
        # manifesto no diretorio de onde o script foi invocado.
        assert not (cwd_antes / "cards_manifest.json").exists(), (
            "gerador vazou copia do manifesto no diretorio de invocacao"
        )

        manifesto_no_alvo = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
        assert manifesto_no_alvo.exists()
        manifest = json.loads(manifesto_no_alvo.read_text(encoding="utf-8"))
        assert len(manifest) > 0
        for card in manifest:
            assert set(card.keys()) >= {"titulo", "descricao", "persona", "prioridade", "dominio"}
            assert card["dominio"] in DOMINIOS_VALIDOS

        # cards_reviewer.json e cards_qa.json continuam sendo gravados dentro
        # do alvo, mesmo artefato que squad_pipeline.py sempre produziu.
        # BUG-005, cards_manifest.json, o unico com os 9 cards mesclados,
        # tambem e gravado dentro do alvo, ao lado dos dois parciais, e e
        # dele que o board_sync.py chamado a parte depois da aprovacao
        # humana depende de verdade.
        assert (target_dir / ".squad" / "management" / "tools" / "cards_reviewer.json").exists()
        assert (target_dir / ".squad" / "management" / "tools" / "cards_qa.json").exists()


def test_cards_generator_via_run_file():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        run_file_path = Path(temp_dir) / "squad_run.json"
        run_file_path.write_text(json.dumps({
            "config": str(Path(temp_dir) / "squad_config.json"),
            "target": str(target_dir),
            "board": "none",
        }), encoding="utf-8")

        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--run-file", str(run_file_path)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        manifesto_no_alvo = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
        assert manifesto_no_alvo.exists()


def test_cards_generator_inclui_deck_fundacional():
    """BUG-003, SPEC-053. O deck fundacional e fixo, sempre presente no
    manifesto de qualquer squad instanciada, independente do catalogo de
    guardrail do tipo de projeto, e estritamente aditivo aos cards de
    code_review e qa que os extractors ja produziam."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        manifesto_no_alvo = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
        manifest = json.loads(manifesto_no_alvo.read_text(encoding="utf-8"))
        encontrados = {(c["titulo"], c["persona"], c["dominio"]) for c in manifest}
        faltando = CARDS_FUNDACIONAIS_ESPERADOS - encontrados
        assert not faltando, f"deck fundacional incompleto, faltando: {faltando}"

        assert any(c["dominio"] == "code_review" for c in manifest), "deck fundacional nao pode substituir cards de code_review"
        assert any(c["dominio"] == "qa" for c in manifest), "deck fundacional nao pode substituir cards de qa"


def test_cards_generator_ordem_cronologica_sdlc():
    """BUG-009. O deck fundacional vem primeiro no manifesto, na ordem de
    SDLC business/discovery -> architecture/solution -> agile/governance
    -> architecture/code, e code_review/qa so aparecem depois. Sem essa
    ordem, o card tecnico de QA ou code_review aparece antes do card de
    desenho de solucao do qual ele depende."""
    ordem_fundacional_esperada = [
        "business/discovery",
        "architecture/solution",
        "agile/governance",
        "architecture/code",
    ]

    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))

        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        manifesto_no_alvo = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
        manifest = json.loads(manifesto_no_alvo.read_text(encoding="utf-8"))
        dominios_fundacionais = [d for _titulo, _persona, d in CARDS_FUNDACIONAIS_ESPERADOS]
        dominios_em_ordem = [c["dominio"] for c in manifest if c["dominio"] in dominios_fundacionais]
        assert dominios_em_ordem == ordem_fundacional_esperada

        indice_ultimo_fundacional = max(
            i for i, c in enumerate(manifest) if c["dominio"] in dominios_fundacionais
        )
        indice_primeiro_extraido = min(
            (i for i, c in enumerate(manifest) if c["dominio"] in {"code_review", "qa"}),
            default=len(manifest),
        )
        assert indice_ultimo_fundacional < indice_primeiro_extraido, (
            "deck fundacional precisa vir inteiro antes dos cards de code_review e qa"
        )


def test_cards_generator_abre_ledger_kickoff_vic_biz():
    """BUG-020. O card fundacional Discovery & BPMN sempre existiu no
    deck, mas so chegava ao board, nunca ao ledger, entao vic-biz nunca
    achava trabalho esperando quando lia o ledger no proprio passo 1 do
    fluxo dela. O gerador de cards agora tambem abre essa linha, uma vez
    so, idempotente mesmo se o gerador rodar de novo sobre o mesmo alvo."""
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = _build_squad(Path(temp_dir))
        ledger_path = target_dir / ".squad" / "management" / "LEDGER.jsonl"
        linhas_antes = ledger_path.read_text(encoding="utf-8").splitlines()
        assert len(linhas_antes) == 1, "seed do template deveria trazer so SQ-001 antes do gerador rodar"

        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        linhas_depois = ledger_path.read_text(encoding="utf-8").splitlines()
        assert len(linhas_depois) == 2, "gerador de cards deveria abrir exatamente uma linha nova no ledger"
        nova = json.loads(linhas_depois[-1])
        assert nova["id"] == "SQ-002"
        assert nova["tipo"] == "handoff"
        assert nova["status"] == "aberto"
        assert nova["de"] == "vic-arch"
        assert nova["para"] == "vic-biz"
        assert nova["titulo"] == "Discovery & BPMN"

        # Reinvocacao sobre o mesmo alvo, por exemplo humano repetindo o
        # passo do agente squad-cards, nunca duplica a linha.
        res_repetido = subprocess.run(cmd, capture_output=True, text=True)
        assert res_repetido.returncode == 0, f"{res_repetido.stdout}\n{res_repetido.stderr}"
        linhas_apos_repeticao = ledger_path.read_text(encoding="utf-8").splitlines()
        assert len(linhas_apos_repeticao) == 2, "reinvocacao do gerador nao pode duplicar a linha de kickoff"


def test_cards_generator_sem_squad_instanciada_retorna_2():
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo_nunca_montado"
        cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
        cmd = [sys.executable, str(cards_script), "--target", str(target_dir)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2
        assert "squad-montador" in res.stderr


def test_cards_generator_sem_run_file_nem_target_retorna_2():
    cards_script = _repo_root() / "scripts" / "squad_cards_generator.py"
    res = subprocess.run([sys.executable, str(cards_script)], capture_output=True, text=True)
    assert res.returncode == 2
