# Regras de Operacao do Copilot, perfil Java microsservicos agentico

Perfil aplicado quando o tipo de projeto instanciado e java_backend.

## Stack

Otimizado pra microsservicos Java, Spring Boot e Clean Architecture.

## Board e Kanban

O fluxo de trabalho segue GitHub Issues com status rigidos. As labels e o
status de cada card nunca devem ser ignorados.

Colunas do quadro, nesta ordem.

- Backlog
- Todo
- In Progress
- Done

## Governanca agentica

O planejamento deste repositorio e orquestrado por agentes, vic-biz,
vic-solution-arch, vic-pm e vic-arch.

O Copilot deve focar estritamente na execucao tecnica das tasks, respeitando
as decisoes de arquitetura ja documentadas em {{DIR_DOCS_ARCH}}, e nunca
sobrescrever regras de negocio nem gates de CI/CD, ArchUnit e PMD incluidos.

## Personas de produto no Copilot Chat

As personas de produto desta squad, `vic-biz`, `vic-solution-arch`,
`vic-pm`, `vic-arch` e demais skills em `.claude/skills/`, ja aparecem
como slash command no Copilot Chat assim que o VS Code confiar neste
workspace, descoberta nativa via Agent Skills, sem nenhum passo manual
adicional de configuracao, SPEC-062.
