---
name: verificar-qa
description: Pedido de verificacao da pratica de QA de uma squad a partir dos reports em .squad/qa/report
author: squad-agentic-builder
version: 1.0.0
---

# Verificar QA

Use para checar se a squad esta praticando QA de verdade, no modelo black box do template. Copie a frase abaixo, troque o marcador pelo caminho real e envie ao agente `squad-triagem`.

Frase de invocacao

```
Verifique a pratica de QA da squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD. A fonte da verdade sao os reports do agente de QA salvos em .squad/qa/report, instalada pelo template. Cheque quatro pontos. Existencia e recencia, ha reports na pasta e eles acompanham os ciclos registrados no ledger em .squad/management/LEDGER.jsonl, ciclo sem report e desvio. Aderencia ao metodo, os reports respeitam .squad/qa/METODO.md, o QA opera como caixa preta sem ler o diretorio de source, valida comportamento observavel contra a documentacao e os criterios de aceite das issues, report que cita implementacao interna e desvio. Automacao, os scripts de testes end to end, performance e caos estao armazenados em .squad/qa e sao referenciados pelos reports. Efeito pratico, cada falha apontada gerou correcao ou registro rastreavel no ledger, falha repetida em ciclos seguidos sem tratamento e desvio. Entregue um veredito por ponto, com evidencia de arquivo e linha, e a lista de correcoes propostas em ordem de impacto.
```
