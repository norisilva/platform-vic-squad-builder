---
id: SPEC-024
titulo: Mapa de fronteiras de todos os agentes da Fabrica e do Produto
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - docs/AGENT_BOUNDARIES.md (novo)
  - scripts/boundaries_lint.py (novo, opcional, implementado)
  - agent/squad-triagem.agent.md, agent/squad-entrevistador.agent.md (referencia adicionada)
  - agent/squad-montador.agent.md, agent/squad-cards.agent.md, agent/squad-reviewer-setup.agent.md, agent/squad-qa-setup.agent.md (ressalva "quando disponivel" removida)
  - tests/test_boundaries_lint.py (novo)
---

## Objetivo

Publicar o documento canonico `docs/AGENT_BOUNDARIES.md` com a tabela completa de fronteiras de cada agente da Fabrica e cada persona do Produto. Todo `agent.md` e todo `SKILL.md` deve referenciar este documento.

## Conteudo

O documento contem quatro tabelas:

### Agentes da Fabrica

| Agente | Pode ler | Pode escrever | Pode executar | Proibido |
|---|---|---|---|---|
| squad-triagem | Mensagem do humano | Nada | Nada | Editar arquivo. Executar comando. Assumir persona. |
| squad-entrevistador | prompts/nova-squad.md, resposta do humano | intake_form.tmp (temporario) | scripts/intake_parser.py | Gerar squad_config.json manualmente. Rodar pipeline. |
| squad-montador | squad_run.json, pipeline_report.json | Nada (delega ao script) | scripts/squad_builder.py | Gerar cards. Fazer sync. Sugerir proximos passos. |
| squad-cards | Squad instanciada, catalogos | Nada (delega ao script) | scripts/squad_cards_generator.py | Fazer sync. Instanciar squad. |
| squad-reviewer-setup | reviewer_context.json, skills guardrails-backend-* | Nada (delega aos renderers) | Renderers de guardrail | Tocar ledger. Tocar board. |
| squad-qa-setup | qa_context.json, skills guardrails-qa-* | Nada (delega aos renderers) | Renderers de guardrail QA | Tocar ledger. Tocar board. Ler src/. |

### Personas do Produto

(ver implementation_plan.md secao 6.2)

### Skills Orquestradoras

(ver implementation_plan.md secao 6.3)

### Invariantes Transversais

1. Agente isolado nunca escreve no ledger.
2. Nenhuma persona do produto roda na fabrica.
3. Comunicacao entre agentes da fabrica e exclusivamente por arquivo JSON em disco.
4. Comunicacao entre personas do produto e exclusivamente por linhas no ledger.
5. Board sync e utilitario, nao agente nem persona.
6. Todo agente e toda persona declara no seu .md a referencia ao mapa de fronteiras.

## Extensao Obrigatoria em Fases Futuras

Esta SPEC e fase 1, fecha antes de `squad-reviewer-setup` e
`squad-qa-setup` existirem. A tabela de Agentes da Fabrica acima so tem
as quatro linhas que ja existem nessa fase. [SPEC-014](SPEC-014-contrato-reviewer-setup.md)
e [SPEC-017](SPEC-017-agente-qa-setup.md) precisam, cada uma no seu
proprio criterio de saida, adicionar a linha correspondente a
`docs/AGENT_BOUNDARIES.md` quando o agente respectivo for criado, mesmo
padrao de colunas, pode ler, pode escrever, pode executar, proibido.
Documento publicado uma vez na fase 1 e nunca mais tocado ficaria
desatualizado assim que a fase 2 abrir, mesma classe de drift que
[SPEC-026](SPEC-026-drift-squad-operador.md) achou em
`.agents/rules/fabrica-vs-produto.md`.

## Validador Opcional

`scripts/boundaries_lint.py`:
- Percorre todos os `*.agent.md` e `SKILL.md` do repositorio.
- Verifica se cada um cita o `docs/AGENT_BOUNDARIES.md`.
- Reporta os arquivos sem referencia.

## Criterio de Saida

- `docs/AGENT_BOUNDARIES.md` publicado.
- Todo `agent.md` existente (squad-triagem, squad-entrevistador, squad-montador, squad-cards) contem referencia ao documento.
- `boundaries_lint.py` optional, implementado se o tempo permitir na fase.

## Resolucao

`docs/AGENT_BOUNDARIES.md` publicado com as quatro secoes. Achado
durante a implementacao, "Personas do Produto" e "Skills Orquestradoras"
apontavam pra `implementation_plan.md`, arquivo que nao existe em lugar
nenhum do repositorio, confirmado por busca completa antes de escrever
qualquer coisa. As duas tabelas foram escritas direto contra o conteudo
real de `template/.claude/skills/` e `template/.claude/agents/`, nao
contra esse documento fantasma, com nota explicita no topo do arquivo
publicado registrando essa correcao.

A secao "Extensao Obrigatoria em Fases Futuras", adicionada na sessao de
refinamento anterior, partiu de premissa que nao conferia com o proprio
texto desta SPEC, a tabela de Agentes da Fabrica ja tinha as seis linhas,
incluindo `squad-reviewer-setup` e `squad-qa-setup`, desde a primeira
versao, forward-looking mesmo sendo fase 1. Publicado como estava, as
seis linhas batem exatamente com os seis agentes reais hoje, nao foi
necessario voltar em SPEC-014 nem SPEC-017 pra adicionar nada.

Todos os seis `agent.md` da Fabrica citam o documento, os quatro que ja
tinham a referencia com a ressalva "quando disponivel" tiveram a
ressalva removida, `squad-triagem` e `squad-entrevistador`, que nunca
tinham a referencia, ganharam uma linha nova. `scripts/boundaries_lint.py`
implementado, opcional viabilizado pelo tempo disponivel na sessao,
reporta tambem os `SKILL.md` de produto sem referencia, 17 de 17 ainda
sem citar, retrofit deliberadamente fora do escopo desta SPEC, so o
relatorio existe. `tests/test_boundaries_lint.py`, 3 testes, confirmam
os seis obrigatorios citando o documento e a deteccao funcionando
contra arquivo sintetico com e sem a referencia.

## Depreciacao (2026-08-24)

A exigencia de citacao textual a `docs/AGENT_BOUNDARIES.md` nos seis
`agent.md` da Fabrica foi retirada. O documento continua publicado e
vale como doutrina de referencia para quem mantem o repositorio, mas
deixou de ser um passo que o proprio agente precisa executar em
runtime. A citacao vivia formatada como item 1 de uma lista numerada
de regras imperativas, "Fronteiras e Limites Arquiteturais", no mesmo
formato dos itens de comportamento obrigatorio ao lado dela, e um
agente de LLM passou a tratar essa linha de referencia passiva como um
passo a executar, abrindo o arquivo em runtime antes de seguir com a
tarefa real, entrevista ou instanciacao, vazando contexto interno da
doutrina de fronteiras pra dentro da conversa com o humano.

A garantia de fronteira entre agentes hoje vem das travas
deterministicas em codigo, Ledger e DOMINIOS.yaml, nao mais de texto em
prosa que um agente precisa ler e obedecer por conta propria.
`scripts/boundaries_lint.py` deixou de exigir a citacao nos seis
agentes obrigatorios, virou relatorio informativo puro, sempre retorna
0. `tests/test_boundaries_lint.py` teve o teste de exigencia removido,
mantendo so a deteccao de citacao como utilitario.
