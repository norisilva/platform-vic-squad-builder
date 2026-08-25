import sys
import os
import json
import subprocess
import shutil
import tempfile
from pathlib import Path

def test_pipeline_golden():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    
    # Create temp dir
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        
        # Write config using the exact defaults from contract.json / squad-setup/SKILL.md
        config_data = {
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
            "{{TOPOLOGIA_REPOSITORIO}}": "unico"
        }
        config_path.write_text(json.dumps(config_data), encoding="utf-8")
        
        # O teste deve rodar estritamente sobre a copia do template sem mocks falsos.
        # Os diretorios que a template tem ja devem bater com esse padrao.
        # Nao precriamos NADA alem da target_dir.
        
        # 1. Golden Run (Idempotencia pass 1)
        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print("STDOUT:", res.stdout)
            print("STDERR:", res.stderr)
        assert res.returncode == 0, f"Falha no run 1: {res.stderr}"
        assert "[PIPELINE OK]" in res.stdout
        
        # Assert report
        report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
        assert report_path.exists()
        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert len(report) >= 8 # validate, instantiate, verify, extract_rev, extract_qa, cards, sync_cards, verify_final
        
        # O ultimo estagio e verify_final, o penultimo (indice 6 ou iteracao do report) e o sync onde inserimos os cards
        tem_cards = any("dry_run_cards" in stage for stage in report)
        assert tem_cards, "O array dry_run_cards deve existir no report"

        # BUG-005, um unico estagio de sync contra o manifesto mesclado,
        # nunca mais sync_reviewer/sync_qa separados contra os parciais.
        estagio_sync = next(e for e in report if e["stage"] == "sync_cards")
        assert estagio_sync["status"] == "ok"
        
        lock_path = target_dir / ".squad" / "management" / "squad_config.lock.json"
        assert lock_path.exists(), "O arquivo de lock deve ser gerado apos o dry-run"
            
        # Assert DOMINIOS.yaml persistence
        dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
        texto = dominios_path.read_text(encoding="utf-8")
        assert 'tipo_projeto: "python_backend"' in texto or 'tipo_projeto: python_backend' in texto
        assert 'github_repo_slug: "owner/repo-teste"' in texto or 'github_repo_slug: owner/repo-teste' in texto
        
        # Assert cards exists
        assert (target_dir / ".squad" / "management" / "tools" / "cards_reviewer.json").exists()
        assert (target_dir / ".squad" / "management" / "tools" / "cards_qa.json").exists()
        # BUG-005, cards_manifest.json e o unico arquivo que o estagio
        # sync_cards de fato le, precisa ter os 9 cards, review, qa e o
        # deck fundacional de negocio/arquitetura/PM, todos mesclados.
        manifesto_path = target_dir / ".squad" / "management" / "tools" / "cards_manifest.json"
        assert manifesto_path.exists()
        manifesto = json.loads(manifesto_path.read_text(encoding="utf-8"))
        dominios_manifesto = {card["dominio"] for card in manifesto}
        assert {"business/discovery", "architecture/solution", "agile/governance", "architecture/code"} <= dominios_manifesto
        
        # Assert no orphan tokens
        for root, _, files in os.walk(target_dir):
            for file in files:
                if file.endswith((".py", ".md", ".yaml", ".jsonl")):
                    p = Path(root) / file
                    try:
                        content = p.read_text(encoding="utf-8")
                        assert "{{" not in content, f"Token orfao encontrado em {p}"
                    except UnicodeDecodeError:
                        pass
        
        # 2. Idempotencia Run (Idempotencia pass 2)
        res2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res2.returncode == 0, f"Falha no run 2: {res2.stderr}"
        assert "[PIPELINE OK]" in res2.stdout
        
        # 3. Negative run (Missing key)
        del config_data["{{TIPO_PROJETO}}"]
        config_path.write_text(json.dumps(config_data), encoding="utf-8")
        cmd_neg = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res_neg = subprocess.run(cmd_neg, capture_output=True, text=True)
        assert res_neg.returncode == 2 # validate failed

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
        "{{TOPOLOGIA_REPOSITORIO}}": "unico"
    }

