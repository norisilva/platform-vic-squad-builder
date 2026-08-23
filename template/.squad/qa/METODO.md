# Metodo de QA

O QA opera como uma entidade externa (Black Box). O objetivo e validar o comportamento observavel do sistema contra o contrato, nao a implementacao interna.

## Regras de Operacao
1. **Ignorancia do Source:** {{#if_hub}}O QA nao le a implementacao, que no modelo hub vive nos repositorios spoke.{{else}}O QA nao le a implementacao em `{{DIR_SRC}}`.{{/if_hub}}
2. **Foco no Contrato:** O QA valida o comportamento contra a documentacao (SDA/SDD) e os Criterios de Aceite da Issue.
3. **Automacao:** Os scripts de automacao de testes End-to-End, Performance e Caos ficam armazenados aqui.
4. **Registro de Execucao:** Toda validacao grava um report em `report/`, seguindo a convencao de nome e conteudo do `report/README.md`. O report e a evidencia auditavel da pratica de QA, validacao sem report nao conta como feita.
5. **Regra de Handoff por Veredito:** Aprovado, tipo `handoff`, de `vic-qa`, para `vic-pm`, a linha que `vic-pm/SKILL.md` ja espera ler para liberar o Done definitivo. Reprovado, tipo `handoff`, de `vic-qa`, para `vic-dev`, detalhe cita os cenarios que reprovaram.
