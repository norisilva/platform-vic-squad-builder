---
id: SPEC-004
titulo: documentacao operacional afirma hook de git ativo que nunca existe, e a excecao de fronteira de dominio do ArchUnit nao tem sanção mecanica real
severidade: alto
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-18
arquivos_afetados:
  - template/.squad/README.md (linhas 32, 148 a 152, 155 a 156, 162)
  - template/.claude/skills/guardrails-backend-construtor/SKILL.md (linha 27, precedente SQ-001)
  - template/.squad/management/tools/staging_guard.py (funcao donos_do_caminho e checagem de intersecao)
  - template/.squad/management/tools/squad_validator.py (GLOBS_ESCANEADOS, linha 26, nunca cobre src/ nem tests/)
  - scripts/squad_instantiator.py e scripts/squad_pipeline.py (nenhum estagio instala hook)
---

## Sintoma

`template/.squad/README.md` linha 32 chama os hooks de pre-commit de
"os unicos executaveis sempre presentes". Linhas 148 a 152 descrevem
como fato ativo que "a guarda de staging, hook de commit-msg, reprova
sem o marcador" e que `squad_validator.py` "roda como hook de
pre-commit e como step bloqueante do quality gate". Seis linhas depois,
linha 162, o mesmo arquivo admite que os hooks se instalam com
`python -m pre_commit install` e que nesta maquina o executavel
pre-commit nao esta no PATH.

Busca completa no repositorio, `.git/hooks/` so tem os arquivos
`.sample` padrao do git, `core.hooksPath` vazio em toda squad
instanciada, nenhum `.github/workflows/` em nenhuma squad, nenhuma
referencia a hook em `instalar.py` nem `instalar_gui.py`. Nenhum
estagio de `squad_pipeline.py` nem de `squad_instantiator.py` instala
hook. Confirmado, nenhuma squad instanciada hoje no repositorio,
template, squad-echo, projects, scratch, tem hook ativo.

A excecao sancionada de fronteira de dominio, escrita da classe
ArchUnit dentro de `src/test/java/` pelo agente
`agente-brad-reviewer-guardrails`, do dominio `.squad/code_review/`,
depende inteiramente desse mecanismo desligado por padrao para ter
qualquer sanção real. Mesmo hipoteticamente instalado, `staging_guard.py`
so bloqueia se o commit misturar os dois dominios no mesmo `git add`, e
a propria doutrina do repositorio instrui "commit por dominio", que
evita exatamente esse cenario, entao na pratica recomendada o guard
nunca veria o cruzamento de qualquer forma. `squad_validator.py` nunca
escaneia `src/` nem `tests/`, sua lista fixa em GLOBS_ESCANEADOS e so
arquivo de governanca, entao mesmo com hook ativo ele nao notaria a
classe ArchUnit.

O precedente SQ-001, citado em `guardrails-backend-construtor/SKILL.md`
linha 27 como justificativa, e analogia fraca. SQ-001 e bootstrap unico
de projeto vazio, `de brad-arch para brad-pm`, antes de qualquer dono
ter conteudo ativo. O caso do ArchUnit e escrita recorrente em
territorio ja ocupado por `brad-dev`, e nenhuma squad real do
repositorio tem hoje uma segunda entrada de ledger que exercite essa
excecao de fato.

Bug adicional encontrado no teste pratico, `staging_guard.py`, quando
rodado dentro de uma squad instanciada que nao e sua propria raiz git,
por exemplo qualquer squad de teste deste repositorio, aninhada dentro
do repositorio `squad-consultor`, recebe de `git diff --cached
--name-only` caminhos relativos a raiz real do repositorio, que nunca
batem com os prefixos de `DOMINIOS.yaml`. O resultado e uma mensagem de
erro generica, "caminho sem dono", diferente e mais confusa do que o
problema real de cruzamento de dominio.

## Causa raiz

A documentacao descreve o estado desejado do sistema como se fosse o
estado atual, sem marcar a instalacao do hook como pre requisito nao
automatizado. A pipeline deterministica de instanciacao nunca cobre
esse passo.

## Comportamento esperado

A documentacao deve descrever com precisao o que esta ativo por
padrao versus o que exige acao manual do operador. A excecao de
fronteira de dominio do ArchUnit deve depender de um mecanismo que de
fato roda, ou a documentacao deve deixar de chamar essa excecao de
"sancionada" ate que exista sanção mecanica real.

## Plano de correcao

1. Reescrever `template/.squad/README.md` linhas 32, 148 a 152 e 155 a
   156 para deixar explicito, na primeira mencao, que o hook de
   pre-commit exige `python -m pre_commit install` manual, e que nenhum
   estagio da pipeline instala isso automaticamente hoje.
