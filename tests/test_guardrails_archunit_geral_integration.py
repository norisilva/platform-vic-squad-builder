"""Verificacao real do guardrail ArchUnit Baseline Geral contra Maven de verdade.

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
    / "guardrails-backend-archunit-geral"
    / "scripts"
    / "render_archunit_geral.py"
)

BASE_PACKAGE = "com.exemplo.pacote"

POM = dedent(
    """\
    <project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion>
      <groupId>com.exemplo</groupId>
      <artifactId>archunit-geral-fixture</artifactId>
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
    "a/A.java": dedent(
        """\
        package com.exemplo.pacote.a;
        import com.exemplo.pacote.b.B;
        public class A { B b; }
        """
    ),
    "b/B.java": dedent(
        """\
        package com.exemplo.pacote.b;
        import com.exemplo.pacote.a.A;
        public class B { A a; }
        """
    ),
    "StringUtils.java": dedent(
        """\
        package com.exemplo.pacote;
        public class StringUtils {
            public String normalizar(String s) { return s.trim(); }
        }
        """
    ),
    "PedidoInvalido.java": dedent(
        """\
        package com.exemplo.pacote;
        public class PedidoInvalido extends RuntimeException {
        }
        """
    ),
    "IPedido.java": dedent(
        """\
        package com.exemplo.pacote;
        public interface IPedido {
        }
        """
    ),
}

FIXTURES_CONFORME = {
    "servico/Servico.java": dedent(
        """\
        package com.exemplo.pacote.servico;
        public class Servico {
            public void executar() { }
        }
        """
    ),
    "StringUtils.java": dedent(
        """\
        package com.exemplo.pacote;
        public final class StringUtils {
            private StringUtils() { }
            public static String normalizar(String s) { return s.trim(); }
        }
        """
    ),
    "PedidoInvalidoException.java": dedent(
        """\
        package com.exemplo.pacote;
        public class PedidoInvalidoException extends RuntimeException {
        }
        """
    ),
    "Pedido.java": dedent(
        """\
        package com.exemplo.pacote;
        public interface Pedido {
        }
        """
    ),
}


def _preparar_projeto(tmp_path: Path, arquivos: dict) -> Path:
    # projeto e a raiz do modulo, --module-root, o renderer calcula sozinho
    # o caminho dentro de src/test/java, nunca em .squad/.
    projeto = tmp_path / "projeto"
    pacote_main = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    projeto.mkdir(parents=True)
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")

    for caminho_relativo, conteudo in arquivos.items():
        destino = pacote_main / caminho_relativo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(conteudo, encoding="utf-8")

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
    caminho_gerado = projeto / "src" / "test" / "java" / "com" / "exemplo" / "pacote" / "ArquiteturaGeralTest.java"
    assert caminho_gerado.is_file(), "renderer nao escreveu em src/test/java do modulo"
    return projeto


@requer_java_maven
def test_archunit_geral_real_reprova_codigo_violando(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_VIOLANDO)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr
    saida = resultado.stdout + resultado.stderr
    assert "sem_ciclo_de_pacotes" in saida
    assert "classes_utilitarias_corretas" in saida
    assert "excecao_com_sufixo_correto" in saida
    assert "interface_sem_prefixo_i" in saida


@requer_java_maven
def test_archunit_geral_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_CONFORME)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
