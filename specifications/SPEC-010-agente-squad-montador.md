---
id: SPEC-010
titulo: Agente squad-montador, definicao e limites
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
arquivos_afetados:
  - agent/squad-montador.agent.md
  - prompts/montar-squad.md
---

## Objetivo

Definir o agente `squad-montador`, primeiro agente fruto da decomposicao do `squad-operador` estabelecida na Fase 1. A responsabilidade exclusiva deste agente e comandar a construcao estrutural e deterministica da squad no disco a partir da configuracao da entrevista.

## Justificativa

O antigo `squad-operador` violava os principios de responsabilidade unica, acumulando construcao fisica da squad, geracao logica de cards, comunicacao com APIs de board e sugestoes pos-pipeline. Com a escalabilidade da Fabrica, este modelo quebrou. 

## Limites e Fronteiras (Contrato Arquitetural)

- **Entrada Oculta (Artefatos)**: `squad_run.json`
- **Ferramenta Oculta (Script)**: `scripts/squad_builder.py` (script sera extraido do pipeline existente na SPEC-012).
- **Saida Oculta (Artefatos)**: O alvo (repositorio destino) instanciado com `.squad/` e `.git/hooks/`, e um arquivo `pipeline_report.json` com o status do build.
- **Proibicoes**:
  - Nao pode escrever codigo ou arquivos soltos a mao (delega tudo para o script).
  - Nao pode gerar cards de atividades (isso e trabalho do novo `squad-cards`).
  - Nao pode fazer sync de board (nenhuma chamada de rede).
  - Nao pode instruir o usuario com dicas de desenvolvimento (isso seria atuar como persona do produto).

## O Fluxo

1. O agente e invocado. Checa a pre-existencia de `squad_run.json` na raiz da Fabrica.
2. Nao existindo o arquivo, orienta o usuario a refazer a etapa de entrevista via `squad-entrevistador`.
3. Existindo, ele invoca `python scripts/squad_builder.py --run-file squad_run.json`.
4. Ele le o `pipeline_report.json` que o construtor produziu.
5. Ele finaliza apresentando um relatorio sucinto se o build falhou ou completou. Em caso de sucesso, orienta explicitamente o usuario a prosseguir na Fabrica invocando o agente `squad-cards`.
