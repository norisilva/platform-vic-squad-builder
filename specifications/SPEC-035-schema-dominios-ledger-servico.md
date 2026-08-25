---
id: SPEC-035
titulo: Extensao de schema, DOMINIOS.yaml e LEDGER.jsonl ganham dimensao de servico
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-035-schema-dominios-ledger-servico.md (este arquivo)
  - template/.squad/management/DOMINIOS.yaml (schema a estender, quando fechado)
  - template/.squad/management/LEDGER.jsonl (schema a estender, quando fechado)
  - template/.squad/management/tools/staging_guard.py (dono real da regra de prefixo mais longo vence, ver correcao de rumo abaixo)
  - template/.squad/management/tools/squad_validator.py (checagem estrutural, le DOMINIOS.yaml, ver SPEC-040)
---

## Objetivo

Especificar a extensao de schema que faz `DOMINIOS.yaml` e `LEDGER.jsonl`
reconhecerem que um caminho pode pertencer a um spoke especifico, nao so
a raiz do proprio repositorio. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md) pro modelo de
pasta e de [SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md) pro nome
do campo, `servico`.

## Extensao proposta, DOMINIOS.yaml

Hoje cada entrada de dominio tem `caminho` e `dono`, opcionalmente
`codonos`. Proposta, `caminho` passa a aceitar prefixo de servico quando o
dominio pertence a um spoke, por exemplo

```yaml
dominios:
  - caminho: servico-pagamento/src/
    dono: vic-dev
  - caminho: servico-pagamento/tests/
    dono: vic-qa
    codonos: [vic-dev]
  - caminho: .squad/management/
    dono: vic-arch
```

A regra de prefixo mais longo vence continua identica, agora comparando a
string inteira incluindo o prefixo de servico quando presente. Squad num
repositorio so continua sem prefixo, nenhuma entrada existente precisa
mudar, retrocompativel por construcao.

Correcao de rumo, achada em auditoria contra o codigo real, a primeira
versao desta SPEC atribuia essa regra a funcao `checar_dominios` de
`squad_validator.py`. Errado, `checar_dominios` so faz checagem
estrutural, dono existe no roster, caminho existe no disco, `codonos`
validos, nunca compara prefixo. A regra de prefixo mais longo vence de
verdade mora em `template/.squad/management/tools/staging_guard.py`,
funcoes `carregar_regras`, que ordena por tamanho de prefixo, e
`donos_do_caminho`, que aplica a ordenacao pra decidir dono. Qualquer
extensao desta SPEC pra reconhecer servico precisa mexer em
`staging_guard.py`, nao em `squad_validator.py`, que continua so com
checagem estrutural, agora tambem estendida pra reconhecer o campo novo,
ver [SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md).

Nao decidido ainda, se `servico` vira campo estruturado separado,
`servico: servico-pagamento` mais `caminho: src/`, ou se continua
embutido na propria string de `caminho`. A tabela de vocabulario, ver
SPEC-033, nao define isso, fica pra esta SPEC decidir.

## Extensao proposta, LEDGER.jsonl

Campo `caminhos`, ja existente, array de string, aceita o mesmo prefixo de
servico nas entradas, sem mudanca estrutural no formato da linha JSON.
Nenhum campo novo necessario se a decisao acima for manter o prefixo
embutido na string.

## Decisao em aberto dentro desta SPEC

- Campo `servico` estruturado versus prefixo embutido na string de
  caminho. Fechado, ver "Decisao fechada 1" abaixo.
- Se `metadata.github_repo_slug`, ja existente em `DOMINIOS.yaml`, vira
  lista de slugs, um por spoke registrado, ou se cada spoke ganha o
  proprio bloco de metadata. Fechado, ver "Decisao fechada 2" abaixo.

## Decisao fechada 1, prefixo embutido na string de caminho, nao campo estruturado

`servico` continua embutido como prefixo na propria string de `caminho`,
exatamente como o exemplo original desta SPEC ja mostrava, `caminho:
servico-pagamento/src/`. Nenhum campo `servico` novo e separado entra em
`DOMINIOS.yaml` nem em `LEDGER.jsonl`.

Decisao fechada contra o codigo real, lido por completo antes de decidir,
nao contra suposicao. `staging_guard.py`, dono real da regra de prefixo
mais longo vence conforme a correcao de rumo ja registrada no topo deste
arquivo, trata `caminho` como string opaca nas duas funcoes que importam,
`carregar_regras` ordena as regras so por `len(regra[0])`, e
`donos_do_caminho` compara com `caminho.startswith(prefixo)` quando o
prefixo termina em `/`, ou igualdade exata caso contrario, linhas 106 a
131 do arquivo real. Nenhuma das duas funcoes faz split por segmento nem
espera campo estruturado nenhum. Prefixo de servico embutido funciona com
zero mudanca de codigo em `staging_guard.py`. Campo estruturado separado
exigiria mudar as duas funcoes pra concatenar `servico` mais `caminho`
antes de comparar, complexidade nova sem ganho real.

