# Guardrails de QA Construidos

Pasta destino dos artefatos que as skills `guardrails-qa-*` produzem, uma subpasta por ferramenta, criada sob demanda pelo agente `squad-qa-setup` quando um guardrail de QA e efetivamente instalado.

Esta pasta existe desde a instanciacao da squad, mas ficar vazia e normal, so ganha conteudo quando algum guardrail de QA e efetivamente executado. A existencia da pasta nao implica que algum guardrail ja foi construido, quem responde isso e o `.squad/qa/CATALOGO_GUARDRAILS_QA.yaml`.

Hoje so `k6` produz artefato aqui, `guardrails/k6/k6-script.js`. `playwright` continua `catalogo_apenas` no catalogo, sem skill real ainda, SPEC-018 e SPEC-020.