2. Decidir entre duas rotas e documentar a escolhida. Rota A, adicionar
   um estagio de instalacao de hook em `squad_pipeline.py`, tornando o
   mecanismo realmente ativo por padrao em toda squad nova. Rota B,
   manter manual mas reescrever `guardrails-backend-construtor/SKILL.md`
   linha 27 para nao chamar a excecao de "sancionada", e sim de
   "registrada no ledger, sem imposicao mecanica ativa por padrao".
3. Corrigir o bug de caminho relativo em `staging_guard.py` para
   resolver contra a raiz da squad instanciada, nao contra a raiz do
   `.git` fisico, cobrindo o caso comum de squad instanciada dentro de
   um monorepo ou de um ambiente de teste aninhado.
4. Se a Rota A for escolhida, adicionar `src/` e `tests/` a cobertura
   de `squad_validator.py` quando existir uma classe ArchUnit gerada
   por guardrail, cruzando com o campo `caminhos` da linha de ledger
   correspondente, para o validador conseguir de fato notar e conferir
   esses arquivos.
5. Revisar `staging_guard.py` para o cenario de commit por dominio
   separado, decidir se a checagem deve exigir marcador `[handoff]` na
   mensagem de commit sempre que o diff tocar um caminho fora do
   dominio nativo do autor, mesmo em commits separados, comparando
   contra o campo `caminhos` da ultima linha de ledger relevante.

## Criterios de aceitacao

- README nao afirma nada sobre hook ativo sem qualificar o pre
  requisito na mesma frase.
- Teste automatizado cobrindo `staging_guard.py` rodando de dentro de
  uma squad instanciada aninhada, confirmando deteccao correta do
  cruzamento de dominio, sem cair no erro generico de caminho sem dono.
- Documentacao final concorda entre `template/.squad/README.md` e
  `guardrails-backend-construtor/SKILL.md` sobre o real status
  mecanico da excecao de fronteira do ArchUnit.
- Se a Rota A for escolhida, `squad_pipeline.py --sync dry` numa squad
  nova termina com hook instalado e verificavel via `git config
  core.hooksPath` ou equivalente.

## Resolucao

Rota A escolhida pelo usuario, criar o hook de verdade em vez de so
corrigir a documentacao pra baixo. Mecanismo escolhido entre as duas
opcoes levantadas, hook nativo escrito pela propria pipeline, sem
depender do pacote `pre-commit`, alinhado ao principio que o proprio
README ja declarava, "so garante git e python".

Implementado via TDD. `scripts/squad_pipeline.py` ganhou o estagio
`install_hook`, entre `instantiate` e `verify`, funcao
`instalar_hooks_git`. Grava dois arquivos, nao um so, achado durante a
propria implementacao, `squad_validator.py` roda como `pre-commit`, sem
argumento, mas `staging_guard.py` le a mensagem do commit via
`ler_mensagem(argumentos)`, que espera o caminho do arquivo de mensagem
em `$1`, contrato exclusivo do hook `commit-msg`, `pre-commit` roda
antes da mensagem existir. Bundlar os dois no mesmo `pre-commit`, como
a primeira versao desta correcao fez, quebraria silenciosamente o
escape hatch `[handoff]`, `staging_guard.py` sempre veria mensagem
vazia. Corrigido antes de fechar o SPEC, `pre-commit` roda so
`squad_validator.py`, `commit-msg` roda `staging_guard.py "$1"`.

Alvo sem `.git` na raiz no momento da instanciacao e pulado sem falhar
a pipeline. Hook ja existente no alvo que nao carrega o marcador
`# Gerado por scripts/squad_pipeline.py, estagio install_hook.` nunca e
sobrescrito, cada um dos dois arquivos avaliado independente.

Corrigido tambem o bug de caminho relativo em `staging_guard.py`,
funcao nova `caminhos_relativos_a_squad`, normaliza a saida de
`git diff --cached --name-only` contra `git rev-parse --show-toplevel`
antes de comparar com `DOMINIOS.yaml`, cobre o caso de squad aninhada
sem `.git` proprio.

Testes novos, TDD com vermelho confirmado antes do verde em ambos os
casos. `tests/test_pipeline_e2e.py`, quatro testes de instalacao mais
um teste que deixa o `git` real rodar os hooks instalados, `git add` e
`git commit` de verdade, com e sem marcador `[handoff]`, a prova mais
forte contra a classe de bug do hook trocado. `tests/test_staging_guard.py`,
arquivo novo, cinco testes, dois confirmam que o comportamento antigo
continua intacto quando a squad e a propria raiz git, tres cobrem
squad aninhada, dois deles verificados vermelhos contra o codigo antigo
antes da correcao, terceiro confirma que caminho de outro projeto no
mesmo monorepo e ignorado, fora da arvore da squad.

