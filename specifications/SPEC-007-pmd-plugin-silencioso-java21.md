---
id: SPEC-007
titulo: maven-pmd-plugin na versao obvia resolve motor PMD 6 por padrao, que nao le bytecode Java 21+ e falha em silencio total, build passa sem nunca analisar nada
severidade: bloqueante
status: risco aceito, nao corrigido por decisao explicita do usuario
descoberto_em: 2026-08-18
arquivos_afetados:
  - tests/test_guardrails_pmd_integration.py (pom.xml de fixture, maven.compiler.release e versao do maven-pmd-plugin)
  - template/.claude/skills/guardrails-backend-pmd/SKILL.md (nenhuma versao minima de plugin documentada em lugar nenhum)
---

## Sintoma

Achado ao revisar um teste de integracao real que o usuario adicionou
por conta propria pro guardrail PMD, fora do fluxo de trabalho deste
agente, mesmo padrao dos testes reais de Checkstyle, ArchUnit e
SpotBugs ja existentes.

`maven-pmd-plugin:3.21.2`, a versao que o pom.xml de fixture usava
originalmente, resolve **PMD 6.55.0** como motor de analise por
default. PMD 6.55.0 usa uma versao antiga da biblioteca ASM que nao
consegue ler bytecode Java 21+.

Reproduzido de verdade, fora do repositorio, projeto Maven minimo com
`maven.compiler.release=21`, plugin `3.21.2`, `mvn compile pmd:check`.

```
Caused by: java.lang.IllegalArgumentException: Unsupported class file major version 65
    at org.objectweb.asm.ClassReader.<init> (ClassReader.java:199)
    ...
[WARNING] There are 1 PMD processing errors:
[WARNING] ...Alvo.java: PMDException: Error while processing ...Alvo.java
[INFO] BUILD SUCCESS
```

O `maven-pmd-plugin` trata falha de processamento por arquivo como
`WARNING`, nunca como falha de build. PMD nunca analisa o arquivo,
zero violacoes sao encontradas porque zero analise aconteceu, `pmd:check`
reporta sucesso. O guardrail inteiro fica mudo, sem avisar ninguem.

Confirmado o fix real, subir `maven-pmd-plugin` pra **3.26.0**, que
resolve **PMD 7.7.0**, com o mesmo projeto minimo, `mvn compile pmd:check`
corretamente encontrou 27 violacoes reais, `CyclomaticComplexity`,
`NPathComplexity` entre elas, e `BUILD FAILURE` de verdade. Testado
tambem o caminho ingenuo de so adicionar `pmd-java`/`pmd-core` 7.5.0
como `<dependencies>` do plugin sem trocar a versao do plugin em si,
isso quebra com `RuleSetLoadException`, a API de carregar ruleset mudou
entre PMD 6 e PMD 7, plugin 3.21.2 nao fala essa API nova. Subir a
versao do plugin e o unico caminho que funciona.

`guardrails-backend-pmd/SKILL.md` nunca menciona versao minima de
`maven-pmd-plugin` em lugar nenhum, apesar do proprio arquivo, secao
Artefatos, ja documentar que `NcssCount` substitui regras removidas no
PMD 7, ou seja, a doutrina ja assume PMD 7 mas nunca instrui como
garantir que o motor real seja PMD 7 e nao o PMD 6 que o plugin traz
por padrao.

## Decisao do usuario

Perguntado diretamente se corrigia pela raiz, `maven.compiler.release`
de volta pra 21 mais fixar o plugin em 3.26.0, ou mantinha o fixture de
teste como estava, `maven.compiler.release=17` mais plugin `3.21.2`. O
usuario escolheu explicitamente manter como estava.

Efeito pratico dessa escolha, documentado aqui pra nao se perder.
`maven.compiler.release=17` evita o crash da ASM, PMD 6.55.0 consegue
ler bytecode Java 17 sem excecao, entao os dois testes de
`tests/test_guardrails_pmd_integration.py` passam de verdade, real
analise acontece, nenhum silencio. Mas isso verifica um alvo, Java 17,
diferente do que toda a documentacao desta squad promete pro guardrail
PMD, `guardrails-backend-pmd/SKILL.md` diz "Escopo `java_backend`" sem
qualificar versao ali, mas as skills irmas do mesmo pacote,
`guardrails-backend-archunit-java` por exemplo, sao explicitas, "Java
25+". Qualquer squad real que integrar o guardrail PMD num projeto que
de fato compila pra Java 21 ou 25, o cenario que este pacote de
guardrails inteiro foi desenhado pra cobrir, ainda vai bater no mesmo
silencio total encontrado aqui, sem nenhum aviso.

## Causa raiz

`maven-pmd-plugin` so ganhou suporte real a PMD 7 a partir de uma
versao mais recente que 3.21.2, e a versao antiga nao falha de forma
ruidosa quando o motor bundlado nao consegue processar o bytecode, so
registra warning e segue. `guardrails-backend-pmd/SKILL.md` nunca
documentou a exigencia de versao minima de plugin pra quem for
integrar de verdade, brad-dev, entao nada impede a mesma armadilha se
repetir fora deste teste, em qualquer squad real.

## Comportamento esperado

Documentar em `guardrails-backend-pmd/SKILL.md` a versao minima
verificada de `maven-pmd-plugin`, 3.26.0 ou mais recente, necessaria
pra rodar PMD 7 de verdade contra bytecode Java 21+. O teste de
integracao real deveria verificar exatamente o cenario que a squad
promete, Java 21+, nao um alvo mais antigo que evita o bug em vez de
provar que ele foi corrigido.

## Plano de correcao, se e quando revisitado

1. `tests/test_guardrails_pmd_integration.py`, `maven.compiler.release`
   de volta pra `21`, plugin de volta pra `3.26.0` ou mais recente.
2. Adicionar uma linha em `guardrails-backend-pmd/SKILL.md`, secao
   Artefatos, documentando a versao minima exigida do
   `maven-pmd-plugin` pra quem for integrar no build real, `brad-dev`.
3. Considerar adicionar ao proprio `pmd-ruleset.xml.tmpl` ou ao
   `SKILL.md` uma nota de que builds antigos ou desatualizados do
   plugin falham em silencio, nao em erro ruidoso, entao vale conferir
   a saida do Maven manualmente na primeira integracao, nao so confiar
   no codigo de saida.

## Criterios de aceitacao, se e quando revisitado

- `tests/test_guardrails_pmd_integration.py` roda contra
  `maven.compiler.release=21` ou mais, mesmo cenario que
  `guardrails-backend-archunit-java` ja testa.
- Os dois testes passam sem `PMDException` nem `processing errors` na
  saida do Maven, guarda ja adicionada nesta sessao,
  `assert "PMDException" not in saida`.
- `guardrails-backend-pmd/SKILL.md` cita a versao minima de
  `maven-pmd-plugin` exigida.
