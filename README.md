# Squad Consultor

O `squad-consultor` e um agente de IA composto por quatro skills especializadas do Claude Code que prestam consultoria na montagem, pre-selecao, validacao e diagnostico de squads agenticas.

Este repositorio e a **unica fonte de verdade** da doutrina de squads agenticas. Todo o conhecimento, regras, invariantes e desvios moram exclusivamente aqui. Nao ha outro local de definicao.

## Invariantes e Desvios

A metodologia defendida pelo consultor baseia-se em:
- **6 Invariantes:** Regras de ouro que nunca devem ser quebradas (como handoffs exclusivos pelo ledger, isolamento de ferramentas por persona, etc).
- **10 Desvios (Anti-patterns):** Mas praticas catalogadas e reconhecidas pelo consultor durante auditorias (como ativacao por palavra-chave, regras em prosa sem validadores, nomes externos fixados no codigo, etc).

O consultor e capaz de ler repositorios, avaliar o nivel de aderencia a metodologia e propor ajustes.

## Relacao com ultimate-apex-ia

Nesta maquina, existe o repositorio `ultimate-apex-ia`. A relacao entre `squad-consultor` e `ultimate-apex-ia` e **estritamente de avaliador e avaliado**.
O `ultimate-apex-ia` atua como um canario de mundo real (test bed) onde o consultor foi e continua sendo aplicado. **Nao ha nenhum acoplamento de codigo** entre eles. O consultor e universal e pode ser apontado para qualquer repositorio que siga a metodologia.

## Como Testar

O diretorio `fixtures/` contem repositorios sinteticos configurados para exercitar as capacidades do consultor.
Para testar:
1. Navegue ate um dos repositorios em `fixtures/` (ex: `squad-com-desvios`).
2. Execute o Claude Code e invoque a skill apropriada (ex: `squad-validation`).
3. O consultor devera identificar os desvios plantados conforme documentado no README da respectiva fixture.

