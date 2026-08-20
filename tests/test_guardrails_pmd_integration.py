"""Verificacao real do guardrail PMD contra o plugin Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py. Prova que
o guardrail gerado reprova codigo violando regras conforme o contrato do SKILL.md.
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
    / "guardrails-backend-pmd"
    / "scripts"
    / "render_pmd.py"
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
        <maven.compiler.release>17</maven.compiler.release>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
      </properties>
      <build>
        <plugins>
          <plugin>
            <groupId>org.apache.maven.plugins</groupId>
            <artifactId>maven-pmd-plugin</artifactId>
            <!-- 3.21.2 resolve PMD 6.55.0 por padrao, que nao le
                 bytecode Java 21+, falha por excecao arquivo a
                 arquivo e o goal check nao propaga isso como falha
                 de build, silencio total, achado real SPEC-007.
                 3.26.0 resolve PMD 7.7.0, verificado real. -->
            <version>3.21.2</version>
            <configuration>
              <rulesets>
                <ruleset>${project.basedir}/.squad/code_review/guardrails/pmd/pmd-ruleset.xml</ruleset>
              </rulesets>
              <printFailingErrors>true</printFailingErrors>
            </configuration>
            <executions>
              <execution>
                <goals>
                  <goal>check</goal>
                </goals>
              </execution>
            </executions>
          </plugin>
        </plugins>
      </build>
    </project>
    """
)

FIXTURE_VIOLANDO = dedent(
    """\
    package com.exemplo.pacote;
    public class Alvo {
        public void metodo(int a) {
            if(a>1){}
            if(a>2){}
            if(a>3){}
            if(a>4){}
            if(a>5){}
            if(a>6){}
            if(a>7){}
            if(a>8){}
            if(a>9){}
            if(a>10){}
            if(a>11){}
        }
    }
    """
)

FIXTURE_CONFORME = dedent(
    """\
    package com.exemplo.pacote;
    public class ClasseConforme {
        public int metodoValido(final int entrada) {
            return entrada + 1;
        }
    }
    """
)

def _preparar_projeto(tmp_path: Path, fonte_java: str) -> Path:
    projeto = tmp_path / "projeto"
    pacote = projeto / "src" / "main" / "java" / "com" / "exemplo" / "pacote"
    pacote.mkdir(parents=True)
    
    squad_dir = projeto / ".squad" / "code_review" / "guardrails" / "pmd"
    squad_dir.mkdir(parents=True)
    
    contexto_path = tmp_path / "contexto.json"
    contexto_path.write_text("{}", encoding="utf-8")
    
    saida_path = squad_dir / "pmd-ruleset.xml"
    subprocess.run(
        [
            sys.executable, str(RENDER_SCRIPT),
            "--context", str(contexto_path),
            "--out", str(saida_path),
        ],
        check=True, capture_output=True, text=True,
    )
    
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")
    nome_classe = "Alvo.java" if "class Alvo" in fonte_java else "ClasseConforme.java"
    (pacote / nome_classe).write_text(fonte_java, encoding="utf-8")
    
    (projeto / ".mvn").mkdir(exist_ok=True)
    
    return projeto

@requer_java_maven
def test_pmd_real_reprova_codigo_violando_regras(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_VIOLANDO)
    maven_runner(projeto, "compile")
    resultado = maven_runner(projeto, "pmd:check")
    saida = resultado.stdout + resultado.stderr
    assert resultado.returncode != 0, saida
    # SPEC-007, plugin resolvendo motor PMD velho demais pra ler
    # bytecode Java 21+ falha por arquivo com PMDException e nunca
    # propaga isso como falha de build, retorno 0 por engano. Reprovar
    # so pelo returncode nao basta, precisa confirmar que a analise
    # real aconteceu, nao que o processamento quebrou em silencio.
    assert "PMDException" not in saida, saida
    assert "processing errors" not in saida, saida

@requer_java_maven
def test_pmd_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURE_CONFORME)
    maven_runner(projeto, "compile")
    resultado = maven_runner(projeto, "pmd:check")
    saida = resultado.stdout + resultado.stderr
    assert resultado.returncode == 0, saida
    # mesma guarda do teste irmao, aprovar por processamento quebrado
    # em silencio nao e a mesma coisa que aprovar por codigo limpo
    assert "PMDException" not in saida, saida
    assert "processing errors" not in saida, saida
