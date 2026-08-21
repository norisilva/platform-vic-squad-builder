# Fixtures de Teste

Este diretorio contem repositorios sinteticos para testar e validar o comportamento do `squad-agentic-builder`.

## 1. squad-saudavel
**Objetivo:** Exercitar o caminho feliz. Um repositorio pequeno, porem com todos os fundamentos validados (mapa de dominios e ledger coerentes).
**Skill indicada:** `squad-validation`

## 2. squad-com-desvios
**Objetivo:** Validar a capacidade de deteccao de mas praticas e anti-patterns (desvios). Contem:
- Invocacao de persona por palavra-chave em vez de explicita.
- Regra de sistema importante registrada apenas em prosa, sem validador automatizado (CI ou hook).
- Caminho citado num documento que nao existe.
**Skill indicada:** `squad-validation` ou `squad-preselecao` (para auditoria de regras)

## 3. squad-em-operacao
**Objetivo:** Avaliar fluxo de valor e engarrafamentos. Possui um ledger maior com itens abertos travados (status `em-execucao` muito longos) e handoffs cruzados simulados.
**Skill indicada:** `squad-troubleshoot`
