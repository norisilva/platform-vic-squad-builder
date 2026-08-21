---
name: diagnosticar-squad
description: Pedido de diagnostico de falha operacional via skill squad-troubleshoot
author: squad-agentic-builder
version: 1.0.0
---

# Diagnosticar Squad

Use quando uma squad em operacao apresenta falha. Copie a frase abaixo, troque os marcadores pelo caminho real e pelo sintoma observado e envie ao agente `squad-triagem`, que roteia para a skill `squad-troubleshoot`.

Frase de invocacao

```
Diagnostique a squad instalada em CAMINHO_ABSOLUTO_DA_SQUAD usando a skill squad-troubleshoot. O sintoma observado e DESCRICAO_DO_SINTOMA. Siga a arvore de decisao adequada da skill, seja consulta a camada global que nao funciona, colisao de escrita entre agentes ou regra que nao esta valendo. Identifique a causa raiz, entregue o plano de mitigacao em passos verificaveis e, se o ciclo ja tiver encerrado, preencha o post-mortem no template da skill.
```
