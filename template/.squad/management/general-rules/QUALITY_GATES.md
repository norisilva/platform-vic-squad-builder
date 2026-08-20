# Quality Gates -- Definition of Ready (DoR) e Definition of Done (DoD)

Documento normativo de qualidade corporativa.

| Campo | Valor |
|---|---|
| Versao | 2.1 |
| Data | 17/08/2026 |
| Donos | Arquitetura (`brad-arch`), Revisor (`brad-reviewer`) |
| Escopo | Toda PR/Issue de implementacao deste repositorio |

---

## 1. Regras Inegociaveis

- **Binario**: O Gate passa ou nao passa. Nao existe aprovacao parcial ou com promessa de ajuste futuro.
- **Evidencias**: Todo item de checklist exige prova verificavel (link, relatorio de log, saida de CI).
- **Subjetividade Zero**: Nao se reprova Gate por gosto pessoal ou estilo. Reprovacao exige violacao de um item explicito deste documento.

---

## 2. Gate 1 -- Viabilidade Tecnica (Backlog -> Refinamento)
**Dono:** `brad-arch`

- [ ] Arquitetura alvo baseada exclusivamente em fontes de dados/APIs oficiais e aprovadas.
- [ ] Sem quebras na topologia atual de implantacao (ex: exigencia injustificada de novos brokers ou servicos em background).
- [ ] Sem contorno de proxy corporativo, injecao de dependencias toxicas ou risco de seguranca local.
- [ ] Estimativa de custo de performance/infraestrutura compativel com o orcamento corporativo.
- [ ] Todos os artefatos citados na proposta ja existem no repositorio.

---

## 3. Gate 2 -- Definition of Ready (Refinamento -> In Progress)
**Dono:** `brad-arch`

- [ ] SDD e SDA redigidos no diretorio `{{DIR_DOCS_FEATURES}}`.
- [ ] Contratos de interface exatos documentados (ex: OpenAPI, Protobuf, JSON schema).
- [ ] Logica deterministica declarada com todas as faixas de valores e condicoes de erro.
- [ ] Regras de abstencao claras (comportamento caso a API caia ou os dados faltem).
- [ ] Ao menos um cenario BDD (Gherkin) de sucesso e um de falha mapeados.

---

## 4. Gate 3 -- Definition of Done (In Progress -> Code Review)
**Dono:** `brad-arch`

- [ ] **Testes**: Suite de CI (`pytest`, `JUnit`, `jest`, etc) rodando e aprovada para os cenarios BDD.
- [ ] **Integridade de Testes**: `@Disabled`, `skip` ou exclusao de testes apenas com justificativa previa aprovada. 
- [ ] **Validacao Negativa**: Testes falham corretamente se a funcionalidade for removida (teste cego proibido).
- [ ] **Dependencias**: Alteracoes em `pom.xml`, `build.gradle`, `requirements.txt` ou `package.json` possuem justificativa colada na PR.
- [ ] **Codigo Estrito**: Tipagem declarada presente (Type Hints ou tipos estritos) e complexidade ciclomatica no padrao do lint.
- [ ] **Observabilidade**: Sem loops infinitos de erro. Falhas geram logs formatados (WARN/ERROR).

---

## 5. Gate 4 -- Validacao e Merge (Code Review -> Done)
**Dono:** `brad-reviewer`

- [ ] Ausencia de hardcodes (Credenciais, URLs, senhas). Obrigatorio o uso de Secrets ou Configuracao.
- [ ] Ausencia de busy-waiting. Lacos condicionados dependem de timeout e bloqueio/sleep.
- [ ] Ausencia de race conditions em filas e comunicacao multi-thread.
- [ ] Erros mantem o Traceback/Stacktrace real (sem captura `except`/`catch` generica silenciosa).
- [ ] Alteracoes de nome/caminho refletidas instantaneamente nas Skills/Agentes (`{{DIR_SKILLS}}`).
- [ ] SDD, SDA e Gherkin atualizados com eventuais mudancas ocorridas durante o desenvolvimento.

---

## 6. Protocolo de Reprovacao (Barragem)

Toda reprovacao deve conter uma mensagem cirurgica apontando **exclusivamente**:
1. O **Gate** que falhou.
2. O **Item** do checklist.
3. A **Evidencia** da falha (log, print, diff).
4. O **Caminho** de resolucao para nova avaliacao.
