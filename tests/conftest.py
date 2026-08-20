"""Fixtures e marcadores compartilhados da suite.

O harness de Java/Maven real fica aqui porque varios testes de guardrail
precisam da mesma verificacao, ambiente com JDK e Maven no PATH roda a
prova real contra a ferramenta, ambiente sem isso pula com motivo claro,
nunca falha o gate padrao do repositorio por falta de toolchain externa.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

JAVA_DISPONIVEL = shutil.which("java") is not None
# No Windows o Python usa CreateProcess direto, sem shell, o shim "mvn" sem
# extensao nao e executavel assim, precisa do "mvn.cmd" explicito.
MAVEN_EXECUTAVEL = shutil.which("mvn.cmd") or shutil.which("mvn")
MAVEN_DISPONIVEL = MAVEN_EXECUTAVEL is not None

requer_java_maven = pytest.mark.skipif(
    not (JAVA_DISPONIVEL and MAVEN_DISPONIVEL),
    reason="JDK ou Maven ausente neste ambiente, guardrail nao verificado contra a ferramenta real",
)


def rodar_maven(projeto_dir: Path, *goals: str, timeout: int = 180) -> subprocess.CompletedProcess:
    """Roda Maven em modo batch e quieto contra um projeto escrito em disco."""
    cmd = [MAVEN_EXECUTAVEL, "-q", "-B", *goals]
    return subprocess.run(
        cmd, cwd=projeto_dir, capture_output=True, text=True, timeout=timeout
    )


@pytest.fixture
def maven_runner():
    return rodar_maven
