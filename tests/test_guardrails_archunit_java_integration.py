"""Verificacao real do guardrail ArchUnit Java 25+ contra JUnit5 e Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py. Prova que
o teste ArchUnit gerado reprova codigo violando as quatro regras e nao
acusa falso positivo em codigo conforme, incluindo a propria classe de
teste, que fica no mesmo pacote base e precisa ser excluida do escopo
analisado, DoNotIncludeTests, achado real durante o desenvolvimento.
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
    / "guardrails-backend-archunit-java"
    / "scripts"
    / "render_archunit_java.py"
)

BASE_PACKAGE = "com.exemplo.pacote"

POM = dedent(
    f"""\
    <project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion>
      <groupId>com.exemplo</groupId>
      <artifactId>archunit-fixture</artifactId>
      <version>1.0.0</version>
      <packaging>jar</packaging>
      <properties>
        <maven.compiler.release>21</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
      </properties>
      <dependencies>
        <dependency>
          <groupId>org.junit.jupiter</groupId>
          <artifactId>junit-jupiter</artifactId>
          <version>5.11.0</version>
          <scope>test</scope>
        </dependency>
        <dependency>
          <groupId>com.tngtech.archunit</groupId>
          <artifactId>archunit-junit5-api</artifactId>
          <version>1.3.0</version>
          <scope>test</scope>
        </dependency>
        <dependency>
          <groupId>com.tngtech.archunit</groupId>
          <artifactId>archunit-junit5-engine</artifactId>
          <version>1.3.0</version>
          <scope>test</scope>
        </dependency>
      </dependencies>
      <build>
        <plugins>
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-surefire-plugin</artifactId>
            <version>3.5.2</version>
          </plugin>
        </plugins>
      </build>
    </project>
    """
)

FIXTURE_VIOLANDO = dedent(
    """\
    package com.exemplo.pacote;

    import java.util.Date;

    public class Alvo {
        public static int contador = 0;
        private Date criadoEm;

        public void iniciar() {
            new Thread(() -> {}).start();
        }

        public void falhar() {
            System.exit(2);
        }
    }
    """
)

FIXTURE_CONFORME = dedent(
    """\
    package com.exemplo.pacote;

    import java.time.Instant;

    public class Alvo {
        public static final int LIMITE = 10;
        private Instant criadoEm;

        public void iniciar() {
            Runnable tarefa = () -> {};
            tarefa.run();
        }
    }
    """
)


def _preparar_projeto(tmp_path: Path, fonte_java: str) -> Path:
    # projeto e a raiz do modulo, onde fica o pom.xml, exatamente o que
    # --module-root espera, o renderer calcula sozinho o caminho dentro de
    # src/test/java, nunca em .squad/.
    projeto = tmp_path / "projeto"
    pacote_main = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    pacote_main.mkdir(parents=True)
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")
    (pacote_main / "Alvo.java").write_text(fonte_java, encoding="utf-8")

    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"base_package": "' + BASE_PACKAGE + '"}', encoding="utf-8")
    resultado = subprocess.run(
        [
            sys.executable, str(RENDER_SCRIPT),
            "--context", str(contexto_path),
            "--module-root", str(projeto),
        ],
        capture_output=True, text=True,
    )
    assert resultado.returncode == 0, resultado.stderr
    caminho_gerado = projeto / "src" / "test" / "java" / "com" / "exemplo" / "pacote" / "Java25ConventionsTest.java"
    assert caminho_gerado.is_file(), "renderer nao escreveu em src/test/java do modulo"
    return projeto


@requer_java_maven
def test_archunit_java_real_reprova_codigo_violando(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_VIOLANDO)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr
    saida = resultado.stdout + resultado.stderr
    # as quatro regras precisam ter disparado, nao so uma
    assert "sem_api_legada" in saida
    assert "sem_thread_direta" in saida
    assert "sem_campo_estatico_mutavel" in saida
    assert "system_exit_so_no_main" in saida


@requer_java_maven
def test_archunit_java_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_CONFORME)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
