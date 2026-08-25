---
id: SPEC-049
titulo: Excecao de acentuacao para documentacao de usuario final do produto Vic
severidade: planejamento
status: corrigido
descoberto_em: 2026-08-24
fase: 8
arquivos_afetados:
  - specifications/SPEC-049-excecao-acentuacao-doc-usuario-vic.md (este arquivo)
  - docs/index.html, docs/comece-aqui.html, docs/comece-aqui.md, docs/instalacao.html, docs/INSTALACAO.md, docs/guia-do-usuario.html (levam acentuacao, execucao pendente)
  - instalar_gui.py, installer-ui/ (telas e mensagens levam acentuacao, execucao pendente)
  - specifications/, comentario de codigo, ECOSYSTEM_LEDGER.md, docs/ARCHITECTURE.md, docs/AGENT_BOUNDARIES.md, docs/PHASE_GATES.md, docs/arquitetura.html, docs/fronteiras.html, docs/catracas.html (continuam sem acento, categoria engenharia, nenhuma edicao autorizada por esta SPEC)
  - agent/, skills/, prompts/, template/ (fora de qualquer escopo de edicao, ver SPEC-048, mencionados aqui so como estado atual, ja sem acento)
---

## Objetivo

Registrar excecao pontual a regra global do usuario de nunca usar
acento, cedilha ou diacritico ao escrever portugues, regra pessoal do
usuario valida para toda sessao Claude Code na maquina dele, definida em
CLAUDE.md fora deste repositorio. A tarefa pedida ao vivo nesta sessao,
auditar e corrigir falta de acentuacao na documentacao PT-BR do produto
Vic, contradiz essa regra global se aplicada sem excecao explicita.

## Decisao fechada, excecao vale so para documentacao de produto

Tres opcoes levantadas com o usuario. Suspender a regra so para
documentacao do produto. Manter a regra global sem excecao, tratando a
tarefa pedida como revisao de gramatica e clareza, nunca de acentuacao.
Pausar a decisao para confirmar depois.

Fechado, suspender a regra so para documentacao de usuario final do
produto Vic. A regra global continua valendo integralmente para toda
resposta em chat, todo commit, toda mensagem de PR e toda prosa tecnica
interna deste e de qualquer outro repositorio. Esta e uma excecao de
conteudo, nao uma revogacao da regra.

## Decisao fechada, isolamento estrito entre engenharia e usuario final

Decisao executiva de Produto e Arquitetura, fecha a pergunta que esta
SPEC tinha deixado em aberto na primeira versao, `specifications/` entra
ou fica de fora da excecao. Fica de fora, confirmado, junto com o resto
da prosa tecnica interna. Regra final, duas categorias, isolamento
estrito, nunca mistura.

Categoria engenharia, sempre sem acento, cedilha ou diacritico. Cobre
`specifications/` inteiro, comentario de codigo em qualquer linguagem, e
documentacao tecnica de backend, doutrina de arquitetura voltada a quem
opera ou constroi squads, nao a quem so usa o produto final.

Categoria usuario final, sempre com acento padrao PT-BR. Cobre telas do
instalador GUI, `instalar_gui.py` mais o projeto Angular em
`installer-ui/`, arquivo `.html` de saida quando o conteudo real da
pagina e manual de usuario, e manual de usuario em geral, independente
de extensao.

Este proprio arquivo, e as demais SPECs da Fase 8, seguem a categoria
engenharia, escritas sem acento, conforme a propria regra que acabou de
fechar aqui.

## Escopo do que conta como documentacao de usuario final

Resolvido usando o criterio de audiencia real da pagina, nao so a
extensao do arquivo, porque `docs/` tem `.html` dos dois tipos, achado
confirmado lendo o `<title>` e o rotulo de secao de cada pagina antes de
classificar, nunca assumido pela extensao sozinha.

Entra na categoria usuario final, com acento. `docs/index.html`,
`docs/comece-aqui.html` e `docs/comece-aqui.md`, `docs/instalacao.html`
e `docs/INSTALACAO.md`, `docs/guia-do-usuario.html`, telas e mensagens
de `instalar_gui.py` e do projeto Angular em `installer-ui/`, textos de
interface da extensao VicPilot quando o codigo dela existir. Todas essas
paginas linkam pro Guia do Usuario como destino de navegacao e se
descrevem como passo a passo de execucao pro usuario final, nao como
doutrina tecnica.

