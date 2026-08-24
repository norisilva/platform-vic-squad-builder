# ADR-004 -- Expurgo do ledger e isolamento de ferramentas de operacao

| Campo | Valor |
|---|---|
| Data | 16/08/2026 |
| Participantes | Squad Lideranca |
| Status | Implementado |

**Autor:** Arquitetura
**ID:** ADR-004

---

## 1. Contexto

Como a doutrina squad prega operacoes exclusivas por "append-only" (as linhas antigas nunca somem, apenas sao atualizadas com novas mensagens indicando encerramento), o arquivo `LEDGER.jsonl` inevitavelmente cresce de forma desproporcional. 
Uma fila (ledger) gigante prejudica o contexto util dos LLMs (gastando tokens sem necessidade com tickets fechados) e corrompe a legibilidade humana de operacoes correntes.

## 2. Decisao

**1. Politica de Expurgo (Arquivo Morto)**
Linhas com status fechado ou obsoleto que ultrapassem as janelas temporais de execucao ativas serao compulsoriamente arquivadas em um arquivo parceiro: o `LEDGER_ARQUIVO.jsonl` (arquivo morto). 
As ferramentas de orquestracao da squad garantem que ids transferidos sejam congelados e validados entre os dois arquivos para que o log historico do projeto nunca seja perdido, mas saia da "memoria de curto prazo" operacional.

**2. Fronteira Externa de Ferramental**
As ferramentas de orquestracao (validadores do ledger, scripts de setup da squad, expurgo, etc.) nao pertencem ao repositorio do produto final gerado, mas ao motor do **Squad Agentic Builder** (agente construtor de repositorios). 
O repositorio instanciado deve ser o mais limpo possivel. Os validadores de qualidade (`.squad/tools`) devem sempre apontar ou herdar execucoes do utilitario raiz (CLI/Motor corporativo), mantendo o projeto final totalmente desacoplado da maquina orquestradora.

## 3. Consequencias

- O Ledger principal (`LEDGER.jsonl`) mantem-se extremamente curto e otimizado em questoes de tokens para o LLM.
- Aumenta absurdamente o isolamento da logica de negocios contra a logica da squad, nao dependendo da instalacao manual pesada de pacotes python globais nos computadores dos desenvolvedores ou CI da propria squad recem-nascida.
