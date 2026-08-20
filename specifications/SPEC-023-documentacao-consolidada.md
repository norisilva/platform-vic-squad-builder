---
id: SPEC-023
titulo: Documentacao arquitetural consolidada
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 4
arquivos_afetados:
  - README.md (atualizacao de arquitetura)
  - docs/ARCHITECTURE.md (novo)
---

## Objetivo

Consolidar a documentacao arquitetural do ecossistema, atualizando o README com a nova topologia de 6 agentes e criando um documento canonico `docs/ARCHITECTURE.md` com diagrama mermaid e descricao das invariantes.

## Conteudo de docs/ARCHITECTURE.md

1. Diagrama mermaid da topologia completa (Fabrica + Produto).
2. Tabela de agentes da Fabrica com entradas, saidas e scripts delegados.
3. Tabela de personas do Produto com dominios exclusivos e proibicoes.
4. Secao de invariantes transversais (os 6 invariantes definidos no mapa de fronteiras).
5. Secao de protocolo de comunicacao (artefatos em disco vs linhas no ledger).

## Diagrama Mermaid (rascunho)

```mermaid
graph TD
    subgraph Fabrica["Camada Fabrica (agent/ + scripts/)"]
        T[squad-triagem] --> E[squad-entrevistador]
        T --> M[squad-montador]
        T --> C[squad-cards]
        T --> RS[squad-reviewer-setup]
        T --> QS[squad-qa-setup]
        E --> |squad_config.json + squad_run.json| M
        M --> |squad instanciada| C
        RS --> |reviewer_report.json| T
        QS --> |qa_report.json| T
    end
    subgraph Produto["Camada Produto (template/.claude/skills/)"]
        PM[brad-pm] --> ARCH[brad-arch]
        ARCH --> DEV[brad-dev]
        DEV --> REV[brad-reviewer]
        DEV --> QA[brad-qa]
    end
    Fabrica --> |instanciacao| Produto
```

## Criterio de Saida

- `docs/ARCHITECTURE.md` criado e revisado.
- `README.md` secao de arquitetura atualizada para refletir os 6 agentes da Fabrica.
- Diagrama mermaid renderiza sem erro no GitHub.

## Resolucao

`docs/ARCHITECTURE.md` criado com as cinco secoes pedidas, topologia com
o diagrama mermaid do rascunho original desta SPEC, ja batendo exatamente
com os seis agentes reais entregues nesta sessao, sem precisar ajustar
nome nenhum. Tabelas de agentes da Fabrica e personas do Produto
resumidas aqui, com link pra `docs/AGENT_BOUNDARIES.md` pro detalhe
completo de pode ler/escrever/executar/proibido, decisao deliberada de
nao duplicar a tabela inteira em dois arquivos, evita os dois saindo do
sincronismo depois de uma proxima mudanca em um so.

`README.md` secao Arquitetura atualizada, as seis linhas de agente,
`squad-reviewer-setup` e `squad-qa-setup` que faltavam desde a
implementacao de SPEC-013, mais o paragrafo do miolo corrigido pra
descrever `squad_builder.py` e `squad_cards_generator.py` como os
scripts reais, `squad_pipeline.py` explicitamente chamado de wrapper de
retrocompatibilidade em vez de "a pipeline".

Diagrama mermaid nao foi renderizado contra o GitHub de verdade, esta
sessao nao tem acesso a isso, mas a sintaxe segue o mesmo padrao de
`graph TD` com subgraphs e arestas rotuladas que o proprio rascunho da
SPEC ja usava, sem elemento novo nao testado.
