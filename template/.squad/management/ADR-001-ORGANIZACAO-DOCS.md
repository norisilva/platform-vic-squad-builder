# ADR-001 -- Organizacao da documentacao (docs/) baseada em proposito, nao cargos

| Campo | Valor |
|---|---|
| Data | 12/08/2026 |
| Participantes | Squad Lideranca |
| Status | Decidido e Implementado |

**Autor:** Arquitetura
**ID:** ADR-001

---

## 1. Contexto

A documentacao na pasta `docs/` estava fragmentada sob divisoes nominais de cargo (ex: `docs/tech/` para o Tech Lead, `docs/user/` para o QA), o que forcava leitores externos a conhecer o organograma do time para encontrar guias simples.
Essa estrutura baseada em silos gera confusao e espalha dominios de autoria indiscriminadamente.

## 2. Decisao

**`docs/` deve ser organizada por audiencia e proposito. Autoridade nao aparece em nome de pasta.**

1. `docs/tech/` foi refatorada para `{{DIR_DOCS_ARCH}}` (Focada em quem le arquitetura, independente de quem escreveu).
2. `docs/user/` foi extinta a favor de `{{DIR_DOCS_GUIDES}}` (Focada nos manuais operacionais e tutoriais).
3. A governanca de quem edita cada subpasta de `docs/` deixou de ser implicita e passou a ser governada estritamente pelo mapa raiz de `DOMINIOS.yaml`.

## 3. Consequencias

- A pasta de documentacao virou um espaco seguro e agnostico a equipe. Manuais e contratos de API (Gherkin, SDA, SDD) tornaram-se o coracao de `{{DIR_DOCS_FEATURES}}` e `{{DIR_DOCS_ARCH}}`.
- Nomes de cargos sumiram do espaco de documentacao exposta a empresa.
- O DOMINIOS.yaml absorveu o controle de acesso destas subpastas, delegando `docs/architecture` ao brad-arch, `docs/guides` ao brad-qa, e assim por diante, sem transparecer isso ao leitor final.
