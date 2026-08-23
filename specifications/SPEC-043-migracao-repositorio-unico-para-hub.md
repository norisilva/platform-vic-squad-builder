---
id: SPEC-043
titulo: Migracao, squad existente de repositorio unico virando hub e spokes
severidade: planejamento
status: em discovery
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-043-migracao-repositorio-unico-para-hub.md (este arquivo)
  - scripts/squad_migrator.py (novo, quando fechado, nunca migracao a mao)
  - template/.squad/management/LEDGER.jsonl (linha nova de marco de migracao, quando fechado)
---

## Objetivo

Especificar em detalhe completo o caminho de uma squad que ja existe hoje
como repositorio unico virando hub e spokes, cenario que o usuario
confirmou entrar no escopo da Fase 6 agora, mesmo que a implementacao
fique pra depois. Depende de
[SPEC-032](SPEC-032-fundamentos-discovery-microservicos.md),
[SPEC-033](SPEC-033-vocabulario-hub-spoke-servico.md),
[SPEC-034](SPEC-034-convivencia-modelo-repositorio-unico.md),
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md),
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md),
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md) e
[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md), o passo 7 do passo a
passo abaixo roda o validador estendido por essa ultima. E o cenario mais
arriscado de toda a Fase 6, porque mexe em squad real ja em producao, com
historico de ledger e de git que nao pode ser perdido nem reescrito sem
cuidado.

Esta SPEC nao autoriza nenhuma migracao real, nem criacao de
`scripts/squad_migrator.py`.

## Por que este cenario e mais arriscado que montagem nova

Montagem nova, SPEC-038, parte de zero, nada a perder se algo sair
errado, o pior caso e refazer a montagem. Migracao parte de uma squad com
`LEDGER.jsonl` real, historico de handoff real entre personas, possivel
Issue aberta referenciando caminho antigo, e possivelmente commit de
producao acontecendo enquanto a migracao roda. Erro aqui pode corromper
historico que o proprio produto trata como fonte de auditoria, o oposto
do que a doutrina de ledger append only existe pra garantir.

## Problema central, onde `.squad/` e onde o codigo moram hoje

Hoje `.squad/`, `src/` e `tests/` vivem juntos na raiz do mesmo
repositorio. O modelo hub exige que o hub nao tenha codigo de producao
proprio, ver SPEC-032. Migracao precisa separar fisicamente essas duas
coisas que hoje sao uma so, preservando historico git de cada lado.

## Duas estrategias tecnicas levantadas

**Estrategia 1, repositorio antigo vira spoke, hub e novo.** O
repositorio que ja existe, com seu historico de git inteiro, `src/` e
`tests/` inclusos, passa a ser o primeiro spoke, sem precisar de
operacao destrutiva de historico. `.squad/` e removido dele, movido pra
um repositorio hub novo, criado do zero. Vantagem, CI e configuracao do
repositorio antigo continuam apontando pro mesmo remoto, zero
reconfiguracao de pipeline. Desvantagem, o historico de `LEDGER.jsonl` e
de `DOMINIOS.yaml` precisa ser copiado pro repositorio novo, e o
repositorio antigo fica com um `.squad/` fantasma no historico git
antigo, presente em commits passados mesmo depois de removido do HEAD.

**Estrategia 2, repositorio antigo vira hub, codigo extraido pra spoke
novo.** O repositorio que ja existe mantem a identidade de hub, `.squad/`
fica onde sempre esteve, ledger nao precisa ser copiado pra lugar nenhum.
`src/` e `tests/` sao extraidos pra um repositorio novo via `git subtree
split` ou equivalente, preservando o historico de commit desses caminhos
especificos numa arvore de git separada. Vantagem, ledger e dominios nao
se movem, menor risco de corromper a fonte de auditoria. Desvantagem, CI
do codigo precisa ser reconfigurada pra apontar pro remoto novo, e o
comando de split de historico e uma operacao de git avancada, com risco
real de erro se rodada sem teste extensivo antes.

Nenhuma das duas escolhida ainda. Estrategia 1 favorece nao mexer no
historico de codigo, Estrategia 2 favorece nao mexer no historico de
ledger. Ambas tem uma parte do sistema saindo ilesa e a outra saindo
reconstruida, decisao real de trade off, nao tecnica pura.