Achado mais forte, que vira o proprio motivo desta decisao nao poder ser
outra sem quebrar codigo ja em producao. `squad_validator.py`, extensao
real de SPEC-040 ja implementada e testada, `corrigido`, ja trata
`caminho` exatamente como prefixo embutido, sem esperar esta SPEC fechar.
`checar_spokes_orfaos` monta `prefixo = f"{spoke}/"` e testa
`str(entrada.get("caminho", "")).startswith(prefixo)`, linhas 348 a 364.
`checar_spokes_git` extrai `primeiro_segmento = caminho.split("/",
1)[0]`, linhas 398 a 419, exatamente o primeiro segmento do caminho como
nome do spoke. A propria SPEC-040 registra por que, "as tres checagens
desta SPEC leem caminho como string inteira, nunca como campo
estruturado, e nenhuma delas depende de `github_repo_slug`". Escolher
campo estruturado agora contradiria e quebraria as duas checagens reais
que `tests/test_squad_validator_hub_checks.py` ja cobre em verde. O
prefixo embutido nao e so a opcao mais simples, e a unica compativel com
o que o codigo ja tem hoje.

Correcao de rumo, achada nesta propria rodada de fechamento. SPEC-035
continuava `em discovery` alegando essa decisao aberta enquanto SPEC-040,
fechada e implementada antes, ja tinha comprometido o codigo real com a
resposta "prefixo embutido" sem nenhuma das duas SPECs registrar essa
dependencia de volta. Nao houve inconsistencia de comportamento, as duas
sempre apontaram pro mesmo caminho, mas o rastro documental ficou
incompleto por uma rodada. Registrado aqui pra nao repetir.

## Decisao fechada 2, cada spoke ganha bloco proprio de metadata

`metadata.github_repo_slug` continua exatamente como e hoje, string
escalar unica, confirmado nos dois `DOMINIOS.yaml` reais do repositorio
com bloco `metadata`, `template/.squad/management/DOMINIOS.yaml:10` e
`projects/loja-virtual/.squad/management/DOMINIOS.yaml:10`, sempre o slug
do proprio hub, nunca lista. Squad de repositorio unico e o hub sozinho
sem spoke nenhum continuam sem nenhuma mudanca de schema.

Campo novo, `metadata.spokes`, mapa cuja chave e o nome do spoke, o mesmo
identificador que aparece como prefixo em `caminho` e que
`detectar_spokes()` ja devolve hoje lendo o disco, `squad_validator.py`
linhas 107 a 117, conforme SPEC-040. Cada entrada do mapa e um bloco
pequeno de metadata proprio daquele spoke, campo `github_repo_slug`
primeiro, mesmo nome e mesmo formato `dono/repo` que o campo do hub ja
usa, permitindo hub e spoke com donos diferentes no GitHub, caso real que
SPEC-039 ja precisa e ja documentou com exemplo proprio.

Lista simples de slugs foi descartada porque nao carrega vinculo
confiavel entre slug e spoke. `detectar_spokes()` devolve os nomes numa
ordem que depende de `sorted(RAIZ.iterdir())`, correspondencia posicional
entre essa lista e uma lista paralela de slugs quebraria em silencio se
um spoke fosse removido do meio ou a ordem do disco mudasse, o oposto da
disciplina de "nunca falha silenciosa" que o restante do produto segue.
Bloco por spoke, indexado pelo proprio nome, elimina esse risco por
construcao, e abre um lugar natural pra guardar outro campo por spoke no
futuro, por exemplo `tipo_projeto` proprio de um spoke com stack diferente
do resto da squad, risco que SPEC-037 e SPEC-039 ja registraram sem
solucao. Esta SPEC nao resolve esse risco agora, so nota que o schema
fechado aqui nao fecha a porta pra resolver depois.

`metadata.spokes` e metadata pura, nunca fonte de verdade de quais spokes
existem. `squad_validator.py` continua descobrindo spoke por presenca de
`.git` no disco, `detectar_spokes()`, exatamente como SPEC-040 ja fechou,
sem nenhuma mudanca proposta aqui. Um spoke pode existir no disco sem
entrada correspondente em `metadata.spokes`, degradado, qualquer consumo
futuro que precise do `github_repo_slug` daquele spoke, por exemplo
`board_sync.py` de SPEC-039, falha com erro explicito nesse caso, nunca
silencioso, mesmo contrato que SPEC-039 ja fechou pro campo `servico` de
`cards_manifest.json`.

## Exemplo completo, `DOMINIOS.yaml` de squad hub e spokes

