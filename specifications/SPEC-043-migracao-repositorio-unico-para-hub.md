---
id: SPEC-043
titulo: Migracao, squad existente de repositorio unico virando hub e spokes
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-20
fase: 6
arquivos_afetados:
  - specifications/SPEC-043-migracao-repositorio-unico-para-hub.md (este arquivo)
  - template/.squad/management/tools/squad_migrator.py (fechado, mesma copia instanciada em fixtures/hub-simulado, fixtures/unico-migrado e projects/loja-virtual, rollback automatico de melhor esforco, hardening de tag e de parsing de DOMINIOS.yaml, ver "Correcao de Rumo, Revisao Ceptica pos-implementacao")
  - template/.claude/skills/migrar-para-hub/SKILL.md (fechado, acionado por vic-arch)
  - template/.squad/management/tools/squad_validator.py (fechado, "migrar-para-hub" registrada em SKILLS_DE_FERRAMENTA)
  - template/.squad/management/tools/ledger_validator.py (fechado, TIPOS_VALIDOS ganha "migracao", ver "Regra dura, ledger nunca e reescrito, confirmada")
  - tests/test_squad_migrator.py (fechado, cobertura unitaria e de integracao dos nove passos mais os tres vetores da Revisao Ceptica)
  - scripts/gerar_fixture_unico_migrado.py e fixtures/unico-migrado/ (fechado, fixture de migracao real ponta a ponta, squad_config.source.json proprio, gerador reproduzivel padrao SPEC-045)
  - tests/test_unico_migrado_atualizado.py (fechado, guarda de desvio permanente do fixture acima)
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
[SPEC-040](SPEC-040-validador-squad-hub-e-spokes.md), o passo 8 do passo a
passo abaixo roda o validador estendido por essa ultima. E o cenario mais
arriscado de toda a Fase 6, porque mexe em squad real ja em producao, com
historico de ledger e de git que nao pode ser perdido nem reescrito sem
cuidado.

Esta SPEC nao autoriza nenhuma migracao real contra squad em producao.
Construcao e teste de `template/.squad/management/tools/squad_migrator.py`
dentro deste repositorio, contra fixture, autorizados numa rodada
posterior, ver "Limites" e "Correcao de Rumo desta rodada" mais abaixo.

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

Correcao de rumo, decisao revista nesta rodada de auditoria tecnica.
Estrategia 1 fica fora do escopo do MVP, sem flag nenhuma pra forcar
alternativa. Ver "Correcao de Rumo desta rodada" mais abaixo pro registro
completo do porque, criterio de saida correspondente ja atualizado.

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

## Passo a passo, nove etapas, revisado e ajustado nesta rodada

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
5. Patch das personas ja instanciadas. `squad_migrator.py` reescreve os
   `SKILL.md` e `agente-*.md` das personas nucleares afetadas pela
   mudanca de topologia, texto do ramo unico ja resolvido na
   instanciacao original vira texto do ramo hub, script dedicado, nunca
   a mao, ver "Decisao fechada, patch das personas instanciadas sem
   depender da Fabrica" abaixo pro mecanismo completo. Sem este passo o
   passo 7 abaixo falha de verdade, achado real desta rodada, nao
   hipotetico.
6. Hook de guarda conferido dos dois lados, spoke recebe instalacao nova
   conforme mecanismo de SPEC-036, hub tem a integridade do proprio hook
   `commit-msg` confirmada em vez de assumida, `.squad/` nunca e tocado
   pela migracao entao esse hook nunca precisa ser reinstalado, so
   sobreviver intacto.
7. `squad_validator.py`, com a extensao de SPEC-040, roda contra o
   resultado antes de liberar escrita de novo, migracao so e considerada
   concluida se o validador passa limpo.
8. Linha marco gravada no ledger, conforme regra dura acima, `tipo:
   migracao`, so depois do passo 7 confirmar validador limpo, nunca
   antes, ordem corrigida nesta rodada, ver "Correcao de Rumo desta
   rodada" mais abaixo.
9. Squad sai do modo somente leitura, hook temporario do passo 1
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
- Como os `SKILL.md` e `agente-*.md` das personas ja instanciadas como
  `unico` ganham o texto do ramo hub sem `squad_migrator.py` poder
  importar nada da Fabrica nem reinstanciar do zero. Fechado, ver
  "Decisao fechada, patch das personas instanciadas sem depender da
  Fabrica" abaixo.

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

