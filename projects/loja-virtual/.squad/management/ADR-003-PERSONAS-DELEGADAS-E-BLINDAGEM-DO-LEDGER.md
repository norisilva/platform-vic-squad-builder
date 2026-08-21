# ADR-003 -- Agentes delegados e blindagem absoluta do Ledger

| Campo | Valor |
|---|---|
| Data | 16/08/2026 |
| Participantes | Squad Lideranca |
| Status | Decidido e Implementado |

**Autor:** Arquitetura
**ID:** ADR-003

---

## 1. Contexto

Se permitirmos que as sessoes orquestradoras e as personas auxiliares escrevam fisicamente no `LEDGER.jsonl` de forma concorrente e sem controle, corremos serios riscos de arquivo corrompido (bytes conflitantes, ids duplicados, defasagem de caminhos). A quebra estrutural do ledger trava a squad inteira, pois ele e a nossa unica visao central de estado.

## 2. Decisao

**Escrita do ledger exclusiva do orquestrador raiz.**
Personas delegadas (como QA e Code Reviewer) ou agentes executando em background (nao interativos) sao PROIBIDOS de escrever diretamente no `.squad/management/LEDGER.jsonl`. 

- O relatorio final de um agente auxiliar tera um formato fixo que termina com uma "linha proposta" em formato JSON (sugestao de alteracao do ledger).
- O agente orquestrador captura essa proposta, faz a validacao de sanidade estrutural e, apenas entao, anexa a nova linha por operacao `append` ao Ledger, determinando e bloqueando o ID sequencial correto, rodando validadores nativos logo em seguida.

## 3. Consequencias

- Concorrencia resolvida: agentes delegados correndo em paralelo nao irao sobrescrever o arquivo de memoria compartilhada nem estourar conflitos de IDs sequenciais.
- Protecao de codificacao: o orquestrador impoe `LF`, chaves obrigatorias e UTF-8 limpo durante o append-only.
- A ferramenta `squad_validator.py` valida retroativamente essa arvore inteira para garantir consistencia de "fonte unica da verdade".
