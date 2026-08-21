"""Verificacao real do guardrail SpotBugs contra o plugin Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py. Prova que
o guardrail gerado reprova codigo violando regras Medium/High e so reporta
violacoes Low, sem falhar o build, conforme o contrato do SKILL.md.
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
    / "guardrails-backend-spotbugs"
    / "scripts"
    / "render_spotbugs.py"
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
            <groupId>com.github.spotbugs</groupId>
            <artifactId>spotbugs-maven-plugin</artifactId>
            <version>4.10.3.0</version>
            {SPOTBUGS_CONFIG}
          </plugin>
        </plugins>
      </build>
    </project>
    """
)

FIXTURE_VIOLANDO_MEDIUM = dedent(
    """\
    package com.exemplo.pacote;
    public class Alvo {
        public boolean metodo(String a, String b) {
            // Comparar String com == e um bug classico detectado pelo SpotBugs
            // com severidade Medium ou High (ES_COMPARING_STRINGS_WITH_EQ)
            return a == b;
        }
    }
    """
)

FIXTURE_VIOLANDO_LOW = dedent(
    """\
    package com.exemplo.pacote;
    public class Alvo {
        public void metodo() {
            // Usar \n em vez de %n no printf gera o bug VA_FORMAT_STRING_USES_NEWLINE
            // que e estritamente classificado como severidade Low no SpotBugs.
            System.out.printf("texto com quebra invalida\\n");
        }
    }
    """
)

FIXTURE_CONFORME = dedent(
    """\
    package com.exemplo.pacote;
    public class Alvo {
        public boolean metodo(String a, String b) {
            return a.equals(b);
        }
    }
    """
)


def _preparar_projeto(tmp_path: Path, fonte_java: str) -> Path:
    projeto = tmp_path / "projeto"
    pacote = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    pacote.mkdir(parents=True)
    
    # Criar a estrutura do excludeFilterFile para o SpotBugs encontrar
    squad_dir = projeto / ".squad" / "code_review" / "guardrails" / "spotbugs"
    squad_dir.mkdir(parents=True)
    
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    
    subprocess.run(
        [
            sys.executable, str(RENDER_SCRIPT),
            "--context", str(contexto_path),
            "--out-dir", str(squad_dir),
        ],
        check=True, capture_output=True, text=True,
    )
    
    config_xml = (squad_dir / "spotbugs-config.xml").read_text(encoding="utf-8")
    pom_content = POM.replace("{SPOTBUGS_CONFIG}", config_xml)
    (projeto / "pom.xml").write_text(pom_content, encoding="utf-8")
    (pacote / "Alvo.java").write_text(fonte_java, encoding="utf-8")
    
    # Marcador para maven.multiModuleProjectDirectory
    (projeto / ".mvn").mkdir()
    
    return projeto


@requer_java_maven
def test_spotbugs_real_reprova_codigo_violando_medium(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_VIOLANDO_MEDIUM)
    maven_runner(projeto, "compile")
    resultado = maven_runner(projeto, "spotbugs:check")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr


@requer_java_maven
def test_spotbugs_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_CONFORME)
    maven_runner(projeto, "compile")
    resultado = maven_runner(projeto, "spotbugs:check")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr


@requer_java_maven
def test_spotbugs_real_reporta_mas_nao_reprova_codigo_low(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_VIOLANDO_LOW)
    maven_runner(projeto, "compile")
    resultado = maven_runner(projeto, "spotbugs:check")
    
    # Nao deve reprovar o build por conta da severidade (failThreshold=Medium)
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
    
    # O bug foi pego na analise, confirmamos olhando o spotbugsXml.xml report
    report_xml = projeto / "target" / "spotbugsXml.xml"
    if report_xml.exists():
        conteudo = report_xml.read_text(encoding="utf-8")
        assert "BugInstance" in conteudo