Documentacao trazida pra bater com a realidade nova, `template/.squad/README.md`
tabela de limitacoes, secao de disciplina de git e secao 9 de validacao
mecanica, mais `guardrails-backend-construtor/SKILL.md` linha 27,
reescrita pra descrever o mecanismo real de hoje em vez de manter a
comparacao fraca com o precedente SQ-001 identificada na investigacao
original.

`pytest tests/ evals/tests -q`, 140 passaram, contra 127 antes desta
correcao. Instanciacao real com `git init` previo confirmou os dois
hooks gravados e `squad_validator.py` continuando 8 verificacoes
limpas.

### Escopo deliberadamente deferido

Dois itens do plano original, passos 4 e 5, ficam de fora desta
correcao por decisao consciente, nao esquecimento, mesmo padrao de
"Decisao de escopo" usado no SPEC-002.

`squad_validator.py` continua sem escanear `src/` nem `tests/`, entao
ele nao confirma por si so que uma classe ArchUnit gerada por guardrail
foi de fato escrita nem que ela bate com o campo `caminhos` da linha de
ledger correspondente. Hoje quem fecha esse circulo e checagem manual
do orquestrador no relatorio do agente, nao mecanica.

`staging_guard.py` continua sem detectar cruzamento de dominio quando
os commits vem separados por dominio, a disciplina recomendada nesta
squad. Desenhar isso direito exige decidir como comparar um commit
novo contra o campo `caminhos` de uma linha de ledger antiga sem
bloquear pra sempre qualquer edicao futura legitima naquele mesmo
arquivo, decisao de design que merece SPEC propria depois que existir
um caso real de squad usando a excecao do ArchUnit em producao pra
testar contra, nao especulacao agora. Registrado como item de backlog
em [specifications/README.md](README.md).

## Revisao da correcao

Autorevisao ceptica numa segunda passada, mesmo padrao do SPEC-001.
Achei dois pontos reais, um deles serio o bastante pra virar bug fix
antes de fechar o SPEC, nao so nota.

Primeiro ponto, achado durante a propria implementacao inicial, ja
descrito na secao "Resolucao" acima, `staging_guard.py` preso no hook
`pre-commit` errado, sem acesso a mensagem do commit, quebraria o
escape hatch `[handoff]` em silencio. Corrigido antes mesmo do primeiro
commit desta correcao.

Segundo ponto, achado so na revisao, depois do primeiro ciclo verde.
`instalar_hooks_git` escrevia sempre em `target_dir/.git/hooks`,
assumindo esse caminho fixo. Duas consequencias reais.

Empresa que centraliza hooks via `git config core.hooksPath`, cenario
plausivel exatamente no publico deste produto, que ja se declara feito
pra conviver com politica corporativa, teria o hook gravado num lugar
que o git dela nunca olha. `[install_hook] instalado` reportaria
sucesso, mas o hook nunca dispararia de verdade, sucesso falso.

Tentativa ingenua de resolver isso so confiando em
`git rev-parse --git-path hooks` sem checagem adicional criaria um
problema pior. Quando a squad esta aninhada sem `.git` proprio, dentro
de um monorepo maior por exemplo, esse comando resolve contra o
repositorio de FORA, escrevendo no hook do monorepo inteiro, nao so
desta squad, hijack de hook de projetos vizinhos que nada tem a ver com
esta squad. Isso seria um bug novo, mais serio que o original, silencioso.

Corrigido com `_resolver_hooks_dir_do_alvo`, que primeiro confirma via
`git rev-parse --show-toplevel` que o alvo E a propria raiz do
repositorio antes de perguntar o caminho real do hook, preservando a
propriedade de seguranca original, nunca escrever fora da arvore da
squad, e ganhando suporte a `core.hooksPath` e a worktree, `.git` como
arquivo em vez de diretorio, de brinde, porque `--show-toplevel` e
`--git-path` sao os dois cientes de worktree nativamente.

TDD nos dois achados da revisao. `test_install_hook_respeita_core_hookspath_configurado`,
vermelho confirmado contra o codigo da primeira versao, hook aparecia
em `.git/hooks/pre-commit` em vez do caminho customizado.
`test_install_hook_nao_escreve_no_repo_de_fora_quando_squad_aninhada_sem_git_proprio`,
ja passava antes, mantido como trava de regressao pra essa propriedade
de seguranca especifica sobreviver a qualquer redesenho futuro do
resolvedor de hooks.

Testes finais depois da revisao, 15 em `test_pipeline_e2e.py`, 5 em
`test_staging_guard.py`, 142 na suite total do repositorio. Bytes dos
dois hooks conferidos a mao, `xxd`, LF puro, sem CR, sem BOM, shebang
`#!/bin/sh` intacto.
