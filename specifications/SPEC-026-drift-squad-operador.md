---
id: SPEC-026
titulo: Referencias orfas a squad-operador e nome divergente do agente squad-cards
severidade: medio
status: corrigido
descoberto_em: 2026-08-19
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - .agents/rules/fabrica-vs-produto.md
  - README.md (ja corrigido via SPEC-013)
  - skills/squad-setup/SKILL.md
  - prompts/construir-guardrails.md
  - template/.claude/skills/guardrails-setup/SKILL.md (achado durante a implementacao, fora do escopo original)
  - evals/runner/driver.py (achado durante a implementacao, comentario)
---

## Objetivo

Eliminar referencias vivas a `squad-operador`, agente que nunca existiu
como arquivo `.agent.md` proprio no repositorio e que a propria
SPEC-011 ja chama de antigo, e corrigir o nome divergente do proximo
agente da cadeia de montagem em `.agents/rules/fabrica-vs-produto.md`.

## Sintoma

Busca por `agent/squad-operador.agent.md` no disco e no historico
inteiro do git, `git log --all --follow` e `git log --all
--diff-filter=A`, sem nenhum resultado. `squad-operador` nunca foi um
arquivo de agente de verdade, sempre foi `scripts/squad_pipeline.py`
chamado direto, descrito em prosa como se fosse um agente.

Com a decomposicao de SPEC-010, `squad-montador` assumiu o papel que a
documentacao atribuia a `squad-operador`. Dois dos tres agentes da
fabrica ja foram corrigidos, `agent/squad-consultor.agent.md` linha 12
e `agent/squad-entrevistador.agent.md` linha 43 ja citam
`squad-montador` corretamente. Quatro arquivos vivos, nao historicos,
ainda citam `squad-operador` como se fosse o fluxo atual

- `README.md` linha 13, `squad-operador roda a pipeline deterministica
  e reporta`
- `skills/squad-setup/SKILL.md` linhas 42 e 44, squad-operador descrito
  como quem roda a pipeline em modo dry e depois modo on
- `prompts/construir-guardrails.md` linha 8, `Use depois que a squad ja
  foi instanciada com sucesso pelo squad-operador`
- `.agents/rules/fabrica-vs-produto.md` linha 18, squad-operador listado
  como agente atual da fabrica na tabela canonica de separacao de
  camadas

Nenhum desses quatro arquivos aparece em `arquivos_afetados` de nenhuma
SPEC de 010 a 024. `README.md` e `skills/squad-setup/SKILL.md` aparecem
em SPEC-013, mas o escopo declarado la e a renomeacao de
`squad-consultor` para `squad-triagem`, sem nenhuma mencao a
`squad-operador`, entao a correcao dessas linhas nao esta garantida como
efeito colateral daquela SPEC.

Bonus no mesmo arquivo, `.agents/rules/fabrica-vs-produto.md` linha 21
chama o proximo agente planejado de `squad-cards-initializer`, enquanto
`agent/squad-montador.agent.md` linha 28 e `specifications/SPEC-011-agente-squad-cards.md`,
titulo e linha 9, chamam o mesmo conceito de `squad-cards`, sem o
sufixo. Nome divergente pro mesmo agente em dois documentos vivos.

## Causa raiz

`.agents/rules/fabrica-vs-produto.md` e a regra canonica de separacao
de camadas, mas nao foi tocada desde antes da decomposicao de SPEC-010.
README, a skill de setup e o prompt de guardrails sao pontos de entrada
igualmente ativos que tambem nao acompanharam a migracao.

## Plano de correcao

1. `README.md` linha 13, trocar a entrada `squad-operador` pela cadeia
   real, `squad-entrevistador` produz os artefatos, `squad-montador`
   monta a squad no disco.
2. `skills/squad-setup/SKILL.md` linhas 42 e 44, trocar `squad-operador`
   por `squad-montador`, e corrigir a descricao do comando emitido para
   refletir `python scripts/squad_builder.py --run-file squad_run.json`
   quando esse script existir, SPEC-012.
3. `prompts/construir-guardrails.md` linha 8, trocar `squad-operador`
   por `squad-montador`.
4. `.agents/rules/fabrica-vs-produto.md` linhas 15 a 21, atualizar a
   lista de agentes atuais da fabrica para `squad-consultor`,
   `squad-entrevistador`, `squad-montador`, e mover `squad-cards` da
   lista de planejados pra a lista correta assim que SPEC-011 fechar,
   corrigindo tambem o nome de `squad-cards-initializer` para
   `squad-cards` na linha 21.

