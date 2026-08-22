---
name: guardrails-backend-comentarios
description: Construtor de guardrails para comentarios de codigo objetivos em backend java, sem codigo comentado, sem redundancia, sem emoji, TODO rastreavel. Refina o metodo de guardrails-backend-construtor. Usar sob direcao do agente-vic-reviewer-guardrails ou por invocacao explicita. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Guardrails de Comentarios

Refina o metodo comum de `guardrails-backend-construtor`. Escopo `java_backend` por enquanto, escrita para virar multi-linguagem quando `python_backend` entrar. Comentario deve ser objetivo, isso e regra global do usuario e vale tambem para o codigo das squads que ele monta, esta skill transforma essa exigencia em guardrail mecanico onde for possivel checar sem julgamento humano.

## Principio

Comentario existe para explicar o porque quando o codigo por si so nao deixa claro, nunca para narrar o que o codigo ja diz. Comentario que so repete o nome do metodo ou da variavel em portugues e ruido, nao documentacao.

## Regras construidas, checaveis mecanicamente

1. Sem codigo comentado. Nenhuma linha comentada com `//` ou bloco `/* */` pode conter estrutura de codigo valido, ponto e virgula final, chamada de metodo com parenteses fechando, chave de bloco. Falha, linha comentada que casa com o padrao de codigo. Codigo morto se remove, nao se comenta.
2. Sem emoji em comentario nem em javadoc. Falha, qualquer caractere fora do bloco ASCII em comentario, mesma regra do texto do projeto.
3. TODO e FIXME rastreaveis. Todo `// TODO` ou `// FIXME` referencia um id de item, ledger ou issue, no formato `TODO(SQ-042): descricao curta`. Falha, TODO ou FIXME sem identificador entre parenteses.
4. Javadoc de metodo publico sem enchimento. Proibir frases de preenchimento no inicio da descricao, `Este metodo`, `Esta funcao serve para`, `Basicamente`, `Simplesmente`, `Apenas`. Comece direto pelo verbo de acao. Falha, javadoc comecando com um desses termos.
5. Comentario de bloco vazio ou so com pontuacao e proibido, se o bloco precisa de explicacao ela vai no comentario, se nao precisa o comentario e removido.
6. Limite de linha por comentario de linha unica, comentario acima de 200 caracteres numa unica linha e sinal de excesso de narrativa, quebrar ou reduzir ao essencial.

## Fora do alcance mecanico

Redundancia semantica, comentario que parafraseia o codigo sem repetir sintaxe literal, nao e checavel por regex ou AST simples. Isso permanece item de revisao humana do vic-reviewer durante a leitura do codigo, nao guardrail automatizado, registre como achado no report em vez de tentar automatizar.

## Artefatos

- Template em `templates/checar_comentarios.py.tmpl`, renderer em `scripts/render_comentarios.py`. O agente nunca escreve o script a mao, sempre roda o renderer, contexto opcional, `max_comment_length`, default 200.
- O script gerado e Python puro, sem dependencia de build Java, vic-dev integra como passo de CI separado, `python checar_comentarios.py --src {{DIR_SRC}}`. Tokenizer proprio distingue comentario de literal de string ou char, nao trata text block `"""..."""` do Java 15+, limite conhecido e documentado no proprio script.
- Verificado de verdade com fixture violando as seis regras e fixture conforme, ambos produzindo o resultado esperado, durante o desenvolvimento deste guardrail. Nao depende de JDK nem Maven para rodar nem para testar, e Python isolado.
- Saida em `.squad/code_review/guardrails/`, na subpasta `comentarios`, arquivo `checar_comentarios.py`.
- Entrada no catalogo sob `java_backend`, persona `vic-reviewer`, prioridade `P1`.
