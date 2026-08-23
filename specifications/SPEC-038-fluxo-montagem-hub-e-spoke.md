---
id: SPEC-038
titulo: Fluxo de montagem, montar hub e registrar spoke
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-038-fluxo-montagem-hub-e-spoke.md (este arquivo)
  - agent/squad-entrevistador.agent.md (a estender, quando fechado)
  - agent/squad-montador.agent.md (a estender, segundo fluxo, quando fechado)
  - scripts/squad_builder.py (a estender, fluxo de registro de spoke, quando fechado)
  - scripts/intake_parser.py (pergunta nova de repositorio unico ou hub, quando fechado)
  - prompts/nova-squad.md (campo novo pro formulario, quando fechado)
---

## Objetivo

Especificar os fluxos de montagem que o modelo hub e spokes exige, o
fluxo novo assumido por padrao, montar hub, o fluxo novo de registrar
spoke, e o fluxo existente de repositorio unico, que continua disponivel
como caso especial declarado conforme a politica de SPEC-034. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md),
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) e
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md), que o Fluxo 2 abaixo
cita como o mecanismo real que ele aciona. E a SPEC de
sintese da Fase 6, deliberadamente a ultima do nucleo a fechar porque
depende de todas as anteriores.

## Fluxo 1, montar hub

Fluxo padrao assumido pelo `squad-entrevistador`, conforme a politica
fechada em [SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
hub e spokes e o caminho assumido, nao o caso especial. O alvo nao tem
`src/` nem `tests/` proprios, so `.squad/`, `.claude/` e `.github/`.
`squad-entrevistador` assume multiplos repositorios de codigo por
padrao, e so cai no Fluxo 3, repositorio unico, quando o usuario declara
isso ativamente.

## Fluxo 2, registrar spoke

Fluxo novo, sem equivalente hoje. Alvo e um repositorio de codigo que ja
existe, clonado como subpasta do hub. A acao adiciona entradas em
`DOMINIOS.yaml` pro novo servico, ver SPEC-035, instala o hook de guarda
apontando pro hub, ver SPEC-036, e adiciona o spoke ao `.gitignore` do
hub. Nao cria `.squad/` nem `.claude/` dentro do spoke, o spoke fica sem
configuracao propria por design, ver SPEC-032.

## Fluxo 3, montar squad de repositorio unico, caso especial

Fluxo identico ao `squad-montador` de hoje, sem nenhuma mudanca, so
disparado quando o usuario declara ativamente que o produto cabe inteiro
num repositorio so, conforme a politica de SPEC-034. Nenhum arquivo deste
fluxo muda por causa da Fase 6, incluido aqui so pra deixar explicito que
ele continua existindo e disponivel, agora como caminho declarado, nao
como padrao silencioso.

## Mecanica da pergunta de default, corrigida pra agente conversacional

SPEC-034 fecha a politica, hub e spokes e o padrao, e delega a esta SPEC a
mecanica exata.

Correcao de rumo, achada por mim mesmo antes de mandar esta SPEC pra
revisao externa. A primeira versao desenhava um prompt de estilo
terminal, colchete com letra maiuscula de default, `[H/r]`, caindo
sozinha num valor depois de duas tentativas sem resposta reconhecida,
citando `instalar.py` como precedente. Errado, `instalar.py` e um script
de CLI real, `input()` de verdade, mas `squad-entrevistador` nao e isso,
e um agente conversacional, ver `agent/squad-entrevistador.agent.md`, que
conduz a entrevista em linguagem natural. Esse mesmo agente ja tem regra
propria e inegociavel pra ambiguidade, secao "Entrevista Classica", campo
Alvo e campo Tipo, "Voce NUNCA inventa nem assume esses valores... repita
a pergunta ate obter". Um mecanismo de default silencioso pra hub versus
repositorio unico contradiria essa regra dentro do proprio agente que
teria que executa-lo.

Corrigido, a pergunta nova entra na Entrevista Classica com o mesmo
tratamento que Alvo e Tipo ja tem hoje, nunca assumida sozinha, sempre
respondida de forma explicita antes de prosseguir, nenhum default
silencioso. O que muda, em relacao a uma pergunta neutra, e so o
enquadramento, nao o mecanismo de confirmacao.

Achado numa segunda camada de revisao, a versao anterior desta secao
apresentava a pergunta solta, sem o mesmo formato de item de lista que as
seis perguntas reais do agente ja usam, `Campo: "texto da pergunta"
(vira {{VARIAVEL}})`, e sem declarar variavel de template. Corrigido,
entra como setima pergunta, mesmo formato,

> `Topologia: "Esse sistema e composto por varios repositorios de codigo,
> um hub mais spokes, ou tudo mora num repositorio so?" (vira
> {{TOPOLOGIA_REPOSITORIO}}, somente um destes valores literais, hub ou
> unico)`

Formulada assumindo multiplos repositorios como o caso normal, nao uma
pergunta binaria sim ou nao. Se a resposta vier ambigua ou nao trouxer um
dos dois valores literais exatos, `hub` ou `unico`, `squad-entrevistador`
repete a pergunta ate obter, mesma disciplina que Alvo e Tipo ja aplicam,
nunca decide sozinho. A frase cabecalho "Regra inegociavel para Alvo e
Tipo" no arquivo real do agente precisa virar "Regra inegociavel para
Alvo, Tipo e Topologia" quando esta SPEC for implementada, cobrindo os
tres campos pelo nome, nao so os dois originais.

Caminho do formulario, `Entrevista por Formulario` no agente, disparada
quando a mensagem ja vem com `SQUAD_FORM_INICIO`, recebe a mesma garantia
que o caminho conversacional, nao um tratamento a parte. `prompts/nova-squad.md`
ganha o campo `topologia_repositorio` na lista de sete, com o mesmo
comentario de valores literais aceitos que `board` e `tipo_projeto` ja
tem hoje, `hub` ou `unico`. `scripts/intake_parser.py` valida esse campo
contra essa lista fechada e produz `PENDENTE: topologia_repositorio
(vazio)` ou `PENDENTE: topologia_repositorio (invalido, ...)`, mesmo
padrao exato que os campos `board` e `tipo_projeto` ja tem hoje,
confirmado contra o codigo real de `intake_parser.py`, nunca um
mecanismo novo so pra este campo. Nenhum default silencioso em nenhum
dos dois caminhos, formulario ou conversa.

Este mecanismo fecha o terceiro item do Criterio de Saida de
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md). Os outros
itens desta propria SPEC-038, perguntas a fechar, tensao de doutrina,
contrato de entrada e saida, exemplo passo a passo, continuam em aberto,
esta secao fecha so a mecanica de default, nao a SPEC inteira.

