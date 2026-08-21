"""Verificacao real do guardrail ArchUnit Spring Boot 4+ contra Maven de verdade.

Roda so quando o ambiente tem JDK e Maven, ver tests/conftest.py. As
anotacoes Spring sao simuladas por stubs com o mesmo nome totalmente
qualificado das reais, ArchUnit checa anotacao por nome, nao por
identidade de classe, entao o stub prova o mecanismo sem precisar baixar
o Spring Boot inteiro so para o teste do renderer.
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
    / "guardrails-backend-archunit-springboot"
    / "scripts"
    / "render_archunit_springboot.py"
)

BASE_PACKAGE = "com.exemplo.pacote"

POM = dedent(
    """\
    <project xmlns="http://maven.apache.org/POM/4.0.0">
      <modelVersion>4.0.0</modelVersion>
      <groupId>com.exemplo</groupId>
      <artifactId>archunit-springboot-fixture</artifactId>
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

# Stubs com o FQN real do Spring, ArchUnit casa anotacao por nome, nao por
# identidade de classe carregada, entao o stub e suficiente para provar o
# mecanismo do guardrail sem depender do Spring Boot real.
STUBS_SPRING = {
    "org/springframework/beans/factory/annotation/Autowired.java": dedent(
        """\
        package org.springframework.beans.factory.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target({ElementType.FIELD, ElementType.CONSTRUCTOR, ElementType.METHOD})
        public @interface Autowired {
        }
        """
    ),
    "org/springframework/web/bind/annotation/RestController.java": dedent(
        """\
        package org.springframework.web.bind.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.TYPE)
        public @interface RestController {
        }
        """
    ),
    "org/springframework/web/bind/annotation/GetMapping.java": dedent(
        """\
        package org.springframework.web.bind.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.METHOD)
        public @interface GetMapping {
        }
        """
    ),
    "org/springframework/web/bind/annotation/PostMapping.java": dedent(
        """\
        package org.springframework.web.bind.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.METHOD)
        public @interface PostMapping {
        }
        """
    ),
    "org/springframework/web/bind/annotation/PutMapping.java": dedent(
        """\
        package org.springframework.web.bind.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.METHOD)
        public @interface PutMapping {
        }
        """
    ),
    "org/springframework/web/bind/annotation/DeleteMapping.java": dedent(
        """\
        package org.springframework.web.bind.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.METHOD)
        public @interface DeleteMapping {
        }
        """
    ),
    "org/springframework/context/annotation/Configuration.java": dedent(
        """\
        package org.springframework.context.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.TYPE)
        public @interface Configuration {
        }
        """
    ),
    "org/springframework/context/annotation/Bean.java": dedent(
        """\
        package org.springframework.context.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target(ElementType.METHOD)
        public @interface Bean {
        }
        """
    ),
    "org/springframework/transaction/annotation/Transactional.java": dedent(
        """\
        package org.springframework.transaction.annotation;
        import java.lang.annotation.*;
        @Retention(RetentionPolicy.RUNTIME)
        @Target({ElementType.TYPE, ElementType.METHOD})
        public @interface Transactional {
        }
        """
    ),
    "org/springframework/context/ApplicationContext.java": dedent(
        """\
        package org.springframework.context;
        public interface ApplicationContext {
            Object getBean(String name);
        }
        """
    ),
}

FIXTURES_VIOLANDO = {
    "com/exemplo/pacote/ServicoComFieldInjection.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.beans.factory.annotation.Autowired;
        public class ServicoComFieldInjection {
            @Autowired
            private Object dependencia;
        }
        """
    ),
    "com/exemplo/pacote/PedidoController.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.web.bind.annotation.GetMapping;
        import org.springframework.web.bind.annotation.RestController;
        @RestController
        public class PedidoController {
            @GetMapping
            public Object buscar() { return null; }
        }
        """
    ),
    "com/exemplo/pacote/AppConfig.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.context.annotation.Configuration;
        @Configuration
        public class AppConfig {
            public void logicaDeNegocio() { }
        }
        """
    ),
    "com/exemplo/pacote/PedidoRepository.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.transaction.annotation.Transactional;
        @Transactional
        public class PedidoRepository {
        }
        """
    ),
    "com/exemplo/pacote/ServicoComLocator.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.context.ApplicationContext;
        public class ServicoComLocator {
            public void usar(ApplicationContext ctx) {
                ctx.getBean("outroServico");
            }
        }
        """
    ),
}

FIXTURES_CONFORME = {
    "com/exemplo/pacote/web/PedidoController.java": dedent(
        """\
        package com.exemplo.pacote.web;
        import org.springframework.web.bind.annotation.GetMapping;
        import org.springframework.web.bind.annotation.RestController;
        @RestController
        public class PedidoController {
            @GetMapping
            public String buscar() { return "ok"; }
        }
        """
    ),
    "com/exemplo/pacote/AppConfig.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.context.annotation.Bean;
        import org.springframework.context.annotation.Configuration;
        @Configuration
        public class AppConfig {
            @Bean
            public String algumBean() { return montarValor(); }
            private String montarValor() { return "ok"; }
        }
        """
    ),
    "com/exemplo/pacote/PedidoService.java": dedent(
        """\
        package com.exemplo.pacote;
        import org.springframework.transaction.annotation.Transactional;
        @Transactional
        public class PedidoService {
        }
        """
    ),
    "com/exemplo/pacote/config/Bootstrap.java": dedent(
        """\
        package com.exemplo.pacote.config;
        import org.springframework.context.ApplicationContext;
        public class Bootstrap {
            public void iniciar(ApplicationContext ctx) {
                ctx.getBean("pedidoService");
            }
        }
        """
    ),
}


def _preparar_projeto(tmp_path: Path, fixtures: dict) -> Path:
    # projeto e a raiz do modulo, --module-root, o renderer calcula sozinho
    # o caminho dentro de src/test/java, nunca em .squad/.
    projeto = tmp_path / "projeto"
    raiz_main = projeto / "src" / "main" / "java"
    projeto.mkdir(parents=True)
    (projeto / "pom.xml").write_text(POM, encoding="utf-8")

    for caminho_relativo, conteudo in {**STUBS_SPRING, **fixtures}.items():
        destino = raiz_main / caminho_relativo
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
    caminho_gerado = projeto / "src" / "test" / "java" / "com" / "exemplo" / "pacote" / "SpringBootConventionsTest.java"
    assert caminho_gerado.is_file(), "renderer nao escreveu em src/test/java do modulo"
    return projeto


@requer_java_maven
def test_archunit_springboot_real_reprova_codigo_violando(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_VIOLANDO)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode != 0, resultado.stdout + resultado.stderr
    saida = resultado.stdout + resultado.stderr
    assert "injecao_por_construtor" in saida
    assert "controller_rest_so_no_pacote_web" in saida
    assert "endpoint_retorna_tipo_explicito" in saida
    assert "sem_service_locator" in saida
    assert "configuracao_isolada" in saida
    assert "transacional_so_em_service" in saida


@requer_java_maven
def test_archunit_springboot_real_aprova_codigo_conforme(tmp_path, maven_runner):
    projeto = _preparar_projeto(tmp_path, FIXTURES_CONFORME)
    resultado = maven_runner(projeto, "test")
    assert resultado.returncode == 0, resultado.stdout + resultado.stderr