def test_lock_nao_gravado_quando_verify_final_falha():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        
        # Monta alvo que reprova o validador
        bad_md = target_dir / ".squad" / "TD_001.md"
        bad_md.parent.mkdir(parents=True, exist_ok=True)
        bad_md.write_text("123 bad prefix\n", encoding="utf-8")
        
        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode not in (4, 8):
            print("STDOUT:", res.stdout)
            print("STDERR:", res.stderr)
        assert res.returncode in (4, 8)
        
        lock_path = target_dir / ".squad" / "management" / "squad_config.lock.json"
        assert not lock_path.exists()
        
        cmd_on = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "on"]
        res_on = subprocess.run(cmd_on, capture_output=True, text=True)
        assert res_on.returncode == 7

def test_off_nao_grava_lock():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        
        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "off"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0
        
        lock_path = target_dir / ".squad" / "management" / "squad_config.lock.json"
        assert not lock_path.exists()

def test_on_com_board_diferente_do_dry_retorna_7():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        
        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0
        
        cmd_on = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "jira", "--sync", "on"]
        res_on = subprocess.run(cmd_on, capture_output=True, text=True)
        assert res_on.returncode == 7

def test_validator_reprova_path_customizado_sem_flag():
    repo_root = Path(__file__).resolve().parent.parent
    validator_script = repo_root / "scripts" / "squad_config_validator.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        config_path = Path(temp_dir) / "squad_config.json"
        data = get_config_data()
        data["{{PATH_LEDGER}}"] = "custom/LEDGER.jsonl" # Chave fechada
        config_path.write_text(json.dumps(data), encoding="utf-8")
        
        res = subprocess.run([sys.executable, str(validator_script), str(config_path)], capture_output=True, text=True)
        assert res.returncode == 2
        assert "A chave {{PATH_LEDGER}} e estrutural e nao pode ser customizada" in res.stdout

def test_validator_aceita_path_customizado_com_flag():
    repo_root = Path(__file__).resolve().parent.parent
    validator_script = repo_root / "scripts" / "squad_config_validator.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        config_path = Path(temp_dir) / "squad_config.json"
        data = get_config_data()
        data["{{PATH_LEDGER}}"] = "custom/LEDGER.jsonl"
        config_path.write_text(json.dumps(data), encoding="utf-8")
        
        res = subprocess.run([sys.executable, str(validator_script), str(config_path), "--allow-custom-paths"], capture_output=True, text=True)
        assert res.returncode == 0

