import sys
import os
import json
import subprocess
import tempfile
from pathlib import Path

def test_intake_parser_formulario_completo_gera_artefatos():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        input_file.write_text(f"""
Algum texto antes
SQUAD_FORM_INICIO
source_dir: my_src/
tests_dir: my_tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
Texto depois
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 0
        assert "[OK]" in res.stdout
        
        config_path = repo_root / "squad_config.json"
        run_file_path = repo_root / "squad_run.json"
        
        assert config_path.exists()
        assert run_file_path.exists()
        
        config = json.loads(config_path.read_text(encoding="utf-8"))
        assert len(config) >= 20
        assert config["{{DIR_SRC}}"] == "my_src/"
        assert config["{{TIPO_PROJETO}}"] == "python_backend"
        
        run_file = json.loads(run_file_path.read_text(encoding="utf-8"))
        assert run_file["board"] == "none"
        assert run_file["target"] == str(alvo)
        assert run_file["config"] == "squad_config.json"
        
        # Cleanup gerados no dir original
        config_path.unlink(missing_ok=True)
        run_file_path.unlink(missing_ok=True)

def test_intake_parser_campo_vazio_lista_pendente():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: 
tests_dir: my_tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none
alvo_absoluto: /tmp/alvo
tipo_projeto: python_backend
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 1
        assert "PENDENTE: source_dir" in res.stdout

def test_intake_parser_tipo_invalido_lista_pendente():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src/
tests_dir: my_tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: invalid_board
alvo_absoluto: /tmp/alvo
tipo_projeto: backend_invalido
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 1
        assert "PENDENTE: board" in res.stdout
        assert "PENDENTE: tipo_projeto" in res.stdout

def test_intake_parser_ignora_comentarios_apos_cerquilha():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src/ # este eh o diretorio source
tests_dir: tests/
nome_do_projeto: Test Project # nome do proj
github_repo_slug: owner/repo
board: none # board escolhido
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 0
        
        config_path = repo_root / "squad_config.json"
        run_file_path = repo_root / "squad_run.json"
        
        config = json.loads(config_path.read_text(encoding="utf-8"))
        assert config["{{DIR_SRC}}"] == "src/"
        assert config["{{NOME_DO_PROJETO}}"] == "Test Project"
        
        config_path.unlink(missing_ok=True)
        run_file_path.unlink(missing_ok=True)

def test_intake_parser_falha_se_get_defaults_vazio():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src/
tests_dir: tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        # Ocultar o SKILL.md e o contract temporariamente para testar a falha seca
        skill_path = repo_root / "skills" / "squad-setup" / "SKILL.md"
        contract_path = repo_root / "scripts" / "contract.json"
        
        # Mover os arquivos originais
        skill_path_bak = skill_path.with_suffix(".bak")
        contract_path_bak = contract_path.with_suffix(".bak")
        
        if skill_path.exists(): skill_path.rename(skill_path_bak)
        if contract_path.exists(): contract_path.rename(contract_path_bak)
        
        try:
            cmd = [sys.executable, str(parser_script), str(input_file)]
            res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
            
            assert res.returncode == 2
            assert "[ERRO FATAL]" in res.stderr
        finally:
            if skill_path_bak.exists(): skill_path_bak.rename(skill_path)
            if contract_path_bak.exists(): contract_path_bak.rename(contract_path)

def test_intake_parser_avisa_label_duplicado():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src1/
source_dir: src2/
tests_dir: tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert "Aviso: label duplicado encontrado: source_dir" in res.stderr
        
def test_intake_parser_traduz_erro_validador_para_pendente():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        
        (repo_root / "squad_config.json").unlink(missing_ok=True)
        (repo_root / "squad_run.json").unlink(missing_ok=True)
        
        # Path traversal ira quebrar o validador (A2) e o erro deve virar PENDENTE (A1)
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: ../fora/
tests_dir: tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 1
        assert "PENDENTE: source_dir" in res.stdout
        assert "validador rejeitou" in res.stdout
        # Garante que os artefatos nao foram pro disco original (A1)
        assert not (repo_root / "squad_config.json").exists()
        assert not (repo_root / "squad_run.json").exists()

def test_intake_parser_corta_cerquilha_somente_com_espaco():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        alvo = Path(temp_dir) / "alvo"
        input_file.write_text(f"""
SQUAD_FORM_INICIO
source_dir: src#1/ # este eh comentario
tests_dir: tests/
nome_do_projeto: Test Project
github_repo_slug: owner/repo
board: none # board escolhido
alvo_absoluto: {alvo}
tipo_projeto: python_backend
topologia_repositorio: unico
SQUAD_FORM_FIM
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 0
        config = json.loads((repo_root / "squad_config.json").read_text(encoding="utf-8"))
        assert config["{{DIR_SRC}}"] == "src#1/"
        
        (repo_root / "squad_config.json").unlink(missing_ok=True)
        (repo_root / "squad_run.json").unlink(missing_ok=True)

def test_intake_parser_sem_bloco_form_exit_1():
    repo_root = Path(__file__).resolve().parent.parent
    parser_script = repo_root / "scripts" / "intake_parser.py"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        input_file = Path(temp_dir) / "input.txt"
        input_file.write_text(f"""
Algum form aqui
source_dir: src/
""", encoding="utf-8")
        
        cmd = [sys.executable, str(parser_script), str(input_file)]
        res = subprocess.run(cmd, capture_output=True, text=True, cwd=repo_root)
        
        assert res.returncode == 1
        assert "Erro: Bloco SQUAD_FORM_INICIO e SQUAD_FORM_FIM nao encontrado." in res.stderr
