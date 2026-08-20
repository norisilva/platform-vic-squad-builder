# Projeto X — Tasks de Fundação (Jira)

Crie estas tasks em seu projeto Jira (em ordem de prioridade):

---

## 1️⃣ SQUAD INIT — Validar Estrutura da Squad

**Type:** Task  
**Priority:** Highest  
**Assignee:** Squad Lead  
**Labels:** squad, foundational, governance

### Descrição
Validar e revisar a estrutura instanciada da squad agentica, garantindo que todos os artefatos de governança estão em lugar e prontos para uso.

### Critérios de Aceitação
- [ ] Revisar `.squad/LEDGER.md` — verificar se está completo e com responsabilidades atribuídas
- [ ] Revisar `.squad/DOMINIOS.yaml` — validar mapa de domínios e ownership
- [ ] Verificar `.squad/advisors/` — existem advisors definidos?
- [ ] Revisar `.squad/process/` — processo de desenvolvimento documentado
- [ ] Validar `.squad/protocolo-worktrees/` — protocolo de worktrees definido
- [ ] Criar branch de trabalho: `chore/squad-init-validation`
- [ ] Submeter PR com aprovação de pelo menos 2 reviewers

### Links
- `.squad/LEDGER.md`
- `.squad/DOMINIOS.yaml`
- `.squad/advisors/`

---

## 2️⃣ SETUP CI/CD — Configurar Pipeline de Automação

**Type:** Task  
**Priority:** Highest  
**Assignee:** DevOps / Infra  
**Labels:** squad, ci-cd, infrastructure

### Descrição
Configurar GitHub Actions (ou pipeline equivalente) para executar quality-gates, testes automatizados e validações de squads em cada commit.

### Critérios de Aceitação
- [ ] Criar workflow em `.github/workflows/` (ou equivalente)
- [ ] Executar testes de `app/tests/` em cada PR
- [ ] Executar quality-gates de `.squad/quality-gates/`
- [ ] Validar estrutura de domínios com `DOMINIOS.yaml`
- [ ] Status check obrigatório antes de merge
- [ ] Documentar em `docs/guides/ci-cd.md`

### Links
- `.squad/quality-gates/`
- `app/tests/`
- `docs/guides/`

---

## 3️⃣ PRIMEIRO AGENT — Definir Agent Inicial da Squad

**Type:** Task  
**Priority:** High  
**Assignee:** Squad Lead / Architect  
**Labels:** squad, agents, architecture

### Descrição
Definir o primeiro agent agentico da squad com seu propósito, escopo, responsabilidades e interações com outros agentes.

### Critérios de Aceitação
- [ ] Criar arquivo markdown em `.squad/agents/` com nome descritivo (ex: `agent-validator.md`)
- [ ] Definir propósito, entrada, saída e regras de comportamento
- [ ] Documentar interações com domínios em `DOMINIOS.yaml`
- [ ] Incluir exemplos de uso na documentação
- [ ] Revisar com squad lead
- [ ] Submeter PR com aprovação

### Links
- `.squad/agents/`
- `.squad/DOMINIOS.yaml`

---

## 4️⃣ FEATURE SPEC TEMPLATE — Customizar Template de Features

**Type:** Task  
**Priority:** Medium  
**Assignee:** Squad Lead  
**Labels:** squad, templates, governance

### Descrição
Revisar e customizar o template de especificação de features para garantir que atenda aos padrões da squad e da linguagem escolhida.

### Critérios de Aceitação
- [ ] Revisar `.squad/templates/feature-spec.md`
- [ ] Adicionar seções específicas do projeto (ex: domain, dependencies, constraints)
- [ ] Revisar exemplos e casos de uso
- [ ] Documentar processo de aprovação de specs em `docs/guides/`
- [ ] Publicar versão final

### Links
- `.squad/templates/feature-spec.md`
- `docs/guides/`

---

## 5️⃣ CODE REVIEW POLICY — Implementar Quality Gates

**Type:** Task  
**Priority:** Medium  
**Assignee:** Architect / Tech Lead  
**Labels:** squad, quality-gates, code-review

### Descrição
Configurar e documentar a política de code review, incluindo quality-gates, critérios de aceitação e checklist de revisão.

### Critérios de Aceitação
- [ ] Revisar `.squad/quality-gates/` — validar critérios presentes
- [ ] Adicionar gates específicos do projeto (ex: coverage mínima, complexity)
- [ ] Documentar policy em `docs/guides/code-review.md`
- [ ] Configurar ferramentas de análise automática (SonarQube, CodeClimate, etc.)
- [ ] Integrar com CI/CD pipeline
- [ ] Treinar squad sobre policy

### Links
- `.squad/quality-gates/`
- `code-review/`
- `docs/guides/`

---

## 6️⃣ DOCUMENTAÇÃO ARQUITETURAL — Criar ADRs (Architecture Decision Records)

**Type:** Task  
**Priority:** Medium  
**Assignee:** Architect  
**Labels:** squad, architecture, documentation

### Descrição
Iniciar série de Architecture Decision Records (ADRs) documentando decisões arquiteturais, trade-offs e rationale do Projeto X.

### Critérios de Aceitação
- [ ] Criar template ADR em `docs/arch/adr-template.md`
- [ ] Documentar primeiras 3 decisões arquiteturais:
  - [ ] ADR-001: Estrutura da squad e governança
  - [ ] ADR-002: Stack tecnológico (`app/`)
  - [ ] ADR-003: Strategy de testes (`app/tests/`)
- [ ] Revisar com squad
- [ ] Publicar em `docs/arch/`

### Links
- `docs/arch/`
- `DOMINIOS.yaml`

---

## 📋 Resumo de Estrutura Criada

```
Projeto X (user/x)
├── .squad/
│   ├── LEDGER.md                    ← Histórico e responsabilidades
│   ├── DOMINIOS.yaml                ← Mapa de domínios
│   ├── advisors/                    ← Consultores e especialistas
│   ├── agents/                      ← Agents agenticos (Task 3)
│   ├── quality-gates/               ← Quality gates (Task 5)
│   ├── process/                     ← Processo de desenvolvimento
│   ├── protocolo-worktrees/         ← Protocolo de worktrees
│   ├── skills/                      ← Skills customizadas
│   ├── tools/                       ← Ferramentas da squad
│   └── templates/
│       └── feature-spec.md          ← Template de specs (Task 4)
├── app/                             ← Código-fonte ({{DIR_SRC}})
├── app/tests/                       ← Testes ({{DIR_TESTS}})
├── qa/                              ← QA e testes de aceitação
├── code-review/                     ← Histórico e policy de code review
├── docs/
│   ├── features/                    ← Documentação de features
│   ├── arch/                        ← Decisões arquiteturais (Task 6)
│   └── guides/                      ← Guias operacionais
└── .github/workflows/               ← CI/CD pipeline (Task 2)
```

---

## ✅ Próximo Passo

1. Copie e crie estas 6 tasks no seu projeto Jira
2. Atribua aos membros da squad
3. Inicie com **Task 1 (SQUAD INIT)** — baseline de governança
4. Paralelize **Tasks 2-6** conforme capacidade do time

**Sucesso!** 🚀