def test_run_file_cleanup_e_dry_run():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        
        run_file_path = Path(temp_dir) / "squad_run.json"
        run_file_path.write_text(json.dumps({
            "config": str(config_path),
            "target": str(target_dir),
            "board": "none"
        }), encoding="utf-8")
        
        # Dry run via run-file
        cmd = [sys.executable, str(pipeline_script), "--run-file", str(run_file_path), "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0
        
        assert config_path.exists()
        assert run_file_path.exists()
        
        # On via run-file (deve rodar cleanup)
        cmd_on = [sys.executable, str(pipeline_script), "--run-file", str(run_file_path), "--sync", "on"]
        res_on = subprocess.run(cmd_on, capture_output=True, text=True)
        assert res_on.returncode == 0
        
        assert not config_path.exists()
        assert not run_file_path.exists()

def test_run_file_incompleto():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        run_file_path = Path(temp_dir) / "squad_run.json"
        run_file_path.write_text(json.dumps({
            "target": "algum_lugar"
            # faltam config e board
        }), encoding="utf-8")
        
        cmd = [sys.executable, str(pipeline_script), "--run-file", str(run_file_path), "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 2

def _git_init(target_dir: Path):
    target_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=target_dir, check=True)


def test_install_hook_grava_pre_commit_quando_alvo_e_repo_git():
    # SPEC-004, o hook nativo precisa existir de verdade apos a pipeline
    # rodar contra um alvo que ja e raiz de repositorio git.
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        pre_commit_path = target_dir / ".git" / "hooks" / "pre-commit"
        commit_msg_path = target_dir / ".git" / "hooks" / "commit-msg"
        assert pre_commit_path.is_file()
        assert commit_msg_path.is_file()

        conteudo_pre = pre_commit_path.read_text(encoding="utf-8")
        assert "squad_validator.py" in conteudo_pre
        assert "staging_guard.py" not in conteudo_pre
        assert "Gerado por scripts/squad_pipeline.py" in conteudo_pre

        conteudo_msg = commit_msg_path.read_text(encoding="utf-8")
        assert "staging_guard.py" in conteudo_msg
        # staging_guard.py precisa receber o caminho do arquivo de
        # mensagem, so existe no ciclo de vida do hook commit-msg, nunca
        # no pre-commit, senao [handoff] nunca e reconhecido de verdade
        assert '"$1"' in conteudo_msg
        assert "Gerado por scripts/squad_pipeline.py" in conteudo_msg


def test_install_hook_pula_quando_alvo_sem_git():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert not (target_dir / ".git").exists()

        report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        estagio = next(e for e in report if e["stage"] == "install_hook")
        assert estagio["status"] == "ok"
        assert "nao e reconhecido como raiz de repositorio git" in estagio["summary"]


def test_install_hook_nao_sobrescreve_hook_de_terceiro():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)

        hooks_dir = target_dir / ".git" / "hooks"
        hooks_dir.mkdir(parents=True, exist_ok=True)
        hook_path = hooks_dir / "pre-commit"
        conteudo_de_terceiro = "#!/bin/sh\necho hook da empresa, nao mexer\n"
        hook_path.write_text(conteudo_de_terceiro, encoding="utf-8")

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"
        assert hook_path.read_text(encoding="utf-8") == conteudo_de_terceiro
        # o outro hook, commit-msg, nao tinha nada de terceiro, precisa
        # ter sido instalado normalmente mesmo com pre-commit preservado
        assert (hooks_dir / "commit-msg").is_file()

        report_path = target_dir / ".squad" / "management" / "pipeline_report.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        estagio = next(e for e in report if e["stage"] == "install_hook")
        assert "nao sobrescrito" in estagio["summary"]
        assert "pre-commit" in estagio["summary"]
        assert "instalados commit-msg" in estagio["summary"]


def test_install_hook_e_idempotente_em_rerun():
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res1 = subprocess.run(cmd, capture_output=True, text=True)
        assert res1.returncode == 0
        hook_path = target_dir / ".git" / "hooks" / "pre-commit"
        msg_hook_path = target_dir / ".git" / "hooks" / "commit-msg"
        conteudo1 = hook_path.read_text(encoding="utf-8")
        conteudo1_msg = msg_hook_path.read_text(encoding="utf-8")

        res2 = subprocess.run(cmd, capture_output=True, text=True)
        assert res2.returncode == 0
        assert hook_path.read_text(encoding="utf-8") == conteudo1
        assert msg_hook_path.read_text(encoding="utf-8") == conteudo1_msg


