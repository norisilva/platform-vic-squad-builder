# Indice de Documentacao

Dois publicos, dois tipos de documento. Nao misture.

## Guia do usuario

Pra quem vai instalar, montar ou operar uma squad, sem precisar entender o codigo por dentro. Instalacao, passos literais de primeiro uso, valor do ecossistema, sequencia de uso por papel, cerimonias de planejamento, duvidas frequentes.

- [comece-aqui.md](comece-aqui.md), passos literais do zero ate os primeiros cards aprovados, sem explicar o porque.
- [INSTALACAO.md](INSTALACAO.md), passo a passo completo de instalacao, GUI e linha de comando, global e por projeto, mais atualizacao e desinstalacao.
- [guia-do-usuario.html](guia-do-usuario.html), versao interativa publicada, abra num navegador ou peca pro Claude publicar de novo via Artifact, o porque de cada etapa, valor do ecossistema, cerimonias e duvidas frequentes.

## Documentacao tecnica

Pra quem constroi ou audita a Fabrica em si, contrato de agente, fronteira, criterio de fase.

| Documento | Cobre |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Topologia completa, diagrama, tabela de entrada/saida/script por agente da Fabrica |
| [AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md) | Pode ler, pode escrever, pode executar, proibido, por agente da Fabrica e por persona do Produto |
| [PHASE_GATES.md](PHASE_GATES.md) | Criterio de saida de cada fase do roadmap da propria Fabrica, com validador automatico |

Fonte normativa de tudo isso, [specifications/](../specifications/README.md), indice completo de cada correcao e entrega, com evidencia de teste real por SPEC.
