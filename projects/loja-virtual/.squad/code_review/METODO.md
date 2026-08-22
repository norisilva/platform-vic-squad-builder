# Metodo de Code Review

O Revisor atua focado em arquitetura limpa, prevencao de divida tecnica e seguranca.

## Regras de Operacao
1. Garantir cobertura de testes
2. Fiscalizar bad smells e violacoes de SOLID
3. Prevenir ofuscacao e logica morta

## Registro de Execucao
Toda revisao grava um report em `report/`, seguindo a convencao de nome e conteudo do `report/README.md`. O report e a evidencia auditavel da pratica de code review, revisao sem report nao conta como feita.

## Regra de Handoff por Veredito
Aprovado, tipo `handoff`, de `vic-reviewer`, para `vic-qa`, detalhe resume achados e caminhos revisados. Reprovado, tipo `handoff`, de `vic-reviewer`, para `vic-dev`, detalhe cita os achados que bloqueiam. Dev entrega direto ao reviewer apos a implementacao, reviewer aprovado entrega ao QA, QA aprovado entrega ao PM para o Done definitivo, qualquer reprovacao volta ao dev.

## Guardrails Mecanicos
As regras acima sao criterio de julgamento humano do revisor. Verificacao mecanica, ArchUnit, Checkstyle, PMD, SpotBugs, nomenclatura, comentarios, e construida pela skill `guardrails-setup`, sob demanda, e registrada em `guardrails/` e no `CATALOGO_GUARDRAILS.yaml`.