Fica de fora, sem acento, junto da categoria engenharia. `specifications/`
inteiro, `agent/*.md`, `skills/*/SKILL.md`, comentario de codigo em
qualquer linguagem, `ECOSYSTEM_LEDGER.md`, `docs/ARCHITECTURE.md`,
`docs/AGENT_BOUNDARIES.md`, `docs/PHASE_GATES.md`, e as versoes `.html`
dessas mesmas paginas, `docs/arquitetura.html`, `docs/fronteiras.html`,
`docs/catracas.html`. Verificado nesta SPEC que as tres paginas `.html`
se autodeclaram `<span class="eyebrow">Documentacao tecnica</span>` no
proprio marcado, confirmando que sao a mesma doutrina tecnica das
versoes `.md`, so renderizada em HTML, nao um manual de usuario
diferente. Classificar essas tres pela extensao `.html` sozinha, sem
olhar o conteudo, teria sido erro real, contradizendo o proprio
objetivo de isolamento estrito entre engenharia e usuario final que esta
SPEC acabou de fechar.

Nota de escopo cruzada com SPEC-048, correcao de rumo em duas rodadas
la removeu `agent/`, `skills/`, `prompts/` e `template/` inteiro de
qualquer edicao de nomenclatura, pastas inteiras, nao so a categoria de
acento. Esta secao lista essas pastas como "sem acento" so pra registrar
o estado atual delas, ja sem acento por padrao do repositorio, nunca
como autorizacao de edicao. Nenhuma delas e tocada por SPEC-050 quando a
execucao comecar, independente de categoria de acento.

## Correcao de rumo, regra simplificada e execucao concluida

O usuario interrompeu a primeira tentativa de execucao desta SPEC
porque ela tocou `specifications/` (dois arquivos historicos fora da
Fase 8, corrigidos de volta na hora, revertidos). Apos a correcao, o
usuario reautorizou a execucao com uma regra final mais simples que a
divisao fina registrada acima, `docs/` inteiro leva acento, sem
excecao interna por pagina, e `instalar.py` entra na categoria usuario
final junto de `instalar_gui.py`, confirmado antes por pergunta direta
ao usuario. A divisao fina de `docs/arquitetura.html`,
`docs/fronteiras.html`, `docs/catracas.html`, `docs/ARCHITECTURE.md`,
`docs/AGENT_BOUNDARIES.md`, `docs/PHASE_GATES.md` como "engenharia sem
acento", registrada acima, fica superada por esta regra mais simples,
essas seis paginas tambem levaram acento na execucao real.

Execucao real rodada e concluida nesta sessao sobre cinco alvos,
`README.md` na raiz, `docs/` inteiro (dezesseis arquivos com prosa
em portugues, os tres arquivos tecnicos pequenos e o `docs/README.md`
tambem, so `docs/PHASE_GATES.md` tinha pouco texto), `instalar.py`,
`instalar_gui.py`, `installer-ui/` (`app.html` e `app.ts`). Verificacao
final por busca de palavra comum sem acento (nao, voce, codigo,
usuario, instancia, especifico, etc) rodada depois da execucao,
achados residuais corrigidos, incluindo um caso de verbo "instancia"
que tinha sido deixado como se fosse identificador tecnico em cinco
lugares, e duas paginas com `<meta name="description">` que ficaram
sem acento por inconsistencia entre execucoes paralelas, ambas
corrigidas. `specifications/` fora da Fase 8, `agent/`, `skills/`,
`prompts/`, `template/` conferidos limpos por `git status` depois da
execucao, nenhum tocado.

## Limites

- Esta SPEC ainda nao autoriza nenhuma correcao de acentuacao real nos
  arquivos fisicos, so registra a excecao de regra e o escopo final de
  quais arquivos ela cobre.
- Correcao de acentuacao em si, arquivo por arquivo, fica para a
  execucao de [SPEC-050](SPEC-050-localizacao-en-glossario-manutencao.md),
  que ja pode comecar a etapa 1 agora que o escopo fechou.

## Criterio de Saida

- Excecao de regra fechada com o usuario, feito.
- Isolamento estrito entre engenharia e usuario final fechado pelo
  usuario, feito, `specifications/` confirmado fora da excecao.
- Escopo do que conta como documentacao de usuario final, fechado,
  simplificado depois pra `docs/` inteiro sem excecao interna, ver
  correcao de rumo acima.
- Execucao da auditoria e correcao de acentuacao, feito, cinco alvos,
  `README.md`, `docs/` inteiro, `instalar.py`, `instalar_gui.py`,
  `installer-ui/`, verificado por busca residual depois.

Status `corrigido`. Excecao de regra, escopo e execucao real da
correcao de acentuacao todos fechados nesta sessao.
