---
name: squad-setup
description: Setup inicial de uma squad agentica no modelo de convivencia com
  camada global. Instancia o esqueleto por substituicao de marcadores com injecao
  dinamica de caminhos. Usar sob direcao do consultor de squads ou invocacao explicita.
author: squad-agentic-builder
version: 1.0.0
---

# squad-setup

A operacao de setup e baseada na clonagem da pasta `template/` com substituicao dos marcadores estruturais. A geracao dos artefatos e a instanciacao sao feitas por CODIGO, nunca na mao. Esta skill documenta o contrato de variaveis, nao um passo manual.

## 1. Dicionario de Variaveis, fonte de defaults
O bloco abaixo e a fonte unica dos valores padrao das chaves estruturais. O `scripts/squad_config_validator.py` e o `scripts/intake_parser.py` LEEM este bloco para preencher os defaults, e o proprio `intake_parser.py` e quem gera o `squad_config.json`. Nao gere esse arquivo a mao. Apenas as chaves livres (`DIR_SRC`, `DIR_TESTS`, identidade e tipo) vem da entrevista, o resto assume o default abaixo.

```json
{
  "{{PATH_LEDGER}}": ".squad/management/LEDGER.jsonl",
  "{{PATH_DOMINIOS}}": ".squad/management/DOMINIOS.yaml",
  "{{PATH_ADVISORS}}": ".squad/integration/ADVISORS.yaml",
  "{{PATH_QUALITY_GATES}}": ".squad/management/general-rules/QUALITY_GATES.md",
  "{{PATH_PROCESS}}": ".squad/management/general-rules/PROCESS.md",
  "{{PATH_PROTOCOLO_WORKTREES}}": ".squad/management/PROTOCOLO_WORKTREES.md",
  "{{PATH_FEATURE_SPEC_TEMPLATE}}": ".squad/planning/templates/FEATURE_SPEC_TEMPLATE.md",
  "{{DIR_DOCS_FEATURES}}": "docs/features/",
  "{{DIR_DOCS_ARCH}}": "docs/architecture/",
  "{{DIR_DOCS_GUIDES}}": "docs/guides/",
  "{{DIR_SKILLS}}": ".claude/skills/",
  "{{DIR_AGENTS}}": ".claude/agents/",
  "{{DIR_SRC}}": "src/",
  "{{DIR_TESTS}}": "tests/",
  "{{DIR_QA}}": ".squad/qa/",
  "{{DIR_CODE_REVIEW}}": ".squad/code_review/",
  "{{DIR_TOOLS}}": ".squad/management/tools/",
  "{{NOME_DO_PROJETO}}": "Nome Real do Projeto",
  "{{GITHUB_REPO_SLUG}}": "org/repo",
  "{{TIPO_PROJETO}}": "python_backend",
  "{{BOARD}}": "none",
  "{{TOPOLOGIA_REPOSITORIO}}": "unico"
}
```

Correcao de rumo, SPEC-046. `{{BOARD}}` entrou no dicionario porque
board passou a ser chave obrigatoria de `squad_config.json`, mesma
disciplina que `{{TIPO_PROJETO}}` ja seguia, e a persona precisa de um
jeito real de descobrir esse dado depois da squad montada em vez de doutrina
hardcoded pro GitHub.

## 2. Caminho canonico, a pipeline

Esta skill e a fonte do dicionario de variaveis. A INSTANCIACAO em si nao e feita na mao, e responsabilidade do agente `squad-montador` atraves do construtor deterministico.

O fluxo canonico e, o `squad-entrevistador` produz `squad_config.json` e `squad_run.json`, e o `squad-montador` roda `squad_builder.py`, validate, instantiate, install_hook, verify. O comando exato e emitido pelo prompt do `squad-montador`, ja com o caminho correto do motor. No repo fonte o motor vive em `scripts/`, e num projeto instalado ele vive em `.squad-consultor/scripts/`. Nao chame `squad_instantiator.py` diretamente no fluxo de setup, ele e um estagio interno da pipeline. Uso avulso do instanciador serve apenas para debug manual.

`squad_builder.py` encadeia validacao de schema, instanciacao do `template/`, instalacao de hook e verificacao. Extracao de guardrails e geracao de cards ficam com o `squad-cards`, `squad_cards_generator.py`, SPEC-011/012. Sync de board continua manual, `board_sync.py` chamado a parte apos aprovacao humana dos cards.

## 3. Entregaveis Pos-Setup
A propria pipeline cuida da limpeza de rastro e da verificacao final. Apos o `[PIPELINE OK]` em modo `--sync on`, o `squad_config.json` e o `squad_run.json` sao removidos pelo estagio de cleanup, e a inicializacao de Backlog no board acontece dentro do estagio de sync.