**Superada, ver "Correcao de Rumo, Revisao Ceptica pos-implementacao"
mais abaixo.** Registro original preservado aqui pra historico, nao
reflete mais o comportamento real do codigo.

Backup do passo 2 e a rede de seguranca real pra reverter por completo,
nao existe mecanismo de rollback automatico e transacional no toolset
deste produto hoje, risco aceito e documentado, mesmo padrao de decisao
que SPEC-036 ja usa pro risco de concorrencia do ledger. Mitigacao real,
nao rollback verdadeiro, cada etapa individual do passo a passo, 3 a 8,
aborta e reporta falha explicita antes de avancar pra proxima etapa,
nunca segue silenciosamente com estado parcial, reduzindo a chance real
de precisar do backup completo pra voltar atras. Passo 8 em particular ja
fecha isso, `squad_validator.py` roda contra o resultado antes de liberar
escrita de novo, migracao so e considerada concluida se o validador passa
limpo, qualquer falha ali interrompe antes do passo 9 devolver escrita.

## Decisao fechada, patch das personas instanciadas sem depender da Fabrica

Achado real desta rodada, nao registrado nas versoes anteriores deste
arquivo. O passo a passo de oito etapas da versao anterior nunca
mencionava atualizar os `SKILL.md` e `agente-*.md` das personas que ja
foram instanciadas como `unico`. Sem correcao, o passo de validacao final
falha de verdade, nao hipotese, verificado contra o codigo real de
`checar_pontos` em `squad_validator.py`.

**Raiz do problema, confirmada em `scripts/squad_instantiator.py`.** O
instanciador copia os arquivos crus do template pro alvo e so depois
resolve `{{#if_hub}}`/`{{else}}`/`{{/if_hub}}` e troca `{{DIR_SRC}}` e
`{{DIR_TESTS}}` pelos valores reais desta squad. O texto cru com os
marcadores condicionais nunca sobra no disco do alvo, existe so dentro de
`template/` na propria Fabrica. Consequencia direta, `squad_migrator.py`,
rodando de dentro da propria squad ja instanciada, nunca tem acesso ao
texto cru original, e nao pode importar nada de `scripts/` por doutrina,
"Nenhuma persona do produto roda na fabrica", `.agents/rules/fabrica-vs-produto.md`.
Mesma razao que ja levou `staging_guard.py` e `spoke_registrador.py` a
duplicar pequenas pecas de logica em vez de importar da Fabrica.

**Levantamento fechado por busca no template inteiro.** Doze arquivos tem
bloco `{{#if_hub}}` hoje, `vic-arch`, `vic-dev`, `vic-pm`, `vic-biz`,
`vic-qa` em `SKILL.md`, `agente-vic-qa.md`, `agente-vic-reviewer.md`,
`agente-vic-reviewer-guardrails.md`, `guardrails-backend-construtor`
`SKILL.md`, `guardrails-qa-k6` `SKILL.md`, `.squad/README.md` com tres
blocos, `.squad/qa/METODO.md`. Contagem fechada nesta rodada, nao
suposicao.

**Achado favoravel que fecha o mecanismo.** Leitura completa dos doze
blocos mostra que, em todo caso sem excecao, o ramo hub nunca cita
`{{DIR_SRC}}` nem `{{DIR_TESTS}}`, ele troca a frase inteira por uma
versao generica do tipo "codigo da aplicacao vive no repositorio spoke".
O texto final do ramo hub e sempre uma string fixa, sem depender de
nenhum valor especifico da squad sendo migrada.

**Mecanismo.** `squad_migrator.py` carrega uma tabela propria e fechada,
constante Python dentro do proprio arquivo, chave o caminho relativo do
arquivo mais indice de ocorrencia quando o arquivo tem mais de um bloco,
valor um par com o texto exato do ramo unico como ele existe hoje no
template com um placeholder de formatacao no lugar de `{{DIR_SRC}}` e
`{{DIR_TESTS}}`, e o texto exato do ramo hub, esse sem placeholder porque
nunca precisa de um. Mesmo espirito de duplicacao deliberada que
`spoke_registrador.py` ja usa pra `TIPOS_PROJETO_VALIDOS` e pro conteudo
do hook e do `ci.yml`.

