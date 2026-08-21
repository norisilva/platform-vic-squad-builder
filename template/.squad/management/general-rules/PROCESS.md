# {{NOME_DO_PROJETO}} -- Processo de Desenvolvimento

Este documento formaliza o fluxo de trabalho obrigatorio do projeto.

---

## Premissas

- O **ROADMAP.md** e o unico controle estrategico. Nele ficam Epicos e Features.
- O **GitHub Project/Board** e o unico controle tatico. Nele ficam Issues.
- Os documentos em **{{DIR_DOCS_FEATURES}}** sao o contrato formal de cada Feature.
- O **SDD** e o **SDA** de cada Feature devem existir antes de qualquer Issue de implementacao ser aberta.

---

## Hierarquia

```
Epic (ROADMAP.md)
 └── Feature (ROADMAP.md + {{DIR_DOCS_FEATURES}}[EPIC]/[FEATURE].md)
      └── Issues (GitHub Board)
```

---

## Ciclo Obrigatorio por Feature

Toda Feature deve percorrer as seguintes etapas antes e durante a implementacao.
Cada etapa corresponde a uma ou mais Issues no board.

### Etapa 1 -- Discovery

- Refinamento e ajustes de planejamento
- Levantamento de dependencias e riscos
- Decisao sobre escopo e nao-escopo

### Etapa 2 -- Especificacao (SDD / SDA)

- Elaboracao do documento de design da solucao (SDD)
- Elaboracao do documento de arquitetura da solucao (SDA)
- Identificacao de impactos arquiteturais e contratos de interface
- O documento deve ser criado em {{DIR_DOCS_FEATURES}}[EPIC]/[FEATURE].md seguindo o template

### Etapa 3 -- Gherkin

- Especificacao dos cenarios em linguagem natural
- Transformacao dos cenarios em Gherkin executavel
- Revisao dos criterios de aceite e regras de negocio

### Etapa 4 -- Implementacao

- N Issues de implementacao dos comportamentos definidos na Feature
- Nenhuma Issue deve explicar o objetivo da Feature
- Cada Issue deve responder apenas: "o que precisa ser feito para satisfazer parte deste contrato"

### Etapa 5 -- Testes

- Implementacao da camada deterministica de testes funcionais
- Testes de performance dentro do orcamento definido no SDA
- Testes de resiliencia e contratos de interface

### Etapa 6 -- Revisao Documental

- Atualizacao do SDD e SDA com decisoes tomadas durante a implementacao
- Atualizacao dos cenarios Gherkin se necessario
- Validacao dos criterios de pronto (checklist do template)

### Etapa 7 -- Documentacao de Uso (Dev & User)

- Ao finalizar uma feature estrutural, e mandatorio documentar "como usar".
- Para desenvolvedores: documentar novos contratos, extensoes e dependencias.
- Para usuarios finais: guias de passo-a-passo e operacao para facilitar a adocao e uso do produto.

---

## Regras

**Regra 1 -- Especificacao antes do codigo**
Nenhuma Issue de implementacao pode ser aberta sem que a Feature tenha um documento de especificacao em {{DIR_DOCS_FEATURES}} com status "Ready".

**Regra 2 -- Issues nao repetem objetivos**
Nenhuma Issue deve explicar o objetivo da Feature. Ela deve responder apenas "o que precisa ser feito para satisfazer parte deste contrato".

**Regra 3 -- Board e exclusivamente tatico**
Epicos e Features nao entram no board. O board contem apenas Issues.

**Regra 4 -- ROADMAP.md e exclusivamente estrategico**
O ROADMAP.md lista Epicos e Features. Nao contem Issues, detalhes de implementacao ou decisoes tecnicas.

**Regra 5 -- Deterministico por padrao**
Toda Feature deve definir quais comportamentos devem ser deterministicos e reproduziveis. Testes deterministicos sao obrigatorios.

---

## Template de Feature

O template oficial esta em: `{{PATH_FEATURE_SPEC_TEMPLATE}}`

Para criar a especificacao de uma nova Feature:

```bash
cp {{PATH_FEATURE_SPEC_TEMPLATE}} {{DIR_DOCS_FEATURES}}[EPIC-ID]/[FEATURE-ID].md
```

---

## Estrutura de Diretorios

```
docs/
  features/
   EPIC-01-CORE/
    FEATURE-01-AUTENTICACAO.md
    FEATURE-02-API-GATEWAY.md
    ...
   EPIC-02-INTEGRACAO/
    ...
```

---

## Criterios Globais de Pronto para uma Feature

A Feature pode ser considerada Done quando:

- [ ] Especificacao em {{DIR_DOCS_FEATURES}} com status Done
- [ ] Criterios de aceite atendidos
- [ ] Cenarios principais implementados
- [ ] Cenarios de erro implementados
- [ ] Testes deterministicos implementados
- [ ] Testes de performance executados
- [ ] Contratos validados
- [ ] Observabilidade implementada
- [ ] SDD atualizado
- [ ] SDA atualizado
- [ ] Gherkin atualizado
- [ ] Documentacao de Uso (Dev/User) escrita ou atualizada
- [ ] Issues relacionadas concluidas
- [ ] Riscos conhecidos tratados ou explicitamente aceitos
