---
id: SPEC-011
titulo: Agente squad-cards, definicao e contrato de saida
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - agent/squad-cards.agent.md
  - prompts/gerar-cards.md
  - agent/squad-consultor.agent.md (rota atualizada)
---

## Objetivo

Definir o agente `squad-cards`, responsavel exclusivo pela extracao dos guardrails dos catalogos e pela geracao dos cards iniciais de uma squad recem-instanciada. Este agente corresponde aos estagios `extract_reviewer`, `extract_qa` e `cards` que hoje existem misturados no `squad_pipeline.py` antigo.

## Justificativa

O antigo `squad-operador` misturava a construcao fisica da squad com a geracao logica de seus cards de trabalho inicial. Sao responsabilidades de naturezas distintas: a montagem e estrutural e deterministica; a geracao de cards e interpretativa e depende da leitura dos catalogos de guardrail. Separa-las permite que cada agente seja testado, invocado e evoluido de forma independente.

## Limites e Fronteiras (Contrato Arquitetural)

- **Pre-condicao**: a squad ja deve estar instanciada no disco (o `squad-montador` ja rodou com sucesso).
- **Entrada**: squad instanciada no disco, especificamente os catalogos `.squad/code_review/CATALOGO_GUARDRAILS.yaml` e equivalentes de QA.
- **Script delegado**: `scripts/squad_cards_generator.py` (a ser extraido do pipeline existente na SPEC-012).
- **Saida**: `cards_manifest.json` na raiz da Fabrica, com a lista de cards contextualizados (titulo, persona, prioridade, descricao).
- **Proibicoes**:
  - Nao pode instanciar a squad (isso e trabalho do `squad-montador`).
  - Nao pode fazer sync com Board diretamente (o humano aprova e o `board_sync.py` e chamado externamente).
  - Nao pode conhecer detalhes de stack especifica (e agnostico ao tipo de projeto).
- **Referencia de fronteiras**: `agent/squad-cards.agent.md` cita `docs/AGENT_BOUNDARIES.md` com a mesma ressalva quando disponivel que `squad-montador` ja usa, o mapa de fronteiras publicado por SPEC-024 ja reserva a linha `squad-cards` na tabela.

## O Fluxo

1. Confirma que a squad esta instanciada verificando a existencia de `.squad/code_review/CATALOGO_GUARDRAILS.yaml` no repositorio alvo declarado no `squad_run.json`.
2. Nao confirmada a estrutura, orienta o humano a rodar o `squad-montador` primeiro.
3. Confirmada, invoca `python scripts/squad_cards_generator.py --run-file squad_run.json`.
4. Le o `cards_manifest.json` produzido.
5. Apresenta ao humano a lista de cards gerados (titulo, persona, prioridade) para aprovacao.
6. Apos aprovacao, orienta o humano a rodar o `board_sync.py` com os parametros corretos para sincronizar os cards aprovados com o board.

## Resolucao

`agent/squad-cards.agent.md` criado espelhando o formato de
`agent/squad-montador.agent.md`, mesmo frontmatter generico pre
transformacao, `tools: ['execute', 'read']` e `infer: false`, mesma
estrutura de secoes, Fronteiras e Limites Arquiteturais seguido de
Protocolo. `prompts/gerar-cards.md` criado espelhando
`prompts/montar-squad.md`. `agent/squad-consultor.agent.md` linha 12
atualizada para citar `squad-cards` como proximo passo apos
`squad-montador`, que antes nao existia na rota do dispatcher.

Dependia de [SPEC-012](SPEC-012-decomposicao-pipeline.md) para
`scripts/squad_cards_generator.py` existir de verdade, ja corrigida.
Fluxo completo testado manualmente, `squad_builder.py` seguido de
`squad_cards_generator.py --run-file`, produz `cards_manifest.json` com
os cinco campos esperados, incluindo o `dominio` extra, e os testes
automatizados de `tests/test_squad_cards_generator.py` cobrem golden
run, via `--run-file`, e o caso de squad nao instanciada retornando
codigo 2 com a mensagem apontando para `squad-montador`.
