---
name: squad-troubleshoot
description: Diagnostico de falhas operacionais de uma squad agentica em
  producao. Arvores de decisao para consulta a camada global que nao
  funciona, colisao de escrita entre agentes e regra que nao esta valendo,
  mais template de post-mortem de ciclo. Usar sob direcao do
  squad-agentic-builder ou por invocacao explicita.
author: squad-agentic-builder
version: 1.0.0
---

# squad-troubleshoot

Diagnostico dirigido por sintoma. Cada arvore comeca no sinal observado e
desce por checagens mecanicas antes de qualquer hipotese sobre
comportamento de modelo. A ordem importa, causa mecanica primeiro, causa de
prosa depois. Ao fechar o diagnostico, registre a linha no ledger da squad
e, se o ciclo falhou, preencha o post-mortem da secao 4.

Caminhos citados sao relativos a raiz do repositorio alvo. As checagens
mecanicas citadas sao as do script da skill squad-validation.

## 1. Squad nao consegue convocar agente global

Sintoma tipico, a persona pede a capability e nada acontece, ou o
assistente responde que o agente nao existe.

1. A capability existe no registro de advisors, .squad/integration/
   ADVISORS.yaml.
   - Nao existe. Nao ha o que convocar. Se a consulta e legitima, criar a
     entrada com binding nulo e seguir em modo degradado. Registrar a
     ausencia de consulta na linha de decisao.
   - Existe. Siga.
2. O binding esta nulo.
   - Sim. Comportamento correto nesta maquina, modo degradado e o default,
     ausencia de advisor nunca bloqueia trabalho. A persona segue com
     conhecimento proprio e registra a ausencia. So preencha binding no
     ambiente com acesso real a camada global.
   - Nao. Siga.
3. O mode esta advisory-readonly.
   - Nao. Corrigir para a constante. Valor diferente indica edicao manual
     indevida, rode a checagem advisors completa antes de seguir.
   - Sim. Siga.
4. A persona que tentou convocar esta em allowed_callers.
   - Nao. Isso e fronteira funcionando, nao defeito. Se a persona precisa
     mesmo da consulta, a inclusao e decisao consciente registrada no
     ledger, nunca contorno.
   - Sim. Siga.
5. O binding_kind casa com o que o assistente vigente suporta.
   - Assistente nao suporta agent. Rebaixar para skill e registrar o risco
     de I4, conteudo externo entrando em contexto direto. Decisao
     registrada, nunca silenciosa.
   - Casa. Siga.
6. O nome em binding ainda existe na camada global com esse nome.
   - Nao. O dono de la renomeou. Atualizar binding e pinned_at no registro,
     commit com marcador de intervencao ou estrutural. Nenhum outro arquivo
     muda, se mais de um arquivo precisar mudar o time tem o desvio de nome
     externo espalhado.
   - Sim e ainda falha. O problema e do ambiente do assistente, descoberta
     de agents e skills muda rapido, reconferir diretorios de descoberta na
     documentacao vigente.

## 2. Dois agentes escrevem no mesmo arquivo

Sintoma tipico, conflito de merge entre sessoes de personas, ou commit de
uma persona contendo arquivo de outra.

1. O caminho disputado tem dono no mapa de dominios, casamento por prefixo
   mais longo.
   - Sem dono. Essa e a causa. Definir dono agora. Enquanto nao ha dono,
     todo commit tocando o caminho exige marcador estrutural.
   - Com dono. Siga.
2. O caminho aparece mais de uma vez no mapa, ou dois prefixos de donos
   diferentes casam com ele em empate.
   - Sim. Fronteira exclusiva quebrada, checagem dominios reprova caminho
     duplicado. Consolidar em um dono, excecao vira codono explicito.
   - Nao. Siga.
3. A guarda de staging existe e esta instalada como hook de commit nesta
   maquina.
   - Nao existe. Desvio de regra so em prosa, a fronteira nao tem
     enforcement. Instalar guarda que reprova commit cruzando dominios sem
     marcador de handoff, intervencao ou estrutural.
   - Existe mas nao roda. Hook nao instalado na maquina do operador.
     Instalar e conferir que o CI roda a mesma checagem, hook local e
     conveniencia, CI e garantia.
   - Roda. Siga.
