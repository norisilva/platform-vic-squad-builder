---
name: guardrails-backend-checkstyle
description: Construtor de guardrails Checkstyle para estilo e convencao mecanica de codigo em backend java. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails Checkstyle

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend`.

## Regras construidas

1. `Checker` minimo proprio, escrito do zero, nao deriva de `google_checks.xml` nem `sun_checks.xml`, so os doze modulos listados abaixo.
2. `UnusedImports` e `RedundantImport` ativos, falha em qualquer import nao usado ou duplicado.
3. `ImportOrder` com tres grupos, `java`, `javax`, e um curinga cobrindo terceiros e pacote do projeto juntos, sem wildcard, `AvoidStarImport` ativo. O guardrail nao separa import de terceiro de import do proprio pacote do projeto dentro do grupo curinga.
4. `LineLength` maximo 120 caracteres, `MethodLength` maximo 60 linhas, `FileLength` maximo 500 linhas. Metodo ou arquivo acima disso falha o build.
5. `JavadocMethod` obrigatorio em todo metodo `public` de classe em pacote de API publica, dominio ou aplicacao. Nao exige javadoc em classe de teste nem em metodo `private`.
6. `MagicNumber` ativo fora de classe de teste e fora de constante nomeada, numero literal repetido no corpo do metodo falha.
7. `EmptyBlock` e `EmptyCatchBlock` ativos, bloco vazio sem comentario explicando a omissao falha.
8. Build configurado para falhar, nao so avisar, em qualquer violacao das regras acima, `severity="error"` no arquivo de configuracao.

## Artefatos

- Template em `templates/checkstyle.xml.tmpl`, renderer em `scripts/render_checkstyle.py`. O agente nunca escreve o `checkstyle.xml` a mao, sempre roda o renderer, contexto opcional, `max_line_length`, `max_method_length`, `max_file_length`, todos com default.
- Saida em `.squad/code_review/guardrails/`, na subpasta `checkstyle`, arquivo `checkstyle.xml`.
- Suppressions, se necessarias, em arquivo separado `checkstyle-suppressions.xml` na mesma pasta, cada supressao com justificativa em comentario.
- Entrada no catalogo sob `java_backend`, persona `vic-reviewer`, prioridade `P0`.
- Nivel basico por decisao, `guardrails-setup` nao oferece esta skill no catalogo padrao, so constroi se o usuario pedir explicitamente.

## Nomenclatura

As regras de nome, `MethodName`, `ClassTypeParameterName`, `ConstantName` e afins, sao configuradas aqui mecanicamente, mas a convencao que elas fiscalizam vem de `guardrails-backend-nomenclatura`. Rode aquela skill primeiro se a squad ainda nao tem a convencao definida, para nao inventar padrao de nome so no Checkstyle sem registro no catalogo.
