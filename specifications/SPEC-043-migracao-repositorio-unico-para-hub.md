---
id: SPEC-043
titulo: Migracao, squad existente de repositorio unico virando hub e spokes
severidade: planejamento
status: planejado
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-043-migracao-repositorio-unico-para-hub.md (este arquivo)
  - template/.squad/management/tools/squad_migrator.py (novo, quando fechado, nunca migracao a mao, camada Produto, corrigido de scripts/squad_migrator.py, ver Decisao fechada de tensao de doutrina)
  - template/.claude/skills/migrar-para-hub/SKILL.md (novo, quando fechado, acionado por vic-arch)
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
`template/.squad/management/tools/squad_migrator.py`.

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

## Decisao fechada, Estrategia 2 e o padrao

Fechado, Estrategia 2, repositorio antigo vira hub, codigo extraido pra
spoke novo. Nao decisao tecnica pura, como o paragrafo acima ja registra,
mas o trade off pesa a favor do lado que esta SPEC ja trata como mais
critico. A propria secao "Por que este cenario e mais arriscado que
montagem nova" acima chama o ledger de "fonte de auditoria" cuja
corrupcao e o pior desfecho possivel, e a secao "Regra dura, ledger nunca
e reescrito, confirmada" logo abaixo exige que nenhuma linha antiga de
`LEDGER.jsonl` seja reescrita.
Estrategia 2 deixa `.squad/`, `LEDGER.jsonl` e `DOMINIOS.yaml` inclusos,
exatamente onde sempre estiveram, historico de git intacto, zero risco de
reescrita por construcao. Estrategia 1 exigiria levar esse mesmo
historico pra um repositorio hub novo, copia de conteudo na melhor
hipotese, operacao de extracao de historico de git na pior, aplicada
justamente sobre o ativo que esta SPEC mais protege. O lado que Estrategia
2 sacrifica, historico de codigo levado por `git subtree split` pra um
repositorio spoke novo, e operacao de git mais estabelecida e, se sair
imperfeita, o pior caso e spoke com historico de codigo degradado,
recuperavel por reclone, nunca ledger corrompido.

`squad_migrator.py` aceita uma flag explicita pra forcar Estrategia 1 em
casos onde preservar o historico exato de CI ou deploy do repositorio de
codigo original for mais critico que preservar a localizacao fisica do
ledger, decisao real do dono da squad caso a caso, nunca escolha
silenciosa. Estrategia 2 continua o padrao sem flag nenhuma.

## Regra dura, ledger nunca e reescrito, confirmada

Independente da estrategia escolhida, linha de `LEDGER.jsonl` gravada
antes da migracao nunca e editada nem reescrita. Cada linha antiga
descreve corretamente o estado real no momento em que foi gravada, um
handoff que na epoca nao tinha conceito de servico. Depois da migracao,
uma linha marco explicita e adicionada, tipo `tipo: migracao`, registrando
a data e qual estrategia foi usada, e so entradas novas depois dessa linha
marco usam o formato com prefixo de servico de SPEC-035. Mesma disciplina
de nunca mascarar o passado que o proprio ledger ja pratica hoje.

Confirmada, nao so proposta. Reforcada pela Estrategia 2 ter sido a
escolhida acima, com o hub mantendo a mesma identidade fisica de sempre,
`LEDGER.jsonl` nunca precisa sair do lugar nem ser copiado pra outro
repositorio, entao esta regra dura vira consequencia natural da propria
estrategia, nao so promessa em cima de risco que a estrategia 1 correria
de qualquer forma. Campo `tipo: migracao` soma ao conjunto ja fechado por
`ledger_validator.py`, `TIPOS_VALIDOS = {"handoff", "intervencao",
"barragem", "decisao", "checkpoint"}`, confirmado contra o codigo real,
esse conjunto precisa ganhar `"migracao"` quando a implementacao for
autorizada, registrado aqui pra nao ser esquecido, nao autorizado agora.

## Passo a passo, oito etapas, revisado e ajustado nesta rodada

Estrategia ja fechada acima, Estrategia 2 e o padrao. Local do script
corrigido em todo este passo a passo, `template/.squad/management/tools/squad_migrator.py`,
camada Produto, nunca `scripts/squad_migrator.py`, ver "Decisao fechada,
tensao com a doutrina Fabrica versus Produto" abaixo.

1. Squad em modo somente leitura, nenhum commit novo durante a migracao.
   Enforcado de verdade, nao so orientacao documentada, ver "Decisao
   fechada, enforcamento do modo somente leitura" abaixo.
2. Backup completo do repositorio original antes de qualquer operacao
   destrutiva, nunca a mao, sempre por comando explicito documentado.
3. Execucao da Estrategia 2, `git subtree split` extraindo `{{DIR_SRC}}`
   e `{{DIR_TESTS}}` pro repositorio spoke novo, hub mantem `.squad/` no
   lugar, via `template/.squad/management/tools/squad_migrator.py`,
   acionado por `vic-arch`, nunca operacao manual de git solta.
