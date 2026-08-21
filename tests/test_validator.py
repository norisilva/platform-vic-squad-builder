import pytest
import subprocess
import json
import sys
from pathlib import Path

def test_validator_reprova_dir_rooted_e_drive(tmp_path):
    repo_root = Path(__file__).parent.parent
    validator_script = repo_root / "scripts" / "squad_config_validator.py"
    
    config = {
        "{{DIR_SRC}}": "/evil_root/",
        "{{DIR_TESTS}}": "C:/evil/"
    }
    
    config_file = tmp_path / "squad_config_bad.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")
    
    res = subprocess.run([sys.executable, str(validator_script), str(config_file)], capture_output=True, text=True)
    
    assert res.returncode != 0
    assert "deve ser um caminho relativo, nao absoluto" in res.stdout
    assert "evil_root" in res.stdout
    assert "C:/evil/" in res.stdout

def test_validator_reprova_backslash_traversal_cross_os(tmp_path):
    # O objetivo deste teste e blindar a divergencia Windows versus Linux (onde \ nao e separador de dir)
    repo_root = Path(__file__).parent.parent
    validator_script = repo_root / "scripts" / "squad_config_validator.py"
    
    config = {
        "{{DIR_SRC}}": "..\\evil/",
    }
    
    config_file = tmp_path / "squad_config_bad.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")
    
    res = subprocess.run([sys.executable, str(validator_script), str(config_file)], capture_output=True, text=True)
    
    assert res.returncode != 0
    assert "nao pode conter traversal ('..')" in res.stdout
