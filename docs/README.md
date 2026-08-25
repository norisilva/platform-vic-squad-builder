# Índice de Documentação

Dois públicos, dois tipos de documento. Não misture.

## Guia do usuário

Pra quem vai instalar, montar ou operar uma squad, sem precisar entender o código por dentro. Instalação, passos literais de primeiro uso, valor do ecossistema, sequência de uso por papel, cerimônias de planejamento, dúvidas frequentes.

- [comece-aqui.md](comece-aqui.md), passos literais do zero até os primeiros cards aprovados, sem explicar o porquê.
- [INSTALACAO.md](INSTALACAO.md), passo a passo completo de instalação, GUI e linha de comando, global e por projeto, mais atualização e desinstalação.
- [guia-do-usuario.html](guia-do-usuario.html), versão interativa publicada, abra num navegador ou peça pro Claude publicar de novo via Artifact, o porquê de cada etapa, valor do ecossistema, cerimônias e dúvidas frequentes.

## Documentação técnica

Pra quem constrói ou audita a Fábrica em si, contrato de agente, fronteira, critério de fase.

| Documento | Cobre |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Topologia completa, diagrama, tabela de entrada/saída/script por agente da Fábrica |
| [AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md) | Pode ler, pode escrever, pode executar, proibido, por agente da Fábrica e por persona do Produto |
| [PHASE_GATES.md](PHASE_GATES.md) | Critério de saída de cada fase do roadmap da própria Fábrica, com validador automático |

Fonte normativa de tudo isso, [specifications/](../specifications/README.md), índice completo de cada correção e entrega, com evidência de teste real por SPEC.
