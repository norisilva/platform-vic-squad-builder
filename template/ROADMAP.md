# {{NOME_DO_PROJETO}} - Roadmap

O controle tatico (issues e board) e feito exclusivamente no sistema de tickets padrao do time (ex: Jira, GitHub Issues).
O controle estrategico (Epicos e Features) e mantido neste documento.

Board configurado para esta squad, `{{BOARD}}`, ver `metadata.board` em
`.squad/management/DOMINIOS.yaml`. Quando `github`, consulte o estado
das issues abertas com `gh issue list -R {{GITHUB_REPO_SLUG}} --state open`.
Quando `jira`, a credencial do Jira nunca entra na sessao de IA, por
desenho, pergunte ao time o estado atual do board configurado na
organizacao. Quando `none`, nao ha board remoto, use este arquivo como
unica fonte tatica.

## Ciclo Obrigatorio por Feature

Toda Feature segue o seguinte ciclo de Issues antes e durante a implementacao:

1. **Discovery** -- Refinamento e ajustes de planejamento
2. **SDD/SDA** -- Elaboracao do documento de design e arquitetura de solucao
3. **Gherkin** -- Especificacao de cenarios em linguagem natural e executavel
4. **Implementacao** -- `N` issues de implementacao do comportamento
5. **Testes** -- Camada deterministica de testes funcionais e de performance
6. **Revisao** -- Atualizacao da documentacao SDD/SDA e validacao dos criterios de pronto

Nenhuma Issue de implementacao deve explicar o objetivo macro da Feature.
Ela deve responder apenas *"o que precisa ser feito para satisfazer parte deste contrato"*.

O template oficial de especificacao de Feature pode ser referenciado nos manuais de operacao da squad.

---

## Parte 1: [[EPICO_OU_VERSAO_INICIAL]]

### Epic: Fase 1 -- [[NOME_DO_EPICO]] (Em Andamento)

- **Feature**: [[NOME_DA_FEATURE_1]] -- [[RESUMO_DO_OBJETIVO]]
- **Feature**: [[NOME_DA_FEATURE_2]] -- [[RESUMO_DO_OBJETIVO]]