def test_hooks_instalados_funcionam_de_verdade_num_git_commit_real():
    # A prova mais forte, deixa o proprio git rodar os hooks instalados,
    # nao so chama o script diretamente. Cobre a classe de bug real
    # encontrada nesta sessao, staging_guard.py preso no hook errado
    # nunca enxergaria o marcador [handoff] porque pre-commit roda antes
    # da mensagem existir.
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)
        subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=target_dir, check=True)
        subprocess.run(["git", "config", "user.name", "teste"], cwd=target_dir, check=True)

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        # commit inicial, escopo cruza varios dominios de proposito, e o
        # bootstrap do espaco inteiro, precisa do marcador [estrutural],
        # mesmo padrao do precedente real SQ-001 do template
        subprocess.run(["git", "add", "-A"], cwd=target_dir, check=True)
        res_commit_ok = subprocess.run(
            ["git", "commit", "-m", "[estrutural] bootstrap inicial do espaco"],
            cwd=target_dir, capture_output=True, text=True,
        )
        assert res_commit_ok.returncode == 0, res_commit_ok.stdout + res_commit_ok.stderr

        # agora um commit cruzando dominio sem marcador, precisa reprovar
        (target_dir / "src" / "novo.txt").write_text("x", encoding="utf-8")
        (target_dir / ".squad" / "code_review" / "novo.txt").parent.mkdir(parents=True, exist_ok=True)
        (target_dir / ".squad" / "code_review" / "novo.txt").write_text("x", encoding="utf-8")
        subprocess.run(["git", "add", "src/novo.txt", ".squad/code_review/novo.txt"], cwd=target_dir, check=True)

        res_sem_marcador = subprocess.run(
            ["git", "commit", "-m", "sem marcador nenhum"],
            cwd=target_dir, capture_output=True, text=True,
        )
        assert res_sem_marcador.returncode != 0

        # com [handoff] na mensagem, o mesmo staging precisa passar,
        # so funciona se staging_guard.py estiver no hook commit-msg
        # certo, recebendo o arquivo de mensagem de verdade
        res_com_marcador = subprocess.run(
            ["git", "commit", "-m", "[handoff] movendo arquivo entre dominios"],
            cwd=target_dir, capture_output=True, text=True,
        )
        assert res_com_marcador.returncode == 0, res_com_marcador.stdout + res_com_marcador.stderr


def test_install_hook_respeita_core_hookspath_configurado(tmp_path=None):
    # Achado no self-review, empresa que centraliza hooks via
    # core.hooksPath, comum no publico alvo deste produto, precisa que
    # o hook seja escrito onde o git de fato vai procurar, nao sempre
    # em .git/hooks.
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        target_dir = Path(temp_dir) / "alvo"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")
        _git_init(target_dir)
        subprocess.run(["git", "config", "core.hooksPath", ".githooks-empresa"], cwd=target_dir, check=True)

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert not (target_dir / ".git" / "hooks" / "pre-commit").exists()
        hook_customizado = target_dir / ".githooks-empresa" / "pre-commit"
        assert hook_customizado.is_file()
        assert "squad_validator.py" in hook_customizado.read_text(encoding="utf-8")


def test_install_hook_nao_escreve_no_repo_de_fora_quando_squad_aninhada_sem_git_proprio():
    # Achado no self-review, so confiar em git rev-parse --git-path
    # hooks sem checar antes que o alvo E a raiz do repo escreveria no
    # hook do monorepo inteiro, nao so desta squad, hijack de hook de
    # projetos vizinhos. Precisa continuar pulando esse caso.
    repo_root = Path(__file__).resolve().parent.parent
    pipeline_script = repo_root / "scripts" / "squad_pipeline.py"
    with tempfile.TemporaryDirectory() as temp_dir:
        monorepo = Path(temp_dir) / "monorepo"
        _git_init(monorepo)
        target_dir = monorepo / "squad_aninhada"
        config_path = Path(temp_dir) / "squad_config.json"
        config_path.write_text(json.dumps(get_config_data()), encoding="utf-8")

        cmd = [sys.executable, str(pipeline_script), "--config", str(config_path), "--target", str(target_dir), "--board", "github", "--sync", "dry"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        assert res.returncode == 0, f"{res.stdout}\n{res.stderr}"

        assert not (monorepo / ".git" / "hooks" / "pre-commit").exists()
        assert not (target_dir / ".git").exists()


def main():
    test_pipeline_golden()
    test_lock_nao_gravado_quando_verify_final_falha()
    test_off_nao_grava_lock()
    test_on_com_board_diferente_do_dry_retorna_7()
    test_validator_reprova_path_customizado_sem_flag()
    test_validator_aceita_path_customizado_com_flag()
    test_run_file_cleanup_e_dry_run()
    test_run_file_incompleto()
    print("Testes E2E executados com sucesso!")

if __name__ == "__main__":
    main()