## Decisao em aberto, tensao com a doutrina Fabrica versus Produto

Achado em auditoria ceptica, `docs/ARCHITECTURE.md` linha 77 registra que
a Fabrica escreve a squad inicial no disco e depois nunca mais toca esse
repositorio, "sem volta pra Fabrica exceto quando o humano decide rodar
squad-reviewer-setup ou squad-qa-setup de novo". Duas excecoes nomeadas,
nada alem disso. O Fluxo 2 desta SPEC, registrar spoke, e uma acao da
Fabrica tocando um hub ja instanciado, potencialmente dezenas de vezes ao
longo da vida do hub, sem ser nenhuma das duas excecoes ja nomeadas.
[SPEC-043](SPEC-043-migracao-repositorio-unico-para-hub.md) tem a mesma
tensao, com `scripts/squad_migrator.py` proposto sob a mesma pasta
`scripts/` da Fabrica.

Duas saidas possiveis, nenhuma escolhida ainda.

- Estender a lista de excecoes nomeadas em `docs/ARCHITECTURE.md`,
  registrando "registrar spoke" e "migrar squad pra hub" como terceira e
  quarta excecao explicitas, com a mesma justificativa que as duas
  primeiras ja tem, operacao estrutural de instanciacao, nao operacao de
  produto.
- Reclassificar o Fluxo 2 como operacao da camada Produto, um script ou
  skill dentro de `template/.squad/management/tools/`, acionado por
  `vic-arch` em vez de por um agente da Fabrica, o que quebraria a regra
  de que a Fabrica e quem instancia estrutura, nao a squad em operacao.

Nenhuma das duas SPECs afetadas assume uma resposta, esta secao existe
pra garantir que a tensao nao fique silenciosa, mesmo erro que ja
aconteceu uma vez nesta familia com o padrao de repositorio unico.

## Perguntas a fechar

- `squad-montador` ganha um segundo agente dedicado, tipo
  `squad-registrador`, ou continua um agente so com dois modos.
- Ordem obrigatoria, hub precisa existir antes de qualquer spoke ser
  registrado, o que acontece se alguem tentar registrar spoke contra uma
  pasta que nao e hub.
- Quantos spokes minimos e maximos por hub, se existe limite ou e
  ilimitado, considerando a escala de dezenas de repositorios que o
  usuario projetou no discovery.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `squad-entrevistador`,
  `squad-montador` nem `squad_builder.py`.
- Nao substitui o fluxo de repositorio unico existente, que continua
  identico conforme SPEC-034.

## Criterio de Saida

- As tres perguntas acima respondidas. Em aberto.
- Mensagem exata da pergunta de default do Fluxo 1 versus Fluxo 3,
  incluindo o que acontece se a resposta vier vazia ou ambigua. Fechado,
  ver "Mecanica da pergunta de default" acima, decidido pelo arquiteto
  com autoridade delegada pelo usuario, nao revisado termo a termo por
  ele.
- Decisao em aberto de tensao com a doutrina Fabrica versus Produto
  fechada, uma das duas saidas escolhida, ou terceira saida registrada.
  Em aberto.
- Contrato de entrada e saida de cada fluxo escrito, mesmo formato que
  `docs/ARCHITECTURE.md` ja usa pra entrada, saida e script delegado por
  agente. Em aberto.
- Exemplo passo a passo completo, do zero ate um hub com dois spokes
  registrados, escrito e revisado pelo usuario antes de qualquer
  implementacao comecar. Em aberto.

Status desta SPEC continua `em discovery`, so o item da mecanica de
default fechou, os outros quatro seguem pendentes.