Antes de aplicar qualquer patch, o script descobre os valores reais de
`DIR_SRC` e `DIR_TESTS` desta squad lendo o proprio `DOMINIOS.yaml` dela
antes da migracao comecar, a entrada de dominio com dono `vic-dev` sem
codono e `DIR_SRC`, a entrada com dono `vic-qa` e codono `vic-dev` e
`DIR_TESTS`. Essa correspondencia e fixa no schema do template
`DOMINIOS.yaml`, confirmada por leitura direta, funciona pra qualquer
squad `unico` independente do nome real escolhido na entrevista, sem
precisar de nenhum arquivo de configuracao guardado a mais.

Com os valores resolvidos, o script monta a string do ramo unico
esperada completando o placeholder, procura essa string inteira dentro
do arquivo alvo atual, e so troca se achar exatamente uma ocorrencia.
String nao encontrada nenhuma vez, ou encontrada mais de uma vez, aborta
a migracao inteira com `[FALHA]` explicito antes de qualquer escrita
adicional, nunca patch parcial, nunca segue silencioso. Mesma disciplina
que `spoke_registrador.py` ja usa em `escrever_ci_yml` e
`inserir_bloco_metadata_spokes`, nunca escrita as cegas.

**Risco assumido e documentado.** Essa tabela fica presa a versao do
template do momento em que `squad_migrator.py` foi escrito. Se a prosa de
alguma persona mudar depois numa correcao de rumo futura do template, a
tabela precisa de manutencao junto, sob risco de o passo 5 abortar contra
squads migradas depois dessa mudanca. Mesmo acoplamento que ja existe
hoje entre `spoke_registrador.py` e o formato de `DOMINIOS.yaml`, nao e
novidade introduzida por este ponto, e a mesma tensao que a propria
`squad_migrator.py` ja assume ao nao poder importar nada da Fabrica.

## Correcao de Rumo desta rodada

Tres achados de auditoria tecnica sobre o codigo ja escrito de
`squad_migrator.py`, corrigidos nesta rodada antes da suite de testes ser
fechada, decisao do dono do produto pros tres, registrados aqui pra nao
ficarem so em historico de commit.

**Primeiro, DOMINIOS.yaml reescrito sem depender de spoke_registrador.py.**
A auditoria achou que `reescrever_dominios_yaml` reusava
`spoke_registrador.inserir_entradas_dominios` sem adaptacao, funcao
escrita pro Fluxo 2 de SPEC-038 que sempre grava `nome_spoke/src/` e
`nome_spoke/tests/` de forma literal, porque spoke novo registrado do
zero sempre nasce com esses nomes padrao. Migracao e cenario diferente,
a squad original pode ter configurado `DIR_SRC` ou `DIR_TESTS` com nome
diferente na entrevista, `descobrir_dir_src_e_tests` ja le esse valor
real do `DOMINIOS.yaml` da squad, mas o valor descoberto nunca chegava a
ser usado na escrita, o caminho fisico extraido pelo subtree split e o
caminho gravado em `DOMINIOS.yaml` podiam divergir pra qualquer squad com
`DIR_SRC` ou `DIR_TESTS` fora do literal `src/`/`tests/`. Corrigido,
`squad_migrator.py` ganha logica propria de insercao cirurgica de
entradas em `DOMINIOS.yaml`, parametrizada pelos valores reais
descobertos, desacoplada de `spoke_registrador.py` nesse ponto
especifico, mesmo espirito de duplicacao deliberada que ja justifica
este arquivo nunca importar de `scripts/`. Migracao precisa de autonomia
sobre esse trecho porque o cenario que ela resolve e estruturalmente
diferente do Fluxo 2.

**Segundo, ordem entre a linha marco do ledger e o validador final.** A
versao anterior do passo a passo gravava a linha `tipo: migracao, status:
fechado` no passo 6, antes do validador rodar no passo 8. Ledger e append
only, uma linha gravada nunca pode ser removida nem corrigida depois. Se
o validador reprovasse a migracao depois da linha ja gravada, o ledger
ficava com um registro permanente de migracao fechada pra uma migracao
que na verdade falhou, contradizendo a propria razao desta SPEC tratar o
ledger como fonte de auditoria confiavel, mesma doutrina da "Regra dura,
ledger nunca e reescrito" acima. Corrigido, a linha marco so e gravada
depois do validador confirmar sucesso, ultima escrita da migracao antes
do passo 9 devolver a squad pro modo de escrita normal. O passo a passo
acima ja reflete a ordem nova, passo 8 depois do passo 7.

