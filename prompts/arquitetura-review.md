---
name: arquitetura-review
description: Pedido de revisao do desenho de uma squad, dominios, advisors e convivencia com a camada global
author: squad-agentic-builder
version: 1.0.0
---

# Arquitetura Review

Use para revisar o desenho de uma squad alem da auditoria mecanica. Copie a frase abaixo, troque o marcador pelo caminho real e envie ao agente `squad-triagem`.

Frase de invocacao

```
Revise a arquitetura da squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD. Avalie o mapa de dominios em .squad/management/DOMINIOS.yaml quanto a sobreposicoes e lacunas de responsabilidade entre agentes. Avalie o registro de advisors quanto a justificativa de cada especialista global incluido e a ausencia de contradicoes. Avalie o ledger em .squad/management/LEDGER.jsonl quanto a rastreabilidade das decisoes. Aponte acoplamentos indevidos entre agentes da squad e a camada global, confronte cada achado com os seis invariantes do modelo de convivencia e proponha evolucoes indicando custo e beneficio de cada uma. Nao proponha mudanca que viole invariante.
```
