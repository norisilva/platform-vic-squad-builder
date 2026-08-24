---
name: registrar-spoke
description: Registra um spoke novo dentro de um hub ja instanciado, adicionando entradas em DOMINIOS.yaml, instalando o hook de guarda apontando pro hub, ajustando o .gitignore e gravando o ci.yml do spoke apontando pro guardrail generico do hub. Executa somente sob autoridade da persona vic-arch, dona da arquitetura e do .squad/management/. Invocar somente por /registrar-spoke ou mencao direta ao nome. Nunca ativar por inferencia de palavra-chave.
author: squad-agentic-builder
version: 1.0.0
---

# Registrar Spoke

Esta skill nao adota persona. A sessao principal atua sob autoridade de
vic-arch, ja ativa quando esta skill roda, e administra o ledger. A
operacao deterministica vive em
`.squad/management/tools/spoke_registrador.py`, SPEC-038, Fluxo 2.

## Regra de autoridade

Esta skill executa somente sob autoridade da Vic. Se vic-arch nao esta
ativa na sessao e o usuario nao autorizou em nome dela, nao registre
nenhum spoke, informe a exclusividade de arquitetura.

## Quando rodar

So depois que o Fluxo 1 ja montou o hub, `metadata.topologia: hub` em
`.squad/management/DOMINIOS.yaml`, e o repositorio do servico ja foi
clonado como subpasta direta do hub, com `.git` proprio. Fluxo 2 nunca
cria hub nem clona repositorio, so registra um spoke que ja existe no
disco.

## Protocolo de orquestracao

1. Se o caminho do spoke ou o nome do servico nao vieram explicitos na
   mensagem do usuario, pergunte os dois, nunca assuma, mesma disciplina
   de "nunca inventa nem assume esses valores" que `squad-entrevistador`
   ja segue pros campos Alvo e Tipo. `github_repo_slug` e `tipo_projeto`
   sao opcionais, o spoke pode nascer so local sem bloquear o registro,
   pergunte uma vez cada, siga sem eles se o usuario nao souber ainda.
   `tipo_projeto`, quando informado, precisa ser um destes valores
   fechados, `python_backend`, `java_backend`, `typescript_backend`,
   `typescript_frontend`, `go_backend`, `outro`, SPEC-037.
2. Rode
   `python .squad/management/tools/spoke_registrador.py --caminho <nome> [--github-repo-slug <dono/repo>] [--tipo-projeto <tipo>]`.
   Voce nunca escreve `DOMINIOS.yaml`, `.gitignore` nem `ci.yml` a mao,
   toda escrita passa pelo script, mesma disciplina que `guardrails-setup`
   ja documenta pros renderers.
3. Saida `[FALHA]` na primeira linha, nada foi gravado, leve o motivo ao
   usuario e pare aqui. Ordem obrigatoria mais comum, hub ainda nao
   montado ou spoke ainda nao clonado com `.git` proprio.
4. Saida com `[OK]` e a validacao final do `squad_validator.py` fechando
   sem falha, atribua o proximo id livre, maior SQ existente mais um,
   grave por append no ledger, ASCII puro, terminada em LF. Tipo
   `estrutural`, de vic-arch pra vic-arch, `caminhos` citando o prefixo
   do spoke recem registrado. Linha `[AVISO] Hub sem github_repo_slug`
   no relatorio nao e falha, so significa que o hub ainda nao declarou
   slug, `ci.yml` nao foi gravado desta vez, informe isso ao usuario sem
   tratar como erro.
5. Reporte ao usuario o `DOMINIOS.yaml` atualizado, a linha nova do
   `.gitignore`, a instalacao do hook de guarda no spoke, e se o `ci.yml`
   foi gravado ou pulado por falta de `github_repo_slug` no hub.