**Terceiro, Estrategia 1 fora do escopo desta release.** A decisao
original registrada acima em "Decisao fechada, Estrategia 2 e o padrao"
previa uma flag explicita pra forcar Estrategia 1 caso a caso. Essa flag
nunca foi implementada, nenhum caminho de codigo de Estrategia 1 existe
em `squad_migrator.py`, so Estrategia 2 via `git subtree split`. Corrigido,
removida do escopo desta release de forma explicita, MVP suporta
estritamente Estrategia 2. Se Estrategia 1 se tornar necessaria no
futuro, entra como SPEC propria, decisao de escopo nova, nunca extensao
silenciosa do fluxo ja fechado aqui.

## Correcao de Rumo, Revisao Ceptica pos-implementacao

Auditoria adversarial rodada depois de `squad_migrator.py` implementado e
testado, `template/.squad/management/tools/squad_migrator.py` como
artefato existente ja funcionando, nao mais so plano. Tres vetores de
risco levantados, os tres confirmados contra o codigo real, os tres
corrigidos nesta rodada antes da suite de testes ser fechada.

**Vetor 1, vazamento de historico pelo `git subtree split`.** Mecanismo
central provou correto, `git fetch` do hub pro spoke usa refspec
explicito das duas branches sinteticas, nunca wildcard, entao nenhuma
branch solta do hub vira ref visivel no spoke. Achado real, os dois
`fetch` nao passavam `--no-tags`, dependendo por acidente da nao colisao
de hash entre commit sintetico do subtree split e tag do monorepo em vez
de garantia escrita, e nenhum check de pos condicao confirmava que o
spoke terminou sem tag nenhuma. Corrigido, `--no-tags` explicito nos dois
`fetch`, check de pos condicao aborta a migracao se achar qualquer tag no
spoke novo, `git gc --prune=now` no spoke depois da limpeza de branch
temporaria como seguro barato contra objeto solto copiado pelo fast path
de fetch local. Falha de limpeza de branch temporaria, antes engolida em
silencio por `permitir_falha=True`, agora vira aviso no relatorio final
em vez de sumir.

**Vetor 2, integridade da limpeza de `DOMINIOS.yaml`.** `_remover_entradas_dominios`
fazia casamento textual exato contra as entradas antigas de `DIR_SRC` e
`DIR_TESTS` sem nunca conferir quantas entradas de fato removeu,
assimetria real contra a vizinha `_flip_topologia_para_hub`, que ja
contava ocorrencia e abortava se `contagem != 1`. `DOMINIOS.yaml` editado
a mao fora do formato de linha exato esperado, aspas em volta do caminho,
comentario colado, indentacao diferente, fazia a funcao devolver o texto
original sem remover nada, em silencio, deixando entrada antiga apontando
pra pasta que o passo 3 ja tinha apagado fisicamente do disco. Corrigido,
mesma disciplina de contagem que `_flip_topologia_para_hub` ja aplicava,
aborta com `[FALHA]` explicito citando o caminho que nao achou.

**Vetor 3, estado zumbi no meio da migracao, achado mais grave dos tres.**
O cenario literal levantado, persona editada a mao no passado quebrando o
casamento exato de `validar_patches_personas`, ja era seguro por
construcao, essa validacao roda antes do modo somente leitura ativar,
falha ali nunca toca em nada. O risco real era mais amplo, qualquer falha
depois do modo somente leitura ja ativo, backup, subtree split,
reescrita de `DOMINIOS.yaml`, instalacao de hook, `squad_validator.py`
reprovando no fim, nao desfazia nada. `except ErroMigracao: raise` so
repropagava o erro, hub ficava travado pra sempre com codigo ja fisicamente
removido, spoke ja criado, `DOMINIOS.yaml` ja reescrito, e nenhum commit
novo permitido nem pra corrigir a mao, prova concreta no proprio teste
`test_migracao_aborta_sem_gravar_ledger_e_mantem_somente_leitura_se_validador_reprovar`
da rodada anterior, que ja documentava e aceitava esse travamento como
comportamento esperado.

