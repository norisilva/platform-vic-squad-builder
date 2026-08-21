---
name: verificar-code-review
description: Pedido de verificacao da pratica de code review de uma squad a partir dos reports em .squad/code_review/report
author: squad-agentic-builder
version: 1.0.0
---

# Verificar Code Review

Use para checar se a squad esta praticando code review de verdade, e nao apenas declarando. Copie a frase abaixo, troque o marcador pelo caminho real e envie ao agente `squad-triagem`.

Frase de invocacao

```
Verifique a pratica de code review da squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD. A fonte da verdade sao os reports do agente revisor salvos em .squad/code_review/report, instalada pelo template. Cheque quatro pontos. Existencia e recencia, ha reports na pasta e eles acompanham os ciclos registrados no ledger em .squad/management/LEDGER.jsonl, ciclo sem report e desvio. Aderencia ao metodo, os reports cobrem o que .squad/code_review/METODO.md exige, cobertura de testes, bad smells e violacoes de SOLID, e logica morta ou ofuscada. Guardrails, os achados fiscalizam as regras do CATALOGO_GUARDRAILS.yaml correspondentes ao tipo do projeto. Efeito pratico, cada achado grave dos reports gerou correcao ou registro rastreavel no ledger, achado repetido em ciclos seguidos sem tratamento e desvio. Entregue um veredito por ponto, com evidencia de arquivo e linha, e a lista de correcoes propostas em ordem de impacto.
```
