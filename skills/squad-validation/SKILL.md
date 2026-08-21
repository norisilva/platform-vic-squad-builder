---
name: squad-validation
description: Auditoria de uma squad agentica existente contra os seis
  invariantes do modelo de convivencia com camada global. Script de oito
  checagens mecanicas, gabarito de checagem manual I1 a I6 e template de
  relatorio. O catalogo de desvios e fonte unica na skill squad-setup.
  Usar sob direcao do squad-agentic-builder ou por invocacao explicita.
author: squad-agentic-builder
version: 1.0.0
---

# squad-validation

Audita uma squad existente em duas camadas. Primeiro a mecanica, pelo
script, depois a manual, pelo gabarito de invariantes. O relatorio final
junta as duas e nomeia desvios pelo catalogo. Nunca reporte so a regra
violada, cite a consequencia concreta.

## 1. Checagem mecanica

O script vive em scripts/validar-squad.py dentro desta skill. Rode com
Python 3 apontando para a raiz do repositorio alvo.

```
python scripts/validar-squad.py --raiz <caminho-do-repo>
python scripts/validar-squad.py --raiz <caminho-do-repo> --estrito
python scripts/validar-squad.py --raiz <caminho-do-repo> --check advisors
```

O caminho do script e relativo a esta skill. Stdlib pura, PyYAML usado
quando existe. Saida com [FALHA] reprova, [AVISO] so reprova sob --estrito.

As oito checagens e o que cada uma prova.

| Checagem | O que prova | Invariante |
|---|---|---|
| estrutura | dominios, ledger, skills e validador existem | apoia I3 |
| dominios | mapa integro, donos conhecidos, nenhum caminho com dois donos | fronteira exclusiva |
| ledger | schema, id unico SQ-NNN, atores do roster, datas | I5 |
| personas | roster e diretorios de skill casam um a um | fronteira exclusiva |
| advisors | mode constante, chamadores do roster, advisor nunca dono nem ator de transito, fixture desarmada, nome externo so no registro | I1, I4 |
| caminho-usuario | nenhuma regra viva cita perfil de usuario | I6 |
| transito-unico | um unico jsonl, nenhuma pasta de fila | I5 |
| invocacao | wrapper com invocacao de modelo desligada, clausula na descricao | I2 |

Se o repositorio alvo ja tem validador proprio sob a area da squad, rode o
dele tambem. O script desta skill nao substitui o validador da squad, ele
audita de fora o que o de dentro deveria cobrar.

## 2. Gabarito manual, I1 a I6

Para cada invariante, a pergunta operacional, a evidencia aceitavel e o que
recusar. Resposta so em prosa nao e evidencia.

### I1, especialista externo aconselha, nao decide

Pergunta. Onde esta provado que advisor nunca da Done, DoR, DoD nem vira
dono de caminho.
Evidencia. mode advisory-readonly verificado por checagem, advisor ausente
de donos do mapa e de atores do ledger, consulta registrada como linha de
decisao com autoria da persona.
Recusar. Qualquer fluxo em que o parecer externo aprova ou reprova algo.

### I2, persona se invoca, nao se adivinha

Pergunta. O que impede uma persona de ser adotada por palavra-chave.
Evidencia. Clausula de invocacao explicita na descricao de cada skill de
persona, wrapper de agente com invocacao de modelo desligada onde o
assistente auto-ativa por descricao.
Recusar. Confianca de que o modelo vai respeitar a intencao sem
configuracao.

### I3, o que precisa valer sempre vira checagem, nao paragrafo

Pergunta. Para cada regra que o time chama de invariante, qual checagem do
validador ou hook a cobra, e onde ela roda, pre-commit e CI.
Evidencia. Nome da checagem, hook instalado, CI executando em todo push.
Recusar. Regra citada apenas em SKILL.md ou README. Isso e sugestao.

### I4, contexto isolado contem o que voce nao pode auditar

Pergunta. Quando um advisor for consultado, o conteudo dele entra no
contexto da persona ou volta so o resumo.
Evidencia. binding_kind agent como preferencia declarada, justificativa
registrada quando so skill ou prompt existir.
Recusar. Conteudo de terceiro carregado inteiro no contexto de persona com
autoridade de escrita.

### I5, um ledger, um transito

Pergunta. Por onde passa todo handoff, e o que garante que nao existe canal
paralelo.
Evidencia. Ledger unico append-only, checagem de transito unico verde,
subagente usado apenas como consulta dentro do turno.
Recusar. Pasta de fila, mensagens soltas, segundo jsonl, handoff por
comentario. Board externo de tarefas, GitHub Issues ou Jira, usado como
canal de handoff entre personas, board espelha backlog, nao transporta
transito, e o provider dele so pode ser citado na skill de ferramenta de
board.

### I6, capability e binding, nunca caminho de usuario

Pergunta. O que quebra se este repositorio for clonado em outra maquina ou
outro usuario.
Evidencia. Checagem de caminho de usuario verde, acoplamento com a camada
global inteiro no registro de advisors, binding nulo funcionando em modo
degradado.
Recusar. Qualquer regra viva citando diretorio de perfil, mesmo como
exemplo fora de bloco de codigo.

## 3. Catalogo de desvios

Fonte unica na skill squad-setup, arquivo de referencias
catalogo-desvios.md, com sinal de deteccao, consequencia, correcao e
prioridade de cada um dos dez desvios. Na varredura, nomeie o desvio pelo
nome do catalogo e cite a consequencia concreta, nunca a regra abstrata.
A parte mecanizavel dos desvios ja roda nas checagens do script desta
skill.

## 4. Template de relatorio de revisao

```markdown
# Revisao de squad -- <nome do repositorio>

**Data.** AAAA-MM-DD
**Revisor.** squad-agentic-builder, parecer consultivo, decisao fica com o time
**Escopo.** montagem nova, revisao de existente ou incidente

## 1. Resultado mecanico

Comando executado e saida resumida do validar-squad.py, falhas e avisos
com caminho e linha. Se o repositorio tem validador proprio, resultado
dele tambem.

## 2. Invariantes

| Invariante | Situacao | Evidencia ou lacuna |
|---|---|---|
| I1 | ok, lacuna ou violado | |
| I2 | | |
| I3 | | |
| I4 | | |
| I5 | | |
| I6 | | |

## 3. Desvios nomeados

Para cada desvio detectado, nome do catalogo, onde foi visto, consequencia
concreta, correcao proposta e prioridade.

## 4. Prova de ciclo

A squad ja rodou um ciclo completo de produto sob a mecanica, sem bypass.
Se nao, qual e o menor item real proposto como primeiro teste.

## 5. Recomendacoes em ordem de prioridade

P0 antes de qualquer commit novo, P1 no ciclo corrente, P2 registrado no
ledger para o proximo ciclo.
```