## Criterio de Saida

- Nenhuma ocorrencia de `squad-operador` como agente atual em arquivo
  vivo do repositorio, so em specs historicas de Fase 1 que descrevem o
  estado anterior a decomposicao, onde a mencao e correta por contexto.
- `.agents/rules/fabrica-vs-produto.md` usa `squad-cards` em vez de
  `squad-cards-initializer`, consistente com SPEC-011 e com
  `agent/squad-montador.agent.md`.
- Grep por `squad-operador` fora de `specifications/` retorna vazio.

## Resolucao

`README.md` linha 13 ja tinha sido corrigida durante a implementacao de
[SPEC-013](SPEC-013-renomeacao-triagem.md), a lista de agentes da
Fabrica na secao Arquitetura hoje mostra `squad-triagem`,
`squad-entrevistador`, `squad-montador` e `squad-cards`, nenhuma mencao
a `squad-operador`.

`skills/squad-setup/SKILL.md` linhas 42 e 44 corrigidas pra
`squad-montador`, comando exato atualizado pra citar `squad_builder.py`
em vez da pipeline monolitica antiga, ja considerando a decomposicao de
SPEC-012. `prompts/construir-guardrails.md` linha 8 corrigida.
`.agents/rules/fabrica-vs-produto.md` reescrito por completo, lista de
agentes atuais agora tem as seis entradas reais, `squad-triagem` a
`squad-qa-setup`, `squad-cards-initializer` corrigido pra `squad-cards`,
e uma nota explicita registrando que `squad-operador` nao existe mais
nem como conceito, so em SPECs historicas.

Dois achados fora do escopo original, encontrados rodando
`scripts/phase_gate_validator.py` (SPEC-022) contra o repositorio
inteiro depois da correcao, o proprio validador automatizado achou
referencias que a leitura manual original nao pegou.

`template/.claude/skills/guardrails-setup/SKILL.md` linha 15, "Depois
que `squad-operador` confirmou a instanciacao com sucesso", skill de
PRODUTO, vive dentro de `template/`, copiada pra toda squad nova, e
ainda o fluxo manual real hoje, SPEC-014 so substitui o fluxo quando o
usuario adotar `squad-reviewer-setup`. Corrigida pra `squad-montador`.

`evals/runner/driver.py` linha 16, comentario explicando por que o
harness de eval nao gasta token invocando o dispatcher pra rodar a
pipeline, mencionava `squad-operador` como o agente que dispararia o
comando. Corrigido pra `squad-montador`, sem alterar nenhuma logica
executavel do harness.

Confirmado com `scripts/phase_gate_validator.py`, o check
`sem_referencia_viva_a_squad_operador` roda limpo, as unicas quatro
mencoes restantes no repositorio inteiro fora de `specifications/` e
`tests/` sao meta-referencias que explicam a propria aposentadoria do
termo, `.agents/rules/fabrica-vs-produto.md`, `docs/PHASE_GATES.md`,
`ECOSYSTEM_LEDGER.md` e o proprio validador.

## Correcao Posterior, Ruido Residual Fora do Escopo Vivo

Uma auditoria ceptica de SPEC-011 a SPEC-027 rodou `grep -rn -i
"squad-operador"` no repositorio inteiro, sem se limitar aos diretorios
que `phase_gate_validator.py` varre, e achou mais duas familias de
ocorrencia, nenhuma delas contradiz o criterio de saida acima.

`scratch/audit_java_backend/.claude/skills/guardrails-setup/SKILL.md`
linha 15, copia de uma squad instanciada antes da correcao, ainda com
"squad-operador confirmou a instanciacao". Diretorio nao rastreado pelo
git, `??` em `git status`, e listado em `IGNORAR_DIRS` de
`scripts/phase_gate_validator.py` de proposito, artefato de execucao
antiga, nao arquivo vivo que alguem edita ou consulta como fonte de
verdade.

Dezenas de ocorrencias em `evals/results/**/transcript.json`, log de
transcricao de eval antigo, diretorio no `.gitignore`, tambem filtrado
pela extensao `.md`/`.py` que o validador varre.

Nenhuma acao de codigo necessaria, os dois casos ficam fora da definicao
de "arquivo vivo" que esta SPEC usa, artefato gerado, nao editado a mao,
fora do controle de versao. Registrado aqui so pra quem rodar o mesmo
grep sem contexto nao interpretar como violacao do criterio de saida.