Corrigido, rollback automatico de melhor esforco. Hash de `HEAD` do hub
capturado logo apos a arvore de trabalho confirmada limpa, ainda antes do
modo somente leitura ativar. Qualquer excecao que escape do bloco
protegido, `ErroMigracao` ou nao, aciona `_reverter_melhor_esforco`,
`git reset --hard` pro hash capturado desfaz de uma vez so o unico commit
que a migracao faz no hub, o de remocao do codigo extraido dentro de
`criar_spoke_via_subtree_split`, mais qualquer edicao de working tree em
`DOMINIOS.yaml` ou nas personas, nenhuma das duas e commitada pelo proprio
`squad_migrator.py`. Spoke recem criado removido do disco. Modo somente
leitura desativado por completo, hook `pre-commit` original restaurado,
sinalizador `MIGRACAO_EM_ANDAMENTO` removido. Nunca garante sucesso, se o
proprio rollback falhar, a squad continua travada, mas agora a mensagem
final aponta explicitamente pro backup do passo 2 como caminho de
recuperacao manual, em vez de so dizer "resolva a mao". Decisao "Decisao
fechada, rollback" acima superada por este mecanismo, risco antes aceito
como permanente agora mitigado de verdade pro caso comum.

Cobertura de teste nova pros tres vetores em `tests/test_squad_migrator.py`,
`test_migracao_nao_deixa_tag_do_hub_vazar_pro_spoke`,
`test_remover_entradas_dominios_aborta_quando_nao_acha_a_entrada_pra_remover`,
`test_migracao_reverte_automaticamente_e_libera_commit_se_validador_reprovar`,
essa ultima substitui o teste da rodada anterior que so provava o
travamento, agora prova a reversao completa, hub de volta ao commit
anterior, spoke removido, commit novo funcionando de novo depois do
rollback.

## Limites

- Esta SPEC nao autoriza nenhuma migracao real contra squad em producao,
  o escopo autorizado nesta rodada e construir e testar
  `template/.squad/management/tools/squad_migrator.py` e a skill
  `migrar-para-hub` dentro deste repositorio, contra fixture, nunca
  acionar a migracao de verdade fora de um ambiente controlado de teste.
- Nao cobre migracao de squad que ja tenta usar hub e spoke de forma
  improvisada antes desta Fase 6 existir, fora de escopo, situacao nao
  suportada.

## Criterio de Saida

- As cinco perguntas acima respondidas, feito.
- Mecanismo de patch das personas instanciadas fechado sem depender da
  Fabrica, feito, ver "Decisao fechada, patch das personas instanciadas
  sem depender da Fabrica" acima, doze arquivos levantados, tabela de
  match exato com abort alto como guarda contra drift do template.
- Estrategia escolhida entre as duas levantadas, ou terceira estrategia
  registrada se nenhuma servir, feito, Estrategia 2, ver decisao acima.
  Flag pra forcar Estrategia 1 removida do escopo desta release nesta
  rodada, ver "Correcao de Rumo desta rodada", nenhum criterio pendente
  sobre ela, MVP fecha so com Estrategia 2 implementada.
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
plano completo. Construcao e teste de `squad_migrator.py` e da skill
`migrar-para-hub` dentro deste repositorio autorizados nesta rodada, ver
"Limites" acima, migracao real contra squad em producao continua nao
autorizada por esta SPEC.

## Implementacao concluida

`squad_migrator.py` e a skill `migrar-para-hub` construidos e testados
dentro do limite autorizado acima, `tests/test_squad_migrator.py` cobre
os nove passos mais os tres vetores da Revisao Ceptica pos-implementacao,
`fixtures/unico-migrado/` prova a migracao ponta a ponta contra
repositorio git real via `scripts/gerar_fixture_unico_migrado.py`, guarda
de desvio permanente em `tests/test_unico_migrado_atualizado.py` mesmo
padrao de SPEC-041 e SPEC-045. Suite completa, `pytest tests/ -q`, verde.
SPEC-043 muda de `planejado` pra `corrigido`. Migracao real contra squad
em producao continua nao autorizada por esta SPEC, ver "Limites" acima,
sem mudanca nesta rodada.
