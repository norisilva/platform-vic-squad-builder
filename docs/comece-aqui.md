# Comece Aqui

Passos literais, do clone do squad-agentic-builder ate a squad com os primeiros cards aprovados no seu projeto. O porque de cada etapa fica no [Guia do Usuario](guia-do-usuario.html), aqui e so o que fazer.

## 1. Instalar no projeto alvo

Fique dentro do clone deste repositorio, squad-agentic-builder, nao dentro do projeto que vai virar a squad. Rode, com o caminho entre aspas se ele tiver espaco, comum em pasta de usuario do Windows,

```bash
python instalar.py --destino "caminho/para/o/seu/projeto"
```

apontando pro caminho raiz do projeto alvo, absoluto ou relativo. Se o seu projeto ja mora dentro deste repositorio em `projects/`, o caminho pode ser so `projects/nome-do-seu-projeto`. O script ainda pergunta, no terminal, se voce quer o formato Claude, Copilot ou os dois, nao ha flag pra pular essa pergunta hoje, responda de acordo com a IDE que voce usa.

Sem Python configurado ou sem vontade de terminal, no Windows, de duplo clique em `iniciar_gui.bat`, na raiz deste mesmo repositorio squad-agentic-builder, e use o botao instalar na tela que abre no navegador, o unico caminho grafico disponivel hoje, sem equivalente em Mac ou Linux. Atencao, a tela abre no modo Global por padrao, pra montar squad nova escolha Projeto Especifico e preencha o campo do caminho do projeto, deixar em branco instala dentro deste proprio repositorio squad-agentic-builder em vez do seu projeto. Modo Global tambem nao instala o motor que o passo 2 precisa.

Alguns minutos, contando as perguntas do proprio instalador. Se a IDE ja estava aberta no projeto antes de instalar, feche e abra de novo pra ela reconhecer o agente novo. Passo a passo completo, incluindo atualizacao e desinstalacao, em [INSTALACAO.md](INSTALACAO.md).

## 2. Comecar a entrevista

Abra o Claude Code ou o GitHub Copilot dentro do projeto alvo, o mesmo caminho de projeto que voce usou no passo 1, seja no `--destino` do terminal ou no campo de caminho da GUI. Na conversa, escreva algo como

> quero montar uma squad nova, use o agente squad-triagem

Pra pular direto pra entrevista sem passar pelo roteador, chame o agente squad-entrevistador e cole o formulario de `.squad-consultor/prompts/nova-squad.md` preenchido numa unica mensagem. Se todos os campos vierem completos e validos, a entrevista pula direto pro encerramento sem nenhuma pergunta a mais, so os campos que faltarem ou vierem invalidos sao perguntados de volta.

## 3. Responder, montar e aprovar os cards

squad-entrevistador conduz ate seis perguntas curtas, origem do codigo, origem dos testes, nome do projeto e slug do repositorio, board, caminho absoluto de destino e tipo de projeto, ou menos se voce usou o formulario. No final ele te da a frase pronta pra chamar squad-montador, que instancia a estrutura de verdade no disco. Ao terminar, squad-montador mesmo indica o proximo passo, chamar squad-cards, que extrai os guardrails do catalogo e gera os cards iniciais pra voce aprovar. Do zero ate os cards aprovados, conte de dez a vinte minutos na primeira vez.

Guardrails de revisao de codigo e de QA sao um passo a parte, deliberadamente, squad-reviewer-setup e squad-qa-setup, chamados quando o time decidir que quer aquele guardrail especifico ativo. Nao sao parte destes passos.

## Nota de nomenclatura

A pasta que aparece dentro do projeto alvo depois do passo 1 chama `.squad-consultor`, nome antigo do motor, mantido por decisao deliberada mesmo com o produto se chamando squad-agentic-builder. Nao e bug, e so um nome que nao acompanhou o rename do produto.

## Se travar

- Duvida frequente sobre Jira, ambiente corporativo restrito ou time em varias maquinas, [guia-do-usuario.html](guia-do-usuario.html#faq).
- Squad ja montada que parece com comportamento estranho, skill `squad-troubleshoot`.
- Squad ja montada que voce quer auditar contra a doutrina, skill `squad-validation`.
