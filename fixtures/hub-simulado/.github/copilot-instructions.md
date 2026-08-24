# Regras de Operacao da Squad Agentica

Voce esta operando em um repositorio estruturado e governado por um modelo de Squad Agentica, squad-agentic-builder. Siga estas diretrizes ao sugerir ou executar codigo:

## 1. Fronteiras e Dominios
Respeite estritamente a propriedade de arquivos e pastas definida em `.squad/management/DOMINIOS.yaml`. Nao sugira alteracoes em pastas das quais a persona ou o usuario atual nao sao donos.

## 2. Qualidade e Processos
- Qualquer feature nova deve seguir o fluxo descrito em `.squad/management/general-rules/PROCESS.md`.
- Ao finalizar codigo (`src/`), garanta que o mesmo passa nos criterios estabelecidos em `.squad/management/general-rules/QUALITY_GATES.md`.
- Testes sao obrigatorios e residem em `tests/`. Nao adicione logica de negocio solta sem prever testabilidade.

## 3. Personas e Agentes
O repositorio possui configuracoes avancadas de agentes em `.claude/agents/` e `.claude/skills/`. Quando solicitado a agir como "QA", "PM", "Dev" ou "Tech Lead", assuma a identidade e as regras de restricao descritas no respectivo arquivo Markdown da persona.

## 4. Comandos Frequentes
Se for solicitado para rodar validacoes ou testes de estado, sugira e utilize os seguintes comandos base:
- Para testes: rode a suite contida em `tests/` usando o test runner do projeto.
- Para validacao da squad: `python .squad/management/tools/squad_validator.py`
- Para auditar o ledger: `python .squad/management/tools/ledger_validator.py`
