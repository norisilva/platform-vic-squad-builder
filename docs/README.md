# Indice de Documentacao

Dois publicos, dois tipos de documento. Nao misture.

## Guia do usuario

Pra quem vai montar ou operar uma squad, sem precisar entender o codigo por dentro. Valor do ecossistema, sequencia de uso por papel, cerimonias de planejamento, duvidas frequentes.

- [guia-do-usuario.html](guia-do-usuario.html), versao interativa publicada, abra num navegador ou peça pro Claude publicar de novo via Artifact.

## Documentacao tecnica

Pra quem constroi ou audita a Fabrica em si, contrato de agente, fronteira, criterio de fase.

| Documento | Cobre |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Topologia completa, diagrama, tabela de entrada/saida/script por agente da Fabrica |
| [AGENT_BOUNDARIES.md](AGENT_BOUNDARIES.md) | Pode ler, pode escrever, pode executar, proibido, por agente da Fabrica e por persona do Produto |
| [PHASE_GATES.md](PHASE_GATES.md) | Criterio de saida de cada fase do roadmap da propria Fabrica, com validador automatico |
| [INSTALACAO.md](INSTALACAO.md) | Passo a passo de instalacao, GUI e linha de comando, global e por projeto |

Fonte normativa de tudo isso, [specifications/](../specifications/README.md), indice completo de cada correcao e entrega, com evidencia de teste real por SPEC.
