---
id: SPEC-059
titulo: validacao empirica ao vivo do subagente real no Copilot, fecha em definitivo o achado dos screenshots do usuario
severidade: alto
status: planejado
descoberto_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-059-validacao-ao-vivo-subagente-copilot.md (este arquivo)
  - docs/guia-do-usuario.html (secao Duvidas Frequentes, nova entrada so apos validacao empirica confirmar o comportamento real)
  - docs/BUG_TRACKER.md (entrada nova registrando o achado original dos screenshots como fechado, so apos esta spec confirmar)
dependencias:
  - SPEC-057-instalador-copilot-subagente-real.md, fechada primeiro, sem o instalador corrigido nao ha o que validar
  - SPEC-058-handoff-sem-drama-squad-triagem.md, fechada primeiro, a prosa nova precisa estar instalada antes do smoke test
relacionadas:
  - Nenhuma spec nova gerada por esta, so atualizacoes de documentacao apos validacao
---

## Objetivo

Fechar em definitivo, com evidencia empirica real dentro de uma
instancia de VS Code com Copilot Chat, se a correcao de SPEC-057 e
SPEC-058 resolve de verdade o sintoma original, coordenador que nao
delega automaticamente e trava exigindo invocacao manual em cada
etapa. Nenhuma das duas specs anteriores foi validada ao vivo, as duas
se apoiam em documentacao oficial lida por agente de pesquisa e em
leitura estatica de codigo, nao em execucao real observada. Esta spec
existe porque o dono do produto pediu explicitamente resolver o
problema dos subagentes "em definitivo", e uma correcao nao verificada
na pratica nao cumpre esse padrao.

## Por que isso precisa ser uma spec propria, nao so um passo dentro de SPEC-057

A investigacao que originou este conjunto de tres specs achou oito
relatos de comunidade, quatro deles issues abertas no repositorio
oficial `microsoft/vscode` sem correcao definitiva registrada, todos
descrevendo o mesmo sintoma, front matter tecnicamente correto e
delegacao de subagente ainda assim falhando, respondendo de forma
enganosa como se tivesse delegado sem ter delegado de verdade, ou
funcionando por um tempo e parando sozinha exigindo reload da janela.
Ou seja, existe risco documentado e real de que a correcao de SPEC-057
esteja tecnicamente certa e mesmo assim nao resolva o sintoma na
pratica, por instabilidade da propria feature do lado Microsoft, fora
do nosso controle. So um teste ao vivo revela isso, revisao de codigo
nao revela.

## Pre condicao

SPEC-057 e SPEC-058 fechadas e implementadas, com `pytest tests/ -q`
verde. Rodar `python instalar.py --destino <repo-alvo-de-teste>`
escolhendo "Formato Copilot" ou "Ambos", contra um repositorio de teste
descartavel, nunca contra `projects/loja-virtual` nem nenhuma fixture
versionada.

## Protocolo de validacao, passo a passo

Cada passo tem um resultado esperado explicito e uma acao de
contingencia se o resultado nao bater. Documentar o resultado real de
cada passo, nao so "passou" ou "falhou", guardar print ou trecho de log
como evidencia, igual ao padrao ja usado nos screenshots que motivaram
esta investigacao.

**Passo 1, descoberta.** Abrir o repositorio de teste no VS Code com a
extensao Copilot Chat instalada e autenticada. Abrir o seletor de
agente customizado do Copilot Chat. Resultado esperado, `squad-triagem`
aparece na lista, junto com os outros cinco. Se `squad-triagem` nao
aparecer, checar antes de qualquer outra coisa se a versao do VS Code e
da extensao Copilot Chat instalada suporta custom agents em
`.github/agents`, o recurso teve historico real de mudanca de local de
descoberta documentado em issue oficial (`microsoft/vscode#305642`),
comportamento pode variar por versao.

**Passo 2, delegacao real, squad-montador para squad-cards.** Dentro de
uma squad ja instanciada de teste, selecionar `squad-montador` no
Copilot Chat e pedir pra ele rodar o protocolo de montagem completo
ate o passo 8 dele (handoff pro squad-cards). Resultado esperado, o
Copilot dispara o subagente `squad-cards` sozinho, sem o usuario
selecionar `squad-cards` manualmente no seletor, e a resposta final
mostra o resultado do trabalho do squad-cards incorporado. Se isso nao
acontecer e `squad-montador` so emitir a frase de gatilho fixa "Proximo
passo, acionar o squad-cards..." sem disparar a ferramenta, a
delegacao mecanica falhou mas o fallback de prosa de SPEC-058 segurou,
registrar como "mecanismo tecnico nao confirmado, fallback funcionando".
Se nem a frase de gatilho aparecer, e falha total, voltar pra SPEC-057
e SPEC-058 antes de prosseguir.

