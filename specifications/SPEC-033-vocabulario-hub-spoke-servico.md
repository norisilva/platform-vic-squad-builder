---
id: SPEC-033
titulo: Vocabulario e taxonomia, hub, spoke, servico, malha
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-033-vocabulario-hub-spoke-servico.md (este arquivo)
  - docs/ARCHITECTURE.md (a estender, secao de vocabulario nova, quando fechado)
  - docs/AGENT_BOUNDARIES.md (a revisar, termos novos aparecem em fronteira)
---

## Objetivo

Fechar o vocabulario formal da Fase 6 antes de qualquer schema, mecanismo
ou fluxo ser especificado. Depende de [SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md)
pro contexto. SPEC-035, 036, 037 e 038 todas referenciam os termos daqui,
por isso esta SPEC precisa fechar primeiro entre as derivadas.

## Correcao de rumo, titulo formal contradizia o proprio corpo

Achado em auditoria ceptica de segunda camada. O titulo formal desta
SPEC, e a linha correspondente no indice de `specifications/README.md`,
incluiam "malha" como se ja fosse termo decidido, mas a secao "Decisao em
aberto dentro desta SPEC", logo abaixo, trata malha versus sistema como
pendente, e o Criterio de Saida lista isso como item ainda nao fechado. O
proprio documento se contradizia. Corrigido, titulo formal removeu
"malha" ate a decisao fechar de verdade. Decisao fechada agora, ver
"Decisao fechada, malha versus sistema" abaixo, "malha" volta pro titulo
formal.

## Principio seguido

Reaproveitar vocabulario que a doutrina ja tem em vez de inventar termo
novo onde nao precisa. Termo novo so onde o conceito e genuinamente novo.

## Proposta de termos

| Termo | Definicao proposta | Status |
|---|---|---|
| Squad | Continua exatamente o que e hoje, time instanciado, ledger, dominios, guardrails, personas, pra um sistema | Sem mudanca |
| Hub | Apelido curto pro repositorio onde a squad mora, quando o codigo do sistema esta espalhado em mais de um repositorio. Nao e conceito separado de squad, e o repositorio que hospeda a squad quando ela nao mora junto do codigo | Decidido |
| Spoke | Repositorio de codigo registrado numa squad hub, dono do proprio git e da propria esteira de build, sem `.squad/` proprio | Decidido |
| Servico | Nome concreto de um spoke, slug que aparece em `DOMINIOS.yaml`, no ledger e nos cards, mesmo padrao que `metadata.github_repo_slug` ja usa hoje em `DOMINIOS.yaml` | Reaproveitado |
| Malha | Termo pro conjunto inteiro, hub mais todos os spokes registrados | Decidido |
| Montar | Continua o verbo de instanciar uma squad do zero, agora tambem cobre montar um hub, que e uma squad sem codigo de producao proprio | Sem mudanca |
| Registrar | Verbo novo, acao de conectar um repositorio de codigo existente a uma squad hub como spoke. Distinto de montar porque o spoke ja existe, nao e criado pela ferramenta | Decidido |

## Decisao fechada, malha versus sistema

Duas opcoes foram levantadas, `malha`, ecoando malha de servicos, termo
que o mercado alvo em microservicos ja reconhece de imediato, e
`sistema`, mais simples, sem jargao de arquitetura embutido. Fechado,
`malha`, por casar com o vocabulario que o publico alvo real do produto
ja usa no dia a dia. Vale a partir de agora em toda SPEC e documento
desta familia, "hub mais todos os spokes registrados" passa a se chamar
malha.

## Onde este vocabulario se propaga

- `DOMINIOS.yaml` e `LEDGER.jsonl`, campo servico, ver SPEC-035.
- `squad-entrevistador` e `squad-montador`, verbos montar e registrar, ver
  SPEC-038.
- `cards_manifest.json`, campo servico, ver SPEC-039.
- Documentacao tecnica, `docs/ARCHITECTURE.md` e `docs/AGENT_BOUNDARIES.md`,
  ganham secao nova descrevendo os termos, so depois desta SPEC fechar.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `DOMINIOS.yaml`, `LEDGER.jsonl`
  nem em nenhum agente ou skill.
- Nao decide o mecanismo nem o schema, so o nome das coisas.

## Verificacao de colisao

Correcao de rumo, achada em auditoria ceptica de terceira camada, depois
da propria sessao que fechou esta SPEC ser revisada de novo por pedido
explicito do usuario, "revise o que voce fez". A versao anterior desta
secao afirmava "conferido linha a linha... unico caso real, Registrar".
Falso, verificado por busca real no repositorio inteiro fora de
`specifications/`. Existe um segundo caso, `docs/presentation/roteiro-demo-construcao-agent.md`,
linha 64, "Monta a malha de validacao de qualidade especifica do
projeto", usando "malha" no sentido generico comum da palavra em
portugues, conjunto ou tecido de verificacoes de QA, sem nenhuma relacao
com o sentido que esta SPEC acabou de fechar, hub mais todos os spokes
registrados. A alegacao de checagem completa nao tinha me lastro real, so
"Registrar" tinha sido de fato verificado.

Avaliado agora, os dois casos, aceitos sem renomear nem editar o arquivo
de apresentacao. "Registrar spoke" versus "registrar handoff" desambigua
pelo objeto direto. "Malha de validacao de qualidade" versus "malha, hub
mais spokes" desambigua pelo dominio inteiro da frase, um fala de
cobertura de teste, outro de topologia de repositorio, nenhum leitor
confunde os dois em contexto. Mas o metodo de verificacao anterior,
"linha a linha", nao tinha sido executado de verdade pra "malha"
especificamente, so alegado. Corrigido aqui com a busca real feita.

## Criterio de Saida

- Vocabulario decidido pelo arquiteto, com autoridade delegada pelo
  usuario, "faca apenas a proxima spec", nao termo a termo revisado
  pessoalmente pelo usuario. Registrado aqui pra nao superestimar o nivel
  de confirmacao, mesmo cuidado que motivou esta terceira correcao de
  rumo.
- Decisao malha versus sistema fechada, feito.
- Verificacao de colisao, feita de verdade agora, dois casos avaliados,
  nao um.

Todos os itens fechados. Vocabulario formal da Fase 6, a partir de agora,
squad, hub, spoke, servico, malha, montar, registrar, sem mais termo em
aberto.