4. As duas escritas aconteceram em sessoes paralelas na mesma arvore.
   - Sim. Sessao paralela de persona exige worktree dedicado, trabalho
     serial fica na arvore principal. Adotar o protocolo de worktrees da
     squad.
   - Nao. Siga.
5. Um dos escritores e subagente ou advisor.
   - Sim. Violacao de I1, advisor nunca escreve arquivo. O parecer volta
     como texto e a persona decide o que aplicar. Rebaixar para consulta e
     rodar a checagem advisors.
   - Nao. Colisao entre personas com fronteiras corretas e guarda ativa
     restante e improvavel, revisar se o handoff do trecho foi registrado
     no ledger ou combinado por canal paralelo.

## 3. Regra que deveria valer, nao vale

Sintoma tipico, todos concordam que a regra existe, e o repositorio mostra
que ela foi violada sem ninguem perceber.

1. A regra tem checagem mecanica, validador ou hook.
   - Nao. Essa e a causa, e e o desvio mais comum, regra so em prosa,
     invariante I3. Prosa guia o modelo, nao garante nada. Mecanizar a
     checagem ou registrar divida no ledger com prazo.
   - Sim. Siga.
2. A checagem roda em pre-commit nesta maquina.
   - Nao. Hook nao instalado, instalacao de hook e por maquina, cada
     operador novo precisa executar a instalacao. Conferir tambem se o
     repositorio documenta o comando exato de instalacao.
   - Sim. Siga.
3. A mesma checagem roda no CI.
   - Nao. Hook local se contorna com flag de bypass, CI e a rede de
     seguranca. Adicionar o validador ao gate de CI.
   - Sim. Siga.
4. A checagem cobre o caso que falhou.
   - Nao. A regra e mais larga que a checagem. Estreitar a regra ou alargar
     a checagem, e acrescentar o caso que escapou como caso de reprovacao
     do proprio validador.
   - Sim. Siga.
5. O arquivo que declara a regra e realmente carregado pelo assistente
   vigente.
   - Nao. Nem todo assistente auto carrega arquivo de regras, e o nome do
     arquivo carregado varia por assistente. Emitir o equivalente de
     instrucoes do assistente vigente apontando para o texto canonico.
   - Sim. Siga.
6. A regra cita caminho que ainda existe.
   - Nao. Ponteiro morto, persona apontando para caminho morto produz
     requisito errado desde a origem. Corrigir no mesmo commit que moveu o
     caminho e cobrar checagem de ponteiros vivos no validador.
   - Sim. Reavaliar se a regra e clara o bastante para ser mecanizavel. Se
     nao da para escrever a checagem, a regra esta mal definida.

## 4. Template de post-mortem de ciclo

Usar quando um ciclo de produto sob a mecanica falha, trava no meio ou
termina por bypass. O post-mortem e artefato da squad, fica na area de
governanca dela e gera linha no ledger.

```markdown
# Post-mortem de ciclo -- <identificador do item>

**Autor.** <persona que conduz o post-mortem>
**Data.** AAAA-MM-DD
**Item do ledger.** SQ-NNN

## 1. O que era esperado

O ciclo previsto, de qual persona partia, por quais handoffs passava, qual
era o criterio de fechado.

## 2. O que aconteceu

Linha do tempo factual com datas, cada handoff real, cada commit relevante,
o ponto exato em que o fluxo divergiu do previsto. Sem julgamento nesta
secao, so fatos verificaveis no ledger e no historico do git.

## 3. Onde a mecanica segurou e onde nao segurou

O que o validador, a guarda e os hooks pegaram. O que passou por eles. Se
houve bypass, quem, quando e por que motivo declarado.

## 4. Invariante tocado e desvio do catalogo

Qual dos seis invariantes foi violado ou quase, e qual desvio do catalogo
descreve o padrao, se algum. Se o padrao e novo, descrever como candidato a
entrada de catalogo.

## 5. Correcao mecanizada

O que muda no validador, na guarda ou nos hooks para que a mesma falha seja
reprovada mecanicamente na proxima vez. Correcao que fica so em prosa nao
fecha post-mortem.

## 6. Registro

Id da linha de ledger que registra este post-mortem e ids das linhas de
divida abertas. Um ciclo falho sem post-mortem registrado e um ciclo que
vai falhar de novo.
```