**Passo 3, teste de troca de alias, so se o passo 2 falhar.** A
documentacao oficial cita dois nomes possiveis pra habilitar
subagente, `agent` e `runSubagent`. SPEC-057 escolheu `agent` por ser
o mais citado nas fontes secundarias da pesquisa, sem confirmacao
unica de qual dos dois e o nome ativo na versao real instalada do
usuario. Se o passo 2 falhar com `agent`, editar manualmente, so nesta
sessao de teste, o `tools` de `squad-montador.agent.md` instalado pra
trocar `agent` por `runSubagent`, ou declarar os dois juntos, `tools:
['execute', 'read', 'agent', 'runSubagent']`, e repetir o passo 2. Se
funcionar so com a troca, atualizar `instalar.py` de SPEC-057 pra usar
o nome que realmente funcionou, ou os dois juntos, e registrar a
descoberta nesta spec antes de fechar.

**Passo 4, ambiente sem coordenador ativo, cenario original dos
screenshots.** Repetir o fluxo completo que gerou os screenshots
originais, montar squad nova do zero selecionando `squad-triagem`
primeiro. Resultado esperado, `squad-triagem` roteia com a frase de
gatilho fixa nova de SPEC-058 em vez da desculpa condicional antiga.
Sem o `agent` em tools dele, de proposito, per SPEC-057, a expectativa
realista aqui e que o usuario precise selecionar `squad-entrevistador`
manualmente depois da frase de gatilho, e isso e o comportamento
correto e aceito por esta spec, nao falha, a entrevista e multi turno e
incompativel com subagente automatico, ver justificativa completa em
SPEC-057.

**Passo 5, sincronizacao de cards, cenario do segundo travamento
original.** Depois dos cards gerados, testar se `squad-cards` continua
recusando sincronizar board diretamente, comportamento correto e
esperado, e se a orientacao pra acionar `squad-github-sync` direto na
sessao principal continua funcionando sem erro, exatamente como o
usuario ja fez manualmente antes desta investigacao comecar. Este
passo nao muda com SPEC-057 nem SPEC-058, `squad-cards` nunca deveria
sincronizar board por design, o objetivo aqui e so confirmar que nada
quebrou.

**Passo 6, estabilidade ao longo do tempo.** Repetir o passo 2 pelo
menos tres vezes em sessoes diferentes do VS Code, incluindo pelo menos
uma depois de um reload completo da janela. Os relatos de comunidade
da investigacao mostram subagente que funciona uma vez e para depois,
exigindo reload. Se esse padrao aparecer aqui tambem, registrar como
risco conhecido e aceito, nao bloqueante, porque o fallback de prosa de
SPEC-058 continua cobrindo esse caso.

**Passo 7, regressao no Claude Code.** Repetir os passos 1, 2 e 4
dentro de uma sessao real de Claude Code, no mesmo repositorio de
teste. Resultado esperado, nada mudou, `squad-triagem` continua
disponivel, `squad-montador` continua chamando `squad-cards` via
`Task`/`Agent`, exatamente como funcionava antes desta investigacao
comecar. SPEC-057 declarou explicitamente que o ramo Claude do
instalador fica intocado, este passo confirma que a promessa se
sustenta na pratica.

## Limites

- Este protocolo e manual, executado por humano dentro de uma instancia
  real de VS Code. Nao vira teste automatizado de CI, a propria
  natureza do que esta sendo validado, decisao do modelo em tempo real
  dentro da interface do Copilot Chat, nao e reproduzivel de forma
  deterministica num pipeline de teste.
- Se o passo 2 falhar mesmo depois da tentativa de troca de alias do
  passo 3, esta spec autoriza registrar o mecanismo tecnico de
  subagente do Copilot como "nao confiavel na versao testada" e fechar
  mesmo assim, desde que o passo 4 confirme que o fallback de prosa de
  SPEC-058 cobre o cenario inteiro sem exigir nada alem de selecao
  manual de agente pelo usuario. O criterio de sucesso desta squad
  nunca foi depender de uma feature experimental de terceiro
  funcionar sempre, foi garantir que o usuario nunca fique travado sem
  saber o proximo passo, isso o fallback de prosa ja garante sozinho.
- Fase 10 esta sob feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`.
  Esta spec e excecao deliberada, mesmo precedente das tres specs
  irmas. Ela em si nao edita codigo nenhum, so documentacao apos
  validacao confirmada, risco minimo pro freeze.

## Criterio de Saida

- Os sete passos do protocolo executados numa instancia real de VS
  Code, cada um com resultado documentado, nao so passou ou falhou.
- Decisao registrada sobre qual alias, `agent`, `runSubagent` ou os
  dois, fica definitivo em `instalar.py`, com o resultado do passo 3
  se ele precisou rodar.
- Nova entrada em `docs/guia-do-usuario.html`, secao Duvidas
  Frequentes, explicando em linguagem de usuario final o comportamento
  real confirmado, incluindo a ressalva sobre `squad-triagem` nao
  encadear automaticamente pro `squad-entrevistador` de proposito, e
  onde encontrar a proxima frase de gatilho quando isso acontecer.
- Nova entrada em `docs/BUG_TRACKER.md` fechando o achado original dos
  screenshots como resolvido, com referencia as tres specs, SPEC-057,
  SPEC-058 e esta.
- Regressao no Claude Code confirmada limpa, passo 7 sem nenhuma
  diferenca de comportamento em relacao a antes desta investigacao.
