---
id: SPEC-034
titulo: Convivencia entre modelo hub e spokes e modelo de repositorio unico
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-034-convivencia-modelo-repositorio-unico.md (este arquivo)
  - agent/squad-entrevistador.agent.md (a estender, quando fechado, ver SPEC-038)
  - projects/loja-virtual/ (referencia de retrocompatibilidade, nao tocado)
---

## Objetivo

Decidir a relacao entre o modelo hub e spokes e o modelo de repositorio
unico, existente hoje e usado pelo fixture `projects/loja-virtual`, qual
dos dois e o caminho assumido por padrao e qual e o caso especial. Depende
de [SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) pro
contexto e de [SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md) pro
vocabulario.

## Nota de correcao de rumo

A primeira versao desta SPEC propunha o oposto do que ficou decidido
aqui, repositorio unico como padrao, hub e spokes como opcional. O usuario
corrigiu isso diretamente, apontando que a direcao inteira estava errada.
A causa raiz registrada em SPEC-032 e clara, o mercado alvo do produto
opera majoritariamente em microservicos. Manter repositorio unico como
padrao forcaria a maioria real dos usuarios do produto a passar por
fricao extra, uma pergunta ou uma escolha manual, so pra chegar no modelo
que de fato precisam. Pior ainda, qualquer fluxo que caia no padrao errado
por omissao ou ambiguidade erraria pro caso menos provavel. Corrigido
depois de pergunta direta, confirmado pelo usuario, hub e spokes e o
padrao, repositorio unico e o caso especial.

## Decisao

Hub e spokes vai passar a ser o caminho assumido pelo
`squad-entrevistador`, quando essa mudanca for implementada, ainda nao
autorizada por esta SPEC, ver Limites abaixo. A politica decidida agora,
a entrevista deixa de tratar isso como pergunta neutra entre duas opcoes
igualmente provaveis, passa a assumir que o sistema tem mais de um
repositorio de codigo, e oferece repositorio unico como caminho
alternativo explicito, pra quem realmente tem um produto que cabe inteiro
num repositorio so. O agente real, `agent/squad-entrevistador.agent.md`,
continua sem nenhuma mencao a hub, spoke ou repositorio unico ate essa
implementacao acontecer.

Quem tem produto de repositorio unico continua tendo o fluxo de hoje
disponivel, sem nenhuma funcionalidade removida, mas precisa declarar isso
ativamente em vez de simplesmente nao responder uma pergunta sobre
multiplos repositorios. O desenho exato de como essa pergunta e feita, e
qual mecanica de default, ficou pra SPEC-038 especificar em detalhe,
fechado agora na secao "Mecanica da pergunta de default, corrigida pra agente conversacional" daquele
arquivo. Esta SPEC fecha a politica, hub e spokes e o padrao assumido,
repositorio unico e o caso especial declarado.

## Impacto em retrocompatibilidade

`projects/loja-virtual`, fixture de teste do instalador hoje, continua
valido exatamente como esta, nenhum arquivo dele muda por causa desta Fase
6. Nenhuma squad ja instanciada em producao precisa de migracao pra
continuar funcionando. A inversao de padrao afeta so squad nova sendo
montada dai em diante, nunca squad ja existente. `projects/loja-virtual`
passa a ser o exemplo do caso especial, repositorio unico, nao mais o
exemplo do caminho principal.

## Caminho de migracao, squad existente que precisa virar hub

Cenario real, uma squad que ja existe hoje como repositorio unico, e
depois o time decide quebrar o produto em microservicos. Usuario
confirmou que isso entra no escopo da Fase 6 agora, detalhado por
completo mesmo que a implementacao fique pra depois, porque o produto
precisa atender microservicos de verdade, nao so o caso greenfield.
Especificado em detalhe em
[SPEC-043](SPEC-043-migracao-repositorio-unico-para-hub.md).

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `squad-entrevistador` nem em
  `squad-montador`, o desenho exato do fluxo, os outros quatro itens
  ainda em aberto de SPEC-038, continua pendente naquele arquivo.
- Nao especifica migracao de squad existente pra hub em detalhe, isso e
  SPEC-043.

## Criterio de Saida

- Inversao de padrao confirmada pelo usuario, feito.
- Escopo da migracao confirmado dentro da Fase 6, feito, detalhe em
  SPEC-043.
- Mecanica exata da pergunta de default especificada em SPEC-038, feito,
  ver "Mecanica da pergunta de default, corrigida pra agente conversacional" naquele arquivo.

Todos os itens desta SPEC fechados. A politica de convivencia entre os
dois modelos esta completa. Isso nao fecha SPEC-038 inteira, que ainda
tem quatro itens proprios em aberto, so a fatia que esta SPEC dependia
dela.
