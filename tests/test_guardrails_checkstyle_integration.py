"""Verificacao real do guardrail Checkstyle contra o plugin Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py. Prova que
o guardrail gerado reprova codigo violando e nao acusa falso positivo em
codigo conforme, algo que o teste estrutural puro nao consegue garantir.
"""

import subprocess
import sys
from pathlib import Path
from textwrap import dedent

from conftest import requer_java_maven

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_SCRIPT = (
    REPO_ROOT
    / "template"
    / ".claude"
    / "skills"
    / "guardrails-backend-checkstyle"
    / "scripts"
    / "render_checkstyle.py"
)

POM = dedent(
    """\
    <project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion>
      <groupId>com.exemplo</groupId>
      <artifactId>guardrail-fixture</artifactId>
      <version>1.0.0</version>
      <packaging>jar</packaging>
      <properties>
        <maven.compiler.release>21</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
      </properties>
      <build>
        <plugins>
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-checkstyle-plugin</artifactId>
            <version>3.6.0</version>
            <configuration>
              <configLocation>checkstyle.xml</configLocation>
              <violationSeverity>error</violationSeverity>
              <failOnViolation>true</failOnViolation>
              <failsOnError>true</failsOnError>
            </configuration>
          </plugin>
        </plugins>
      </build>
    </project>
    """
)

FIXTURE_VIOLANDO = dedent(
    """\
    package com.exemplo.pacote;
    import java.util.*;
    public class Alvo {
        public void metodo() {
            try {
            } catch (Exception e) {
            }
        }
    }
    """
)

FIXTURE_CONFORME = dedent(
    """\
    package com.exemplo.pacote;

    /**
     * Classe de exemplo em conformidade com o guardrail.
     */
    public class Alvo {

        private static final int LIMITE_PADRAO = 10;

        /**
         * Executa a operacao de exemplo.
         *
         * @return o resultado calculado
         */
        public int metodo() {
            return LIMITE_PADRAO;
        }
    }
    """
)


def _preparar_projeto(tmp_path: Path, fonte_java: str) -> Path:
    projeto = tmp_path / "projeto"
    pacote = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    pacote.mkdir(parents=True)
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")
    (pacote / "Alvo.java").write_text(fonte_java, encoding="utf-8")

    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    subprocess.run(
        [
            sys.executable, str(RENDER_SCRIPT),
            "--context", str(contexto_path),
            "--out", str(projeto / "checkstyle.xml"),
        ],
        check=True, capture_output=True, text=True,
    )
    return projeto


@requer_java_maven
def test_checkstyle_real_reprova_codigo_violando(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_VIOLANDO)
    resultado = maven_runner(projeto, "checkstyle:check")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr


@requer_java_maven
def test_checkstyle_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_CONFORME)
    resultado = maven_runner(projeto, "checkstyle:check")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
