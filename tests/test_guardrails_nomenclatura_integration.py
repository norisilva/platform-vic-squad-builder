"""Verificacao real do guardrail de nomenclatura, parte ArchUnit, contra Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py.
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
    / "guardrails-backend-nomenclatura"
    / "scripts"
    / "render_nomenclatura.py"
)

BASE_PACKAGE = "com.exemplo.pacote"

POM = dedent(
    """\
    <project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion>
      <groupId>com.exemplo</groupId>
      <artifactId>nomenclatura-fixture</artifactId>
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

FIXTURES_VIOLANDO = {
    "Pedido.java": dedent(
        """\
        package com.exemplo.pacote;
        public class Pedido {
            public boolean valido() { return true; }
        }
        """
    ),
    "Manager.java": dedent(
        """\
        package com.exemplo.pacote;
        public class Manager {
        }
        """
    ),
}

FIXTURES_CONFORME = {
    "Pedido.java": dedent(
        """\
        package com.exemplo.pacote;
        public class Pedido {
            public boolean isValido() { return true; }
        }
        """
    ),
    "PedidoManager.java": dedent(
        """\
        package com.exemplo.pacote;
        public class PedidoManager {
        }
        """
    ),
}


def _preparar_projeto(tmp_path: Path, arquivos: dict) -> Path:
    # projeto e a raiz do modulo, --module-root, o renderer calcula sozinho
    # o caminho da classe Java dentro de src/test/java, o checkstyle-naming.xml
    # vai para --out-dir, fora do modulo, dentro do que seria .squad/.
    projeto = tmp_path / "projeto"
    pacote_main = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    pacote_main.mkdir(parents=True)
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")

    for nome_arquivo, conteudo in arquivos.items():
        (pacote_main / nome_arquivo).write_text(conteudo, encoding="utf-8")

    out_dir = tmp_path / "saida-squad"
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text('{"base_package": "' + BASE_PACKAGE + '"}', encoding="utf-8")
    resultado = subprocess.run(
        [
            sys.executable, str(RENDER_SCRIPT),
            "--context", str(contexto_path),
            "--module-root", str(projeto),
            "--out-dir", str(out_dir),
        ],
        capture_output=True, text=True,
    )
    assert resultado.returncode == 0, resultado.stderr
    caminho_gerado = projeto / "src" / "test" / "java" / "com" / "exemplo" / "pacote" / "NomenclaturaTest.java"
    assert caminho_gerado.is_file(), "renderer nao escreveu em src/test/java do modulo"
    return projeto


@requer_java_maven
def test_nomenclatura_real_reprova_codigo_violando(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_VIOLANDO)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr
    saida = resultado.stdout + resultado.stderr
    assert "metodo_booleano_com_prefixo" in saida
    assert "sem_nome_generico_isolado" in saida


@requer_java_maven
def test_nomenclatura_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_CONFORME)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
