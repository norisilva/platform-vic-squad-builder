# Quality Gates -- Definition of Ready (DoR) e Definition of Done (DoD)

Documento normativo de qualidade corporativa.

| Campo | Valor |
|---|---|
| Versao | 2.2 |
| Data | 28/08/2026 |
| Donos | Arquitetura (`vic-arch`), Revisor (`vic-reviewer`) |
| Escopo | Toda PR/Issue de implementacao deste repositorio |

---

## 1. Regras Inegociaveis

- **Binario**: O Gate passa ou nao passa. Nao existe aprovacao parcial ou com promessa de ajuste futuro.
- **Evidencias**: Todo item de checklist exige prova verificavel (link, relatorio de log, saida de CI).
- **Subjetividade Zero**: Nao se reprova Gate por gosto pessoal ou estilo. Reprovacao exige violacao de um item explicito deste documento, citado pelo numero.
- **Teto de prova por fase**: Gate 1 aceita decisao de desenho e estimativa documentada como prova suficiente, coluna "Prova minima aceita" da tabela abaixo. Prova medida, teste de carga, simulacro de failover ou fatura real de nuvem so pode ser exigida a partir do Gate 3, nunca reprova Gate 1 por ausencia dela.

---

## 2. Gate 1 -- Viabilidade Tecnica (Backlog -> Refinamento)
**Dono:** `vic-arch`

Gate de fronteira. `vic-arch` avalia aqui o desenho que `vic-solution-arch` ja fechou e
entregou por handoff, antes de qualquer User Story existir. A coluna "Fonte da evidencia"
diz de onde a prova sai, artefato de `vic-solution-arch` ou fato direto do repositorio
conferido por `vic-arch`. Barrar item de fonte "artefato" exigindo prova de tipo Gate 3
(benchmark, teste medido, log de producao) e falha de processo em si, corrija citando o
item exato e reenvie so pra `vic-solution-arch` completar o desenho, nunca pra area
externa produzir medicao que so existe depois do codigo existir.

| Item | Descricao | Fonte da evidencia | Prova minima aceita |
|---|---|---|---|
| 1.1 | Arquitetura alvo baseada exclusivamente em fontes de dados/APIs oficiais e aprovadas. | Artefato de `vic-solution-arch` | Decisao de desenho documentada, citando a fonte oficial. |
| 1.2 | Sem quebras na topologia atual de implantacao (ex: exigencia injustificada de novos brokers ou servicos em background). | Artefato de `vic-solution-arch` | Decisao de desenho documentada, com justificativa se houver mudanca de topologia. |
| 1.3 | Sem contorno de proxy corporativo, injecao de dependencias toxicas ou risco de seguranca local. | Repositorio, `vic-arch` confere direto | Fato verificavel no codigo ou configuracao atual. |
| 1.4 | Estimativa de custo de performance/infraestrutura compativel com o orcamento corporativo. | Artefato de `vic-solution-arch` | Estimativa documentada. Nunca benchmark medido ou fatura real, isso pertence ao Gate 3. |
| 1.5 | Todos os artefatos citados na proposta ja existem no repositorio. | Repositorio, `vic-arch` confere direto | Fato verificavel, caminho existente. |

---

## 3. Gate 2 -- Definition of Ready (Refinamento -> In Progress)
**Dono:** `vic-arch`

- [ ] **2.1** SDD e SDA redigidos no diretorio `{{DIR_DOCS_FEATURES}}`.
- [ ] **2.2** Contratos de interface exatos documentados (ex: OpenAPI, Protobuf, JSON schema).
- [ ] **2.3** Logica deterministica declarada com todas as faixas de valores e condicoes de erro.
- [ ] **2.4** Regras de abstencao claras (comportamento caso a API caia ou os dados faltem).
- [ ] **2.5** Ao menos um cenario BDD (Gherkin) de sucesso e um de falha mapeados.

---

## 4. Gate 3 -- Definition of Done (In Progress -> Code Review)
**Dono:** `vic-arch`

- [ ] **3.1 Testes**: Suite de CI (`pytest`, `JUnit`, `jest`, etc) rodando e aprovada para os cenarios BDD.
- [ ] **3.2 Integridade de Testes**: `@Disabled`, `skip` ou exclusao de testes apenas com justificativa previa aprovada. 
- [ ] **3.3 Validacao Negativa**: Testes falham corretamente se a funcionalidade for removida (teste cego proibido).
- [ ] **3.4 Dependencias**: Alteracoes em `pom.xml`, `build.gradle`, `requirements.txt` ou `package.json` possuem justificativa colada na PR.
- [ ] **3.5 Codigo Estrito**: Tipagem declarada presente (Type Hints ou tipos estritos) e complexidade ciclomatica no padrao do lint.
- [ ] **3.6 Observabilidade**: Sem loops infinitos de erro. Falhas geram logs formatados (WARN/ERROR).

---

## 5. Gate 4 -- Validacao e Merge (Code Review -> Done)
**Dono:** `vic-reviewer`

- [ ] **4.1** Ausencia de hardcodes (Credenciais, URLs, senhas). Obrigatorio o uso de Secrets ou Configuracao.
- [ ] **4.2** Ausencia de busy-waiting. Lacos condicionados dependem de timeout e bloqueio/sleep.
- [ ] **4.3** Ausencia de race conditions em filas e comunicacao multi-thread.
- [ ] **4.4** Erros mantem o Traceback/Stacktrace real (sem captura `except`/`catch` generica silenciosa).
- [ ] **4.5** Alteracoes de nome/caminho refletidas instantaneamente nas Skills/Agentes (`{{DIR_SKILLS}}`).
- [ ] **4.6** SDD, SDA e Gherkin atualizados com eventuais mudancas ocorridas durante o desenvolvimento.

---

## 6. Protocolo de Reprovacao (Barragem)

Toda reprovacao deve conter uma mensagem cirurgica apontando **exclusivamente**:
1. O **Gate** que falhou.
2. O **Item** do checklist, pelo numero, ex `1.4`, nunca descricao solta sem numero.
3. A **Evidencia** da falha (log, print, diff).
4. O **Caminho** de resolucao para nova avaliacao.