```yaml
versao: 1
atualizado_em: "2026-08-23"
metadata:
  version: "1.0"
  last_updated: "auto"
  tipo_projeto: "microservicos"
  github_repo_slug: "acme/hub-squad"
  topologia: "hub"
  board: "github"
  spokes:
    servico-pagamento:
      github_repo_slug: "acme/servico-pagamento"
    servico-catalogo:
      github_repo_slug: "outraempresa/servico-catalogo"
personas:
  - vic-arch
  - vic-pm
  - vic-dev
  - vic-qa
  - vic-reviewer
dominios:
  - caminho: servico-pagamento/src/
    dono: vic-dev
  - caminho: servico-pagamento/tests/
    dono: vic-qa
    codonos: [vic-dev]
  - caminho: servico-catalogo/src/
    dono: vic-dev
  - caminho: .squad/management/
    dono: vic-arch
```

## Exemplo completo, linha de `LEDGER.jsonl` tocando um spoke

Mesmo formato de linha que `template/.squad/management/LEDGER.jsonl:1` e
`projects/loja-virtual/.squad/management/LEDGER.jsonl:1` ja usam hoje,
campo `caminhos` recebendo o mesmo prefixo de servico que `DOMINIOS.yaml`
usa, nenhum campo novo.

```json
{"id":"SQ-010","tipo":"handoff","status":"fechado","de":"vic-dev","para":"vic-qa","data":"2026-08-23","titulo":"Endpoint de reembolso implementado","caminhos":["servico-pagamento/src/reembolso.py"],"ref":"","detalhe":"TDD verde, endpoint POST /reembolsos pronto pra QA."}
```

## Teste implementado e validado, prefixo mais longo com servico envolvido

Contra `staging_guard.py`, nunca contra `squad_validator.py`, conforme a
correcao de rumo ja registrada. `tests/test_staging_guard.py` tem a
fixture `DOMINIOS_HUB_SPOKE` com exatamente estas tres regras, `dono:
vic-dev` pro prefixo `servico-pagamento/src/`, `dono: vic-qa` pro prefixo
mais longo `servico-pagamento/tests/`, e `dono: vic-arch` pro prefixo
`.squad/management/`, sem prefixo de servico. Tres cenarios reais
cobertos, cada um por commit de verdade dentro de um spoke, nao so
chamada direta de `donos_do_caminho`. Primeiro,
`test_hub_e_spoke_commit_cruzando_dominio_sem_marcador_bloqueia`, staged
`servico-pagamento/src/Pagamento.java` e
`servico-pagamento/tests/PagamentoTest.java` juntos, os dois prefixos mais
longos e mais especificos resolvem donos diferentes, vic-dev e vic-qa,
commit cruzando dominio exige marcador de handoff, e
`test_hub_e_spoke_commit_com_marcador_libera` confirma que o mesmo commit
passa com o marcador certo. Segundo,
`test_hub_e_spoke_dominio_unico_passa_sem_marcador`, staged so
`servico-pagamento/src/Pagamento.java`, prefixo mais curto do mesmo
servico, sem `tests/` competindo, dono unico, sem exigir marcador.
Terceiro, `test_hub_sozinho_sem_spoke_continua_funcionando_pos_spec_036`,
staged `.squad/management/outro.txt`, sem prefixo de servico nenhum,
continua resolvendo dono unico, vic-arch, provando que entrada sem
servico convive sem regressao com entrada de spoke, retrocompatibilidade
confirmada por teste, nao so por alegacao.

## Limites

- Esta SPEC nao autoriza nenhuma edicao em `DOMINIOS.yaml`,
  `LEDGER.jsonl` nem em `squad_validator.py`.
- Nao decide quem escreve essas entradas nem quando, isso e SPEC-038.

## Criterio de Saida

- Decisao entre campo estruturado e prefixo embutido fechada, feito,
  prefixo embutido, ver "Decisao fechada 1".
- Decisao se `metadata.github_repo_slug` vira lista de slugs ou cada
  spoke ganha bloco proprio de metadata, fechada, feito, bloco proprio
  por spoke em `metadata.spokes`, ver "Decisao fechada 2".
- Exemplo completo de `DOMINIOS.yaml` de squad hub e spokes escrito,
  feito. Decidido pelo arquiteto com autoridade delegada pelo usuario,
  "pode seguir a sequencia inteira", mesmo padrao de registro honesto de
  nivel de confirmacao que SPEC-033 e SPEC-038 ja usam, nao termo a termo
  revisado pessoalmente pelo usuario.
- Exemplo completo de linha de `LEDGER.jsonl` tocando um spoke escrito,
  feito, mesma ressalva de autoridade delegada acima.
- Teste cobrindo a regra de prefixo mais longo vence com servico
  envolvido, contra `staging_guard.py`, nao contra `squad_validator.py`,
  implementado e verde, ver secao propria acima.

Todos os itens fechados. SPEC-035 fechou como `planejado` e depois como
`corrigido`, formato do campo `servico` implementado e validado contra
`staging_guard.py`, ver secao acima. Destravou o formato exato do campo
`servico` que SPEC-036 e SPEC-037 usaram, e a dependencia que SPEC-039
registrou explicitamente contra esta SPEC no Contrato do campo
`servico`.
