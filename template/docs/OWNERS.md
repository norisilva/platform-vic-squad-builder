# Mapa de Propriedades da Documentacao (OWNERS)

Conforme a **ADR-001**, a pasta `docs/` e organizada estritamente por proposito e audiencia. Nao criamos pastas nomeadas por cargos.

A autoridade e a aprovacao para cada secao seguem a seguinte matriz, garantida estruturalmente pelo `DOMINIOS.yaml`:

| Pasta | Proposito | Dono |
|---|---|---|
| `{{DIR_DOCS_ARCH}}` | Documentacao tecnica profunda, diagramas, arquitetura global | `brad-arch` |
| `{{DIR_DOCS_FEATURES}}` | Contratos funcionais (SDA/SDD), requisitos, epicos | `brad-pm` |
| `{{DIR_DOCS_GUIDES}}` | Tutoriais, manuais operacionais, instalacao para o usuario final | `brad-qa` |

> *Modificacoes estruturais no comportamento desta autoridade devem primeiro ser debatidas na ADR-001*.
