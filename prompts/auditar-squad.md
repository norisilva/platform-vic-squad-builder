---
name: auditar-squad
description: Pedido de auditoria de squad existente contra os seis invariantes via skill squad-validation
author: squad-agentic-builder
version: 1.0.0
---

# Auditar Squad

Use para auditar uma squad ja instanciada. Copie a frase abaixo, troque o marcador pelo caminho real e envie ao agente `squad-triagem`, que roteia para a skill `squad-validation`.

Frase de invocacao

```
Audite a squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD usando a skill squad-validation. Rode as oito checagens mecanicas do script da skill, aplique o gabarito manual dos invariantes I1 a I6 e produza o relatorio no template da skill. Para cada desvio encontrado, cite a entrada correspondente no catalogo de desvios da skill squad-setup, explique a consequencia pratica e proponha a correcao.
```
