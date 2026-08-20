# Guardrails Construidos

Pasta destino dos artefatos que as skills `guardrails-backend-*` produzem, uma subpasta por ferramenta, criada sob demanda pelo agente `agente-brad-reviewer-guardrails` quando o usuario roda a skill `guardrails-setup`.

Esta pasta existe desde a instanciacao da squad, mas ficar vazia e normal, so ganha conteudo quando alguma skill de guardrail e efetivamente executada. A existencia da pasta nao implica que algum guardrail ja foi construido, quem responde isso e o `.squad/code_review/CATALOGO_GUARDRAILS.yaml`.

## Nem todo guardrail mora aqui

So config ou script que o build referencia de fora, checkstyle, pmd, spotbugs, comentarios, e a metade checkstyle-naming da nomenclatura. Essas ficam aqui, o build aponta pra ca via `configLocation` ou similar, ou o script e chamado com `--src`.

As classes de teste ArchUnit, java, geral, springboot, e a metade ArchUnit da nomenclatura, NAO ficam aqui. Maven e Gradle so descobrem e rodam teste que estiver dentro do proprio modulo da aplicacao, em `src/test/java/<pacote>/`, entao esse artefato e escrito la, nunca nesta pasta. O `CATALOGO_GUARDRAILS.yaml` e o report da execucao registram o caminho real onde cada classe foi escrita, squad com mais de um microservico pode ter mais de uma classe, uma por modulo.
