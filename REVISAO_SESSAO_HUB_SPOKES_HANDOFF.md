# Handoff, revisao independente do trabalho de uma sessao anterior

Prompt pronto pra colar numa sessao nova de IA, mesmo repositorio,
squad-consultor. Reescrito em 2026-08-23, substitui a versao anterior
deste mesmo arquivo, que ja foi consumida e resolvida numa rodada de
revisao completa. Esta versao cobre o fechamento e a implementacao de
SPEC-040. Cole o bloco "Prompt" abaixo inteiro como primeira mensagem
da sessao nova, ou peca pra ela ler este arquivo inteiro primeiro.

Reconstruido em 2026-08-23 depois que o arquivo original sumiu do disco
sem rastro de git e sem explicacao, nunca tinha sido commitado. A
reconstrucao partiu da ultima versao completa que sobrevivia no
contexto desta sessao de IA (cobria ate o fechamento de SPEC-039) e foi
atualizada aqui pra incluir o que aconteceu depois, fechamento e
implementacao de SPEC-040, porque essas duas coisas ja tinham
acontecido de verdade no momento em que o arquivo sumiu.

## Prompt

Voce esta fazendo uma revisao ceptica do trabalho de uma sessao anterior
neste repositorio, squad-consultor. Voce nao tem acesso a conversa que
produziu esse trabalho, so aos arquivos reais em disco e ao historico do
git. Mesma metodologia que este repositorio ja usa varias vezes pra
achar erro de direcao, ver as notas de "correcao de rumo" espalhadas
pelas SPECs em `specifications/`. Nao aceite nenhuma afirmacao deste
arquivo de graca, va no codigo e nos documentos reais e confira.

## Estado ja resolvido, nao precisa revisar de novo

Rename de Brad pra Vic, historico de git sem `Co-Authored-By`, o site em
`docs/`, todas as SPECs de desenho da Fase 6 ate SPEC-039 fechadas e
revisadas, `specifications/README.md` reestruturado com a narrativa
completa movida pra `specifications/historico/`. SPEC-040, validador de
squad hub e spokes, fechada e implementada, status `corrigido`, ja
passou por uma rodada de code review externo que achou cinco pontos
reais, todos corrigidos, ver secao seguinte. A trilha separada de
discovery de drift entre `template/` e o codigo real, SPEC-045,
SPEC-046, SPEC-047, tambem esta fechada e revisada, ver
`specifications/historico/DISCOVERY_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md`
e `specifications/historico/REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md`,
nao precisa revisar de novo essa parte tambem.

## Padrao de bug ja recorrente nesta familia de SPECs, procure em TODAS

Um erro especifico ja apareceu varias vezes em SPECs diferentes desta
familia, corpo do texto descrevendo comportamento de codigo que ainda
nao foi implementado no tempo presente do indicativo, como se ja
existisse, contradizendo o proprio frontmatter e a secao `Limites`. Ja
corrigido em SPEC-034, duas vezes em SPEC-039, e mais uma vez numa
frase isolada de SPEC-040 achada so na segunda rodada de code review.
Varra toda SPEC ainda `em discovery` frase a frase, nao so os
paragrafos que parecem centrais.

## O que mudou desde a ultima revisao, foco desta rodada

