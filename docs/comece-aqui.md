# Comece Aqui

Passos literais, do clone do Vic Squad Builder até a squad com os primeiros cards aprovados no seu projeto. O porquê de cada etapa fica no [Guia do Usuário](guia-do-usuario.html), aqui é só o que fazer.

> Mil anos atrás, sem satélite, sem mapa fixo, o navegador nórdico cruzava o Atlântico Norte guiado por estrela, corrente e instinto calibrado por travessia real. Hoje o oceano mudou de forma, dado distribuído no lugar de água aberta, arquitetura que muda sob os pés, prazo que não espera bonança. O Vic Squad Builder não promete piloto automático nem sorte. Promete instrumento de precisão, rota clara antes da partida, e uma tripulação especializada pronta antes da tempestade chegar.

## 1. Instalar no projeto alvo

*Antes de zarpar, o motor precisa de um porto onde atracar.*

Fique dentro do clone deste repositório, Vic Squad Builder, não dentro do projeto que vai virar a squad. Rode, com o caminho entre aspas se ele tiver espaço, comum em pasta de usuário do Windows,

```bash
python instalar.py --destino "caminho/para/o/seu/projeto"
```

apontando pro caminho raiz do projeto alvo, absoluto ou relativo. Se o seu projeto já mora dentro deste repositório em `projects/`, o caminho pode ser só `projects/nome-do-seu-projeto`. O script ainda pergunta, no terminal, o formato de instalação, não há flag pra pular essa pergunta hoje. O padrão é o **Formato Copilot**, Enter vazio confirma, Formato Claude é a opção 2 e Ambos é a opção 3. Escolha pelo cliente que você realmente usa, instalar num formato pra usar no outro cliente pode até parecer funcionar, mas perde funções como a delegação automática de subagentes.

Sem Python configurado ou sem vontade de terminal, no Windows, dê duplo clique em `iniciar_gui.bat`, na raiz deste mesmo repositório Vic Squad Builder, e use o botão instalar na tela que abre no navegador, o único caminho gráfico disponível hoje, sem equivalente em Mac ou Linux. A tela já abre no modo Projeto Específico por padrão, mas o campo do caminho vem vazio, preencha com o caminho do seu projeto antes de instalar, deixar em branco instala dentro deste próprio repositório Vic Squad Builder em vez do seu projeto. Modo Global fica disponível na mesma tela, mas não instala o motor que o passo 2 precisa.

Alguns minutos, contando as perguntas do próprio instalador. Se a IDE já estava aberta no projeto antes de instalar, feche e abra de novo pra ela reconhecer o agente novo. Passo a passo completo, incluindo atualização e desinstalação, em [INSTALACAO.md](INSTALACAO.md).

## 2. Começar a entrevista

*Toda travessia começa com a tripulação alinhando o destino antes de içar a vela.*

Abra o projeto alvo no seu cliente, o mesmo caminho de projeto que você usou no passo 1, seja no `--destino` do terminal ou no campo de caminho da GUI.

No GitHub Copilot, selecione o agente **squad-triagem** no seletor de agente do chat antes de qualquer conversa. Este passo não é opcional, falar com o agente padrão do Copilot pode até parecer funcionar, mas o fluxo perde as proteções da esteira no caminho. Com o agente selecionado, escreva

> quero montar uma squad nova do zero

No Claude Code não há seletor, cite o agente no próprio pedido

> quero montar uma squad nova, use o agente squad-triagem

Pra pular direto pra entrevista sem passar pelo roteador, chame o agente squad-entrevistador e cole o formulário de `.squad-consultor/prompts/nova-squad.md` preenchido numa única mensagem. Se todos os campos vierem completos e válidos, a entrevista pula direto pro encerramento sem nenhuma pergunta a mais, só os campos que faltarem ou vierem inválidos são perguntados de volta.

## 3. Responder, montar e aprovar os cards

*Rota traçada, hora de içar as velas e conferir o convés antes de partir.*

squad-entrevistador conduz até seis perguntas curtas, origem do código, origem dos testes, nome do projeto e slug do repositório, board, caminho absoluto de destino e tipo de projeto, ou menos se você usou o formulário. No final ele te dá a frase pronta pra chamar squad-montador, que instância a estrutura de verdade no disco. Ao terminar, squad-montador mesmo indica o próximo passo, chamar squad-cards, que extrai os guardrails do catálogo e gera os cards iniciais pra você aprovar. Do zero até os cards aprovados, conte de dez a vinte minutos na primeira vez.

Guardrails de revisão de código e de QA são um passo a parte, deliberadamente, squad-reviewer-setup e squad-qa-setup, chamados quando o time decidir que quer aquele guardrail específico ativo. Não são parte destes passos.

Os cards aprovados aqui são sempre o deck fundacional, infraestrutura e governança, nunca o backlog de negócio de verdade. Squad-montador avisa isso ao final e indica o próximo passo, chamar a persona `vic-biz` levando um rascunho dos requisitos de negócio em vez de começar a entrevista do zero. Modelo base agnóstico pra esse rascunho em `.squad-consultor/prompts/descoberta-negocio.md`.

## VicPilot (em preparação)

Extensão de VS Code que traz o Vic Squad Builder pra dentro do próprio editor, ainda em construção, ver [SPEC-042](https://github.com/norisilva/squad-consultor/blob/main/specifications/SPEC-042-extensao-vscode-companheira.md). É onde o "Copilot" de *Versed Intelligence Copilot*, o significado técnico por trás da sigla VIC, ganha forma real no dia a dia, painel de instrumentos acoplado ao editor, em vez de ficar só na conversa de chat.

Direto ao ponto, pra não criar expectativa errada, o VicPilot não é um assistente de IA novo nem tem processamento de linguagem próprio. Ele organiza e expõe, dentro do editor, a mesma conversa que você já tem hoje com o Claude Code ou o GitHub Copilot, o motor por baixo continua sendo um desses dois. Nenhuma versão instalável ainda, esta nota só avisa antes de acontecer.

## Nota de nomenclatura

A pasta que aparece dentro do projeto alvo depois do passo 1 chama `.squad-consultor`, nome antigo do motor, mantido por decisão deliberada mesmo com o produto se chamando Vic Squad Builder. Não é bug, é só um nome que não acompanhou o rename do produto.

## Primeira Rota, o Quick Starter

Os arquivos chegaram ao porto, a travessia de verdade só começa dentro do editor. Mesmo checklist que a tela final do instalador gráfico mostra, aqui pra quem instalou por terminal ou pulou aquela tela.

```bash
code "caminho/para/o/seu/projeto"
```

Abre o projeto instalado direto no VS Code, se o comando `code` estiver no PATH do sistema. Sem isso, abra a pasta manualmente no editor.

1. Abra o projeto instalado no seu cliente. Se a IDE já estava aberta antes de instalar, feche e abra de novo pra ela reconhecer os agentes novos.
2. No GitHub Copilot, selecione o agente **squad-triagem** no seletor de agente do chat antes de qualquer coisa. Falar com o agente padrão pode até parecer funcionar, mas o fluxo perde as proteções da esteira. No Claude Code não há seletor, o próprio teste de fogo abaixo já cita o agente.
3. Teste de fogo, cole isto na conversa,

```bash
quero montar uma squad nova, use o agente squad-triagem
```

## Se travar

- Dúvida frequente sobre Jira, ambiente corporativo restrito ou time em várias máquinas, [guia-do-usuario.html](guia-do-usuario.html#faq).
- Squad já montada que parece com comportamento estranho, skill `squad-troubleshoot`.
- Squad já montada que você quer auditar contra a doutrina, skill `squad-validation`.