4. `DOMINIOS.yaml` reescrito com prefixo de servico nos caminhos que
   migraram pro spoke, mais bloco `metadata.spokes.<nome>`, ver SPEC-035,
   script dedicado, nunca a mao, mesma disciplina que SPEC-035 exige pra
   squad nova.
5. Linha marco gravada no ledger, conforme regra dura acima, `tipo:
   migracao`.
6. Hook de guarda reinstalado dos dois lados, hub e spoke, conforme
   mecanismo de SPEC-036.
7. `squad_validator.py`, com a extensao de SPEC-040, roda contra o
   resultado antes de liberar escrita de novo, migracao so e considerada
   concluida se o validador passa limpo.
8. Squad sai do modo somente leitura, hook temporario do passo 1
   removido.

## Decisao fechada, mesma tensao de doutrina que SPEC-038

`scripts/squad_migrator.py`, proposto originalmente sob `scripts/`, seria
Fabrica tocando squad ja instanciada, mesma tensao contra
`docs/ARCHITECTURE.md` linha 77 que
[SPEC-038](SPEC-038-fluxo-montagem-hub-e-spoke.md#decisao-fechada-tensao-com-a-doutrina-fabrica-versus-produto)
registrava pro Fluxo 2, registrar spoke, link corrigido pro nome real da
secao la depois dela fechar, a antiga ficava "decisao em aberto", virou
"decisao fechada". As duas SPECs precisavam fechar essa tensao junto, na
mesma direcao, migracao e registro de spoke sao primos, os dois tocam hub
ja instanciado repetidamente.

Fechada nesta mesma sessao, depois de SPEC-038, mesma resposta, mesma
direcao, segunda saida, reclassificar como operacao de Produto. O script
vira `template/.squad/management/tools/squad_migrator.py`, dentro da
propria squad que esta migrando, nunca `scripts/squad_migrator.py` da
Fabrica. Acionado por `vic-arch`, skill nova `migrar-para-hub`, mesmo
padrao de skill orquestradora gated sob autoridade de persona que
`registrar-spoke` ja fecha em SPEC-038, delega a operacao pro script,
nunca escreve `DOMINIOS.yaml` nem faz `git subtree split` a mao.
`docs/ARCHITECTURE.md` linha 77 nao precisa de edicao, mesma consequencia
que SPEC-038 ja registra, a Fabrica nunca chega a tocar a squad que esta
migrando. Mesma lacuna registrada em SPEC-038 tambem vale aqui, squad ja
em producao antes desta feature existir nao tem caminho automatico pra
ganhar `squad_migrator.py`, ficaria pendente do dono da squad atualizar
`.squad/management/tools/` a mao contra uma copia nova do `template/` ate
existir solucao melhor, mesma pergunta em aberto que SPEC-038 registrou,
nao duplicada aqui, so referenciada.

## Perguntas a fechar

- Qual das duas estrategias e a padrao, ou se o `squad_migrator.py`
  pergunta ao usuario qual usar caso a caso. Fechado, ver "Decisao
  fechada, Estrategia 2 e o padrao" acima, com flag explicita pra forcar
  Estrategia 1 quando o dono da squad decidir caso a caso.
- Como o modo somente leitura do passo 1 e enforcado de verdade, hook
  adicional bloqueando commit, ou so orientacao documentada que depende
  de disciplina humana. Fechado, ver "Decisao fechada, enforcamento do
  modo somente leitura" abaixo.
- O que acontece com Issue do GitHub ou ticket do Jira ja aberto
  referenciando caminho antigo, sem prefixo de servico, precisa de
  atualizacao automatica ou fica como esta, historico tambem imutavel.
  Fechado, ver "Decisao fechada, Issue e ticket antigos" abaixo.
- Rollback, se a migracao falhar no meio, existe caminho de voltar pro
  estado anterior, ou o backup do passo 2 e a unica rede de seguranca.
  Fechado, ver "Decisao fechada, rollback" abaixo.

## Decisao fechada, enforcamento do modo somente leitura

Enforcado de verdade, nao so orientacao documentada.

Correcao de rumo, achada nesta propria auditoria. A primeira versao deste
paragrafo propunha reusar "o mesmo resolvedor de `scripts/pipeline_common.py`
que ja instala hook hoje conforme SPEC-025". Errado, verificado contra o
codigo real, `pipeline_common.py` so e importado por scripts da propria
Fabrica, `scripts/squad_builder.py:24`, `scripts/squad_cards_generator.py:26`
e `scripts/squad_pipeline.py:23`, nunca distribuido pra dentro de
`template/.squad/management/tools/`, onde `squad_migrator.py` mora
segundo o frontmatter corrigido desta SPEC. `squad_migrator.py`, rodando
de dentro da propria squad que esta migrando, nao tem como importar um
modulo que so existe no repositorio `squad-agentic-builder` da Fabrica,
contradiria a propria decisao de reclassificar pra Produto que esta SPEC
acabou de fechar. Alem disso, `instalar_hooks_git` so escreve dois
templates fixos, nunca implementou remocao nem restauracao de hook,
funcao que nao existe em lugar nenhum do codigo hoje, confirmado por
busca.

Corrigido, `squad_migrator.py` implementa esse mecanismo sozinho, sem
importar nada de `scripts/`, mesmo espirito de "arquivo unico copiavel"
que `staging_guard.py` ja documenta hoje pra justificar duplicar
pequenas funcoes em vez de importar modulo irmao, "precisa continuar
copiavel como arquivo unico, squad aninhada sem instanciacao completa e
um cenario real". Passo 1 le o conteudo atual do hook `pre-commit`
existente, se houver, guarda como `.git/hooks/pre-commit.backup-migracao`,
escreve um `pre-commit` novo que bloqueia todo commit sem excecao
enquanto um arquivo sinalizador, `.squad/management/MIGRACAO_EM_ANDAMENTO`,
existir na raiz do repositorio original. Diferente do gate de
`staging_guard.py`, que aceita marcador na mensagem, este hook temporario
nao aceita nenhuma excecao, migracao em andamento significa zero commit
novo, sem excecao humana possivel enquanto o sinalizador existir. Passo 8
remove o arquivo sinalizador e restaura o `pre-commit` original a partir
do backup, ou remove o arquivo por completo se nao havia hook antes,
devolvendo o comportamento exato de antes da migracao comecar.

## Decisao fechada, Issue e ticket antigos

Fica como esta, historico tambem imutavel, mesma disciplina que a regra
dura do ledger ja fecha pra `LEDGER.jsonl`. Issue do GitHub ou ticket do
Jira aberto antes da migracao, referenciando caminho sem prefixo de
servico, nunca tem o corpo original editado retroativamente, reescrever
issue passada seria a mesma violacao de historico que reescrever linha de
ledger. `squad_migrator.py` pode, como melhoria opcional, nao obrigatoria,
adicionar um comentario novo na issue linkando pro caminho novo, nunca
editar o corpo original, mesmo padrao da linha marco do ledger, entrada
nova explicando a mudanca, nunca edicao do que ja existia.

## Decisao fechada, rollback

Backup do passo 2 e a rede de seguranca real pra reverter por completo,
nao existe mecanismo de rollback automatico e transacional no toolset
deste produto hoje, risco aceito e documentado, mesmo padrao de decisao
que SPEC-036 ja usa pro risco de concorrencia do ledger. Mitigacao real,
nao rollback verdadeiro, cada etapa individual do passo a passo, 3 a 7,
aborta e reporta falha explicita antes de avancar pra proxima etapa,
nunca segue silenciosamente com estado parcial, reduzindo a chance real
de precisar do backup completo pra voltar atras. Passo 7 em particular ja
fecha isso, `squad_validator.py` roda contra o resultado antes de liberar
escrita de novo, migracao so e considerada concluida se o validador passa
limpo, qualquer falha ali interrompe antes do passo 8 devolver escrita.

## Limites

- Esta SPEC nao autoriza nenhuma migracao real nem criacao de
  `template/.squad/management/tools/squad_migrator.py` nem da skill
  `migrar-para-hub`.
- Nao cobre migracao de squad que ja tenta usar hub e spoke de forma
  improvisada antes desta Fase 6 existir, fora de escopo, situacao nao
  suportada.

## Criterio de Saida

- As quatro perguntas acima respondidas, feito.
- Estrategia escolhida entre as duas levantadas, ou terceira estrategia
  registrada se nenhuma servir, feito, Estrategia 2, ver decisao acima.
- Passo a passo de oito etapas acima revisado e ajustado, feito. Decidido
  pelo arquiteto com autoridade delegada pelo usuario, "pode seguir a
  sequencia inteira", mesmo padrao de registro honesto de nivel de
  confirmacao que SPEC-033, SPEC-035, SPEC-036 e SPEC-038 ja usam, nao
  revisado termo a termo pelo usuario, vira o contrato definitivo de
  `template/.squad/management/tools/squad_migrator.py` quando a
  implementacao for autorizada.
- Regra dura de ledger nunca reescrito confirmada, feito, incluindo o
  formato exato da linha marco de migracao, `tipo: migracao`, campo novo
  em `TIPOS_VALIDOS` de `ledger_validator.py` quando implementado.
- Decisao de tensao com a doutrina Fabrica versus Produto fechada junto
  com SPEC-038, na mesma direcao, feito, ver "Decisao fechada, mesma
  tensao de doutrina que SPEC-038" acima.

Todos os itens fechados. SPEC-043 muda de `em discovery` pra `planejado`,
plano completo, implementacao ainda nao autorizada.
