---
name: metricas-executivas
description: Pedido de relatorio executivo de progresso, riscos e divida tecnica a partir dos artefatos de gestao da squad
author: squad-agentic-builder
version: 1.0.0
---

# Metricas Executivas

Use para gerar a visao executiva de uma squad em operacao. Copie a frase abaixo, troque o marcador pelo caminho real e envie ao agente `squad-triagem`.

Frase de invocacao

```
Gere um relatorio executivo da squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD. Baseie cada numero em artefato real, o ledger em .squad/management/LEDGER.jsonl, o ROADMAP.md, o pipeline_report.json em .squad/management/ e o board configurado. Estruture em quatro blocos. Progresso das entregas frente ao roadmap. Pendencias e bloqueios ativos. Riscos com impacto e probabilidade. Divida tecnica registrada e seu custo de carregamento. Formate em Markdown com tabelas curtas e destaque alertas criticos de prazo e seguranca no topo. Nao invente valores, o que nao tiver fonte verificavel entra como sem dado.
```