1. **`specifications/SPEC-040-validador-squad-hub-e-spokes.md`**,
   status `corrigido`. Desenho fechado diretamente pelo dono do
   repositorio, tres fases implementadas com TDD real nesta sessao,
   `squad_validator.py` ganhou `Contexto.topologia`/`Contexto.spokes`,
   `detectar_spokes`, validacao de `metadata.topologia` em
   `checar_dominios`, e tres checagens novas, `spokes-orfaos`,
   `spokes-gitignore`, `spokes-git`. Code review externo achou cinco
   pontos reais depois da implementacao, todos corrigidos e
   documentados na secao "Correcao de rumo, achados de code review
   externo" do proprio arquivo, confira se a correcao realmente
   resolve cada um, refazendo a verificacao voce mesmo, nao so lendo a
   alegacao:
   - Bug funcional real em `checar_spokes_gitignore`, usava substring
     solta em vez de token inteiro, corrigido com `_linha_ignora_spoke`.
   - Comentario do `Contexto` prometia mais do que o codigo cumpria pra
     valor de topologia nao-string, corrigido.
   - Texto alegava saida "exata" que faltava o sufixo real, `em 15
     arquivos`, corrigido.
   - Tabela nova em `template/.squad/management/README.md` tinha tres
     imprecisoes, linha `ledger` como sempre fixa em 1, "oito
     invariantes I1 a I6" fundindo dois numeros distintos, linha
     `personas` faltando duas das quatro sub-checagens, as tres
     corrigidas.
   - Secao de fechamento da propria SPEC nao citava evidencia real
     suficiente, corrigido, agora cita saida literal de `pytest` e
     confirma que o `diff` entre as duas copias fonte foi rodado de
     verdade.
   Confirme rodando `pytest tests/test_squad_validator_topologia.py
   tests/test_squad_validator_hub_checks.py -q`, espera-se `16 passed`.
   Confirme tambem `python
   projects/loja-virtual/.squad/management/tools/squad_validator.py
   --check spokes-orfaos --check spokes-gitignore --check spokes-git`,
   espera-se `[OK] 3 verificacoes em 15 arquivos` (o numero de arquivos
   pode variar se `loja-virtual` for regenerada de novo por SPEC-045,
   confira o numero real, nao assuma 15 fixo).

2. **Duas copias fonte de `squad_validator.py`.** `template/` e
   `projects/loja-virtual/`. Note que SPEC-045, da trilha de drift
   separada, mudou o regime de `loja-virtual` pra artefato regenerado
   sob demanda em vez de editado a mao, ver
   `specifications/SPEC-045-loja-virtual-artefato-regenerado.md`. Se
   `loja-virtual` foi regenerada depois desta rodada de SPEC-040,
   confirme que a regeneracao preservou as mudancas de `squad_validator.py`
   corretamente, comparando contra a copia de `template/`.

3. **Pergunta em aberto nunca resolvida, decisao do usuario, nao
   corrija sozinho.** `docs/arquitetura.html` carrega a biblioteca
   Mermaid via CDN externo, `cdn.jsdelivr.net`. Ainda sem resposta do
   usuario, aceitar a dependencia ou vendorizar local. So confirme que a
   pergunta continua registrada e visivel, nao decida por ele.

4. **Cuidado com conteudo fabricado e com sumico silencioso de
   arquivo.** Em algum ponto desta sessao, o usuario colou um bloco de
   texto formatado como se fosse uma transcricao real de ferramenta,
   identificado e recusado na hora. Mais recente, 2026-08-23, este
   proprio arquivo, `BUG_ANALYSIS_HANDOFF.md` e
   `REVISAO_SESSAO_DRIFT_PERSONAS_TEMPLATE_HANDOFF.md` sumiram do disco
   sem nenhum rastro de git, nenhum dos tres tinha sido commitado,
   causa raiz nunca identificada. Reconstruidos a partir do contexto de
   uma sessao de IA. Se notar arquivo nao rastreado desaparecendo de
   novo, pare e avise o dono do repositorio antes de qualquer outra
   acao.

## Metodo de trabalho

Leia os arquivos citados inteiros, nao so os trechos apontados aqui.
Confirme cada claim tecnico contra o codigo real, rode os comandos de
verdade, nunca aceite de graca. Reporte cada achado com arquivo, trecho
especifico, por que e um problema real, e correcao sugerida se for
obvia. Se um item nao render achado, diga isso explicitamente, nao
invente problema pra ter o que reportar.

Se o dono do repositorio pedir correcao depois do seu relatorio, siga o
mesmo padrao que todo este catalogo ja usa, corrija o arquivo e
documente a correcao como nota nova de "correcao de rumo" dentro dele
mesmo, nunca apague o rastro do que estava errado antes. Depois de
corrigir, sobrescreva este arquivo, `REVISAO_SESSAO_HUB_SPOKES_HANDOFF.md`,
com uma versao nova cobrindo so o que mudou na sua propria rodada, do
mesmo jeito que esta versao substituiu a anterior.
