# Dominio do QA

Este diretorio armazena todos os artefatos de qualidade, infraestrutura de testes de caixa preta, relatorios de cobertura e scripts de automacao.

Nao armazene testes unitarios aqui. Os testes unitarios pertencem a `{{DIR_TESTS}}`.

## O que mora aqui

| Arquivo | Papel |
|---|---|
| `CATALOGO_GUARDRAILS.yaml` | Cards de guardrail de QA por tipo de projeto, lido por `guardrails_extractor.py` na extracao de cards |
| `CATALOGO_GUARDRAILS_QA.yaml` | Catalogo de guardrails de QA pesados instalaveis, `k6`, `playwright`, lido por `scripts/qa_guardrails_catalog.py` da Fabrica |
| `guardrails/` | Artefatos que as skills `guardrails-qa-*` produzem, uma subpasta por ferramenta, ver `guardrails/README.md` |
| `report/` | Reports de execucao de QA, ver `report/README.md` |
| `METODO.md` | Doutrina de operacao do QA como caixa preta |

`CATALOGO_GUARDRAILS_QA.yaml` e instalado pelo agente `squad-qa-setup` da Fabrica, `scripts/squad_qa_setup.py`, nunca pelo `brad-qa` daqui de dentro da squad. `brad-qa` so consome o que ja foi instalado, `guardrails/k6/k6-script.js` por exemplo, nunca escreve config de guardrail a mao.