## Regra dura proposta, ledger nunca e reescrito

Independente da estrategia escolhida, linha de `LEDGER.jsonl` gravada
antes da migracao nunca e editada nem reescrita. Cada linha antiga
descreve corretamente o estado real no momento em que foi gravada, um
handoff que na epoca nao tinha conceito de servico. Depois da migracao,
uma linha marco explicita e adicionada, tipo `tipo: migracao`, registrando
a data e qual estrategia foi usada, e so entradas novas depois dessa linha
marco usam o formato com prefixo de servico de SPEC-035. Mesma disciplina
de nunca mascarar o passado que o proprio ledger ja pratica hoje.

## Passo a passo proposto, alto nivel, estrategia a escolher

1. Squad em modo somente leitura, nenhum commit novo durante a migracao,
   guarda a confirmar como e enforcada.
2. Backup completo do repositorio original antes de qualquer operacao
   destrutiva, nunca a mao, sempre por comando explicito documentado.
3. Execucao da estrategia escolhida, split de historico ou criacao de
   hub novo, via `scripts/squad_migrator.py`, nunca operacao manual de
   git solta.
4. `DOMINIOS.yaml` reescrito com prefixo de servico nos caminhos que
   migraram pro spoke, script dedicado, nunca a mao, mesma disciplina que
   SPEC-035 exige pra squad nova.
5. Linha marco gravada no ledger, conforme regra dura acima.
6. Hook de guarda reinstalado dos dois lados, hub e spoke, conforme
   mecanismo de SPEC-036.
7. `squad_validator.py`, com a extensao de SPEC-040, roda contra o
   resultado antes de liberar escrita de novo, migracao so e considerada
   concluida se o validador passa limpo.
8. Squad sai do modo somente leitura.

## Decisao em aberto, mesma tensao de doutrina que SPEC-038

`scripts/squad_migrator.py`, proposto sob `scripts/`, e Fabrica tocando
squad ja instanciada, mesma tensao contra `docs/ARCHITECTURE.md` linha 77
que [SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md#decisao-em-aberto-tensao-com-a-doutrina-fabrica-versus-produto)
registra pro Fluxo 2, registrar spoke. As duas SPECs precisam fechar essa
tensao junto, na mesma direcao, migracao e registro de spoke sao
primos, os dois tocam hub ja instanciado repetidamente. Nao decidir aqui
sozinho sem coerencia com o que SPEC-038 escolher.

## Perguntas a fechar

- Qual das duas estrategias e a padrao, ou se o `squad_migrator.py`
  pergunta ao usuario qual usar caso a caso.
- Como o modo somente leitura do passo 1 e enforcado de verdade, hook
  adicional bloqueando commit, ou so orientacao documentada que depende
  de disciplina humana.
- O que acontece com Issue do GitHub ou ticket do Jira ja aberto
  referenciando caminho antigo, sem prefixo de servico, precisa de
  atualizacao automatica ou fica como esta, historico tambem imutavel.
- Rollback, se a migracao falhar no meio, existe caminho de voltar pro
  estado anterior, ou o backup do passo 2 e a unica rede de seguranca.

## Limites

- Esta SPEC nao autoriza nenhuma migracao real nem criacao de
  `scripts/squad_migrator.py`.
- Nao escolhe entre Estrategia 1 e Estrategia 2 sem essas perguntas
  respondidas.
- Nao cobre migracao de squad que ja tenta usar hub e spoke de forma
  improvisada antes desta Fase 6 existir, fora de escopo, situacao nao
  suportada.

## Criterio de Saida

- As quatro perguntas acima respondidas.
- Estrategia escolhida entre as duas levantadas, ou terceira estrategia
  registrada se nenhuma servir.
- Passo a passo de oito etapas acima revisado e ajustado pelo usuario,
  virando o contrato definitivo de `scripts/squad_migrator.py` quando a
  implementacao for autorizada.
- Regra dura de ledger nunca reescrito confirmada como aceitavel pelo
  usuario, incluindo o formato exato da linha marco de migracao.
- Decisao em aberto de tensao com a doutrina Fabrica versus Produto
  fechada junto com SPEC-038, na mesma direcao, nao separadamente.
