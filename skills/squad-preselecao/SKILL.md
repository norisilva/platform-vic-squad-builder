---
name: squad-preselecao
description: Preselecao de especialistas globais para uma squad em montagem.
  Descobre o diretorio de agentes globais em vez de assumir, le name e
  description de cada agente, casa com as respostas da entrevista de cinco
  blocos, exclui contradicoes e produz entradas justificadas para o registro
  de advisors. Usar sob direcao do consultor de squads ou por invocacao
  explicita.
---

# squad-preselecao

Transforma as respostas da entrevista de cinco blocos em recomendacoes de
especialistas globais, na forma de entradas prontas para o registro de
advisors do repositorio alvo. O consultor propoe e o time aplica, exceto na
trilha de montagem, em que a geracao do registro ocorre sob confirmacao do
humano.

Insumo obrigatorio, as respostas da entrevista conduzida pelo consultor.
Sem entrevista nao ha preselecao. O casamento e por escolha declarada do
time, nunca por adivinhacao.

## 1. Descobrir o diretorio de agentes globais

Nunca assuma o local. Ele varia por assistente, por IDE e por versao, e ha
inconsistencia conhecida entre VS Code, Visual Studio e Copilot CLI.
Procedimento, nesta ordem.

1. Pergunte ao ambiente. Use a configuracao do assistente em uso que
   aponta a localizacao de arquivos de agente, ou a listagem de agentes
   que o proprio assistente expoe na sessao.
2. Confira os locais tipicos declarados na documentacao vigente do
   assistente, o diretorio de agentes de usuario e o diretorio de agentes
   de workspace do repositorio.
3. Se ainda houver duvida, pergunte ao humano onde os agentes globais
   vivem nesta maquina. Perguntar e correto, assumir e defeito.

Registre no relatorio qual local foi usado e como foi descoberto. O local
nunca entra em regra viva da squad, invariante I6. Ele aparece somente no
relatorio da preselecao.

## 2. Ler e casar

De cada agente encontrado, leia somente name e description. Nao carregue o
corpo no contexto, conteudo de terceiro nao auditado se consome por
resumo, invariante I4.

Casamento contra a entrevista.

- Bloco codigo. Linguagem, versao e framework declarados atraem
  especialistas da mesma stack.
- Bloco infra e dados. Nuvem, plataforma e banco declarados atraem
  especialistas da mesma nuvem e da mesma plataforma. Compliance declarado
  atrai especialista de seguranca ou de dado sensivel, se existir.
- Bloco produto e metodo. Metodo declarado atrai especialista do mesmo
  metodo, se existir.

Regras de exclusao, aplicadas antes de qualquer recomendacao.

- Contradicao exclui. Projeto declarou uma nuvem, especialista de outra
  nuvem esta fora, mesmo que pareca util. O mesmo vale para linguagem,
  framework e metodo. A exclusao e reportada com o motivo, nunca
  silenciosa.
- Descricao ambigua nao recomenda. Vira nota para revisao humana.
- Menos e mais. Recomende o menor conjunto que cobre as escolhas
  declaradas, cada recomendacao amarrada a uma resposta especifica da
  entrevista.

## 3. Saida, entradas para o registro de advisors

A saida e um bloco de entradas no formato do registro de advisors, o
template esta na skill squad-setup. Uma entrada por capability. Nunca um
nome externo solto em regra de persona, isso e o desvio de nome externo
espalhado.

Campos de cada entrada.

- capability, nome interno estavel derivado da necessidade do time, nunca
  derivado do nome do agente externo.
- binding, o name real do agente encontrado na varredura. Se o bucket
  corporativo nao esta acessivel nesta maquina ou a existencia do agente
  nao pode ser confirmada, binding fica nulo e a capability fica reservada
  em modo degradado. Ausencia de advisor nunca bloqueia trabalho.
- binding_kind, agent quando o artefato e agente, preferencia declarada
  pelo isolamento de contexto.
- allowed_callers, os nomes de fronteira do mapa de dominios que consomem
  a capability.
- mode, a constante advisory-readonly.
- pinned_at, a data da observacao da varredura.
- notes, a justificativa citando a resposta da entrevista que motivou a
  recomendacao.

## 4. Caveats obrigatorios no relatorio

- O bucket global nunca e editado. O consultor e mais um agente de la, sem
  autoridade sobre os outros.
- Qualquer agente especifico pode nao existir no ambiente corporativo.
  Recomendacao com binding preenchido e candidata ate a confirmacao de
  existencia na primeira sessao corporativa.
- Agente de projeto nunca invoca agente global por nome, nome de agente de
  usuario nao tem namespace garantido. Quem invoca e o humano, guiado pela
  tabela de advisors.
- Especialista recomendado aconselha, nao decide. Nenhuma recomendacao
  concede catraca, Done ou propriedade de caminho, invariante I1.
