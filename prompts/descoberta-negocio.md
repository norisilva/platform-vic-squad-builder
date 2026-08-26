---
name: descoberta-negocio
description: Rascunho agnostico de requisitos de negocio pra acionar a persona vic-biz ja com contexto real, evitando comecar a entrevista de descoberta do zero
author: squad-agentic-builder
version: 1.0.0
---

# Descoberta de Negocio

Preencha o bloco abaixo com o que voce ja sabe sobre o fluxo de negocio, mesmo incompleto, e envie a mensagem inteira junto com `/vic-biz`. Isto e um rascunho de apoio pra entrevista, a persona ainda vai perguntar o que faltar e validar cada campo na conversa, nada aqui vira `brd.json` direto.

```
RASCUNHO_NEGOCIO_INICIO
titulo_iniciativa:
problema:              # o que da errado ou gera custo hoje, nunca a solucao ja pensada
objetivos_negocio:     # uma meta por linha, cada uma com numero ou criterio verificavel
stakeholders:          # uma linha por pessoa, nome, papel e poder de decisao alto medio ou baixo
escopo_incluido:
escopo_excluido:
restricoes:
RASCUNHO_NEGOCIO_FIM
```

Regras rapidas de preenchimento

- Campo sem resposta real fica em branco mesmo, a persona pergunta na conversa, nunca invente dado so pra fechar o bloco.
- `problema` nunca comeca com "precisamos de um sistema que" ou "gostaria de um app pra", isso e solucao pronta, nao problema, a persona devolve a pergunta se cair nesse padrao.
- `objetivos_negocio` sem numero ou criterio verificavel nao conta como objetivo, "melhorar a experiencia" nao passa.
- `stakeholders`, minimo um, cada linha precisa das tres partes, nome, papel e poder de decisao.
- Este rascunho e livre e nao substitui `templates/BRD_FORM_TEMPLATE.md`, aquele formulario quem preenche e a propria persona `vic-biz` durante a entrevista, nunca o humano direto.
