# ADR-002 -- Isolamento e interacao com Advisors Externos por Capability

| Campo | Valor |
|---|---|
| Data | 15/08/2026 |
| Participantes | Squad Lideranca |
| Status | Decidido |

**Autor:** Arquitetura
**ID:** ADR-002

---

## 1. Contexto

Ao utilizar agentes especialistas externos a esta squad (ex: Agentes globais da empresa, bibliotecas externas corporativas ou endpoints de IA em nuvem), e perigoso o acoplamento direto de nomes e APIs no fluxo de trabalho interno dos nossos agentes. 
Se uma persona de revisao de codigo (ex: `vic-reviewer`) confia cegamente em um nome externo, qualquer alteracao na nuvem quebra a integridade desta squad.

## 2. Decisao

**Consulta externa nunca e handoff.** 
- Agentes/advisors externos nunca devem constar como donos ou destinatarios no `LEDGER.jsonl`.
- Eles nao possuem autoridade de aprovacao (DoR, DoD) no nosso projeto.
- Eles sao apenas oraculos. O agente interno consome o oraculo e a decisao final continua sendo inteiramente do agente local.

**Acoplamento ocorre por Capability, nao por nome.**
A unica camada que mapeia conhecimento externo e o arquivo `.squad/integration/ADVISORS.yaml`. As personas locais chamam as capabilities mapeadas ali (ex: `cloud-azure-architecture`). O "binding" (quem atende de fato no mundo real) fica oculto do agente e da logica de negocios.

## 3. Consequencias

- **Modo Degradado Seguro**: Se um advisor corporativo sair do ar (binding nulo), o agente local detecta, registra a falha de aconselhamento e prosegue tomando a decisao usando apenas seu conhecimento interno, evitando travamentos.
- Extrema portabilidade da squad entre ambientes locais (sandboxes) e servidores na nuvem (producao), manipulando apenas o `ADVISORS.yaml`.
