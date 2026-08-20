# Roadmap de Evolução do Ecossistema Squad

O `squad-agentic-builder` e o agente pioneiro da nossa governanca de IA, porem ele nao deve fazer tudo. O principio central da nossa arquitetura e a separacao estrita de responsabilidades. Um agente generalista demais falha na hora de aprofundar em contextos de stack especifica.

## 0. Correcoes Pendentes do Subsistema de Guardrails Backend Java

Revisao ceptica de agosto de 2026 sobre o trabalho descrito no resumo da sessao anterior, template/.claude/skills/guardrails-backend-*, o motor comum, o agente isolado agente-brad-reviewer-guardrails e a skill orquestradora guardrails-setup. Cada achado abaixo tem especificacao propria em `specifications/`, com evidencia de reproducao real, causa raiz e plano de correcao passo a passo. Prioridade decrescente.

- **Bloqueante, corrigido e revisado.** Tokenizer de comentarios corrompia a checagem do arquivo inteiro apos um text block Java 15+, mascarando codigo comentado e TODO sem id como se nao existissem. Corrigido via TDD, revisado numa segunda passada com cinco cenarios adversariais adicionais, um limite residual estreito documentado e travado por teste de caracterizacao. Suite total 127 passaram. Ver [specifications/SPEC-001-tokenizer-text-block.md](specifications/SPEC-001-tokenizer-text-block.md).
- **Bloqueante, corrigido.** Mecanismo de consulta ao ADVISORS.yaml e o protocolo de conflito no agente de guardrails ficavam indefinidos ou contraditorios. Corrigido reescrevendo o agente, a skill orquestradora e o README de report numa unica arvore de decisao de quatro ramos, validado por simulacao manual completa contra fixture real, incluindo segunda rodada com decisao previa do usuario. Integracao ativa com advisor externo, binding_kind agent, fica deliberadamente aberta como requisito de produto, nao descartada, ver nota de escopo no proprio arquivo. Ver [specifications/SPEC-002-advisors-consulta-ambigua.md](specifications/SPEC-002-advisors-consulta-ambigua.md).
- **Alto, corrigido.** Guardrail SpotBugs quebrava o build por default de caminho errado do exclude filter, e nao conseguia implementar a propria regra de severidade que documenta, faltava o parametro failThreshold. Corrigido diretamente pelo usuario, verificado por mim depois do fato, tres testes reais de Maven cobrindo Medium reprovando, codigo limpo aprovando, e Low reportando sem derrubar o build. Ver [specifications/SPEC-003-spotbugs-config-quebrada.md](specifications/SPEC-003-spotbugs-config-quebrada.md).
- **Alto, corrigido e revisado.** Documentacao operacional afirmava que hook de git rodava ativo por padrao, quando nenhuma squad instanciada tinha hook instalado. Corrigido criando o hook de verdade, nativo, sem depender de pacote externo, escrito por scripts/squad_pipeline.py em toda instanciacao contra alvo que ja e raiz git. Dois bugs achados e corrigidos ao longo do trabalho, staging_guard.py precisa do hook commit-msg, nao pre-commit, pra enxergar o marcador de mensagem, e o resolvedor de diretorio do hook precisa respeitar core.hooksPath sem escrever no repositorio de fora quando a squad esta aninhada sem git proprio. Suite total 142 passaram, incluindo teste que deixa o git real rodar os hooks instalados. Deteccao de cruzamento quando os commits vem separados por dominio fica deliberadamente deferida, ver specifications/README.md. Ver [specifications/SPEC-004-hooks-inativos-fronteira-dominio.md](specifications/SPEC-004-hooks-inativos-fronteira-dominio.md).
- **Medio, corrigido.** Catalogo de guardrails ainda prometia checagem de dependencia entre camadas que nenhuma skill viva implementa, resto da promessa morta apos a remocao de hexagonal e MVC do escopo. Corrigido diretamente pelo usuario, verificado por mim depois do fato. Ver [specifications/SPEC-005-catalogo-archunit-orfao.md](specifications/SPEC-005-catalogo-archunit-orfao.md).
- **Medio, corrigido.** SKILL.md do guardrail PMD descrevia regras removidas do PMD 7 como se estivessem ativas, contradizendo o proprio arquivo poucas linhas abaixo. Corrigido diretamente pelo usuario, verificado por mim depois do fato. Ver [specifications/SPEC-006-pmd-doc-contraditoria.md](specifications/SPEC-006-pmd-doc-contraditoria.md).
- **Bloqueante, risco aceito, nao corrigido.** Achado ao revisar o teste real de PMD que o usuario adicionou, maven-pmd-plugin na versao obvia resolve motor PMD 6, que nao le bytecode Java 21+ e falha em silencio total, build passa sem nunca ter analisado nada. Fix real confirmado, subir o plugin pra 3.26.0 ou mais recente. Usuario decidiu explicitamente manter o teste mirando Java 17 por enquanto, o que evita o bug em vez de prova-lo corrigido, risco permanece pra qualquer squad real que integrar este guardrail contra Java 21+ ou 25, o alvo que toda a documentacao promete. Ver [specifications/SPEC-007-pmd-plugin-silencioso-java21.md](specifications/SPEC-007-pmd-plugin-silencioso-java21.md).

Indice completo, incluindo ordem de execucao sugerida e um achado de severidade baixa sem especificacao propria, em [specifications/README.md](specifications/README.md).

## 1. Fronteiras Rigidas do Squad Agentic Builder
O papel do `squad-agentic-builder` e exclusivamente **orquestrar, instanciar e auditar a estrutura fundacional e processos de governanca da squad** (o Esqueleto/Template). Ele **NAO DEVE**:
- Escrever codigo fonte ou testes unitarios.
- Criar regras ou scripts de linting/validacao especificos de uma linguagem (ex: configs de `pytest`, regras de SonarQube para Java, linters para TypeScript).
- Criar infraestrutura de testes de stress, performance ou chaos engineering.

## 2. Novos Agentes Especialistas a Desenvolver
Para suportar o que o `squad-agentic-builder` delega, distribuiremos no bucket/repo global de IA da tribo os seguintes agentes complementares:

### Agente Revisor (O Criador de Guardrails de Codigo)
Para a squad rodar corretamente, a persona Revisora precisa de guardrails deterministicos (linters customizados, validadores de cobertura, regras estaticas de seguranca) para rodar automaticamente apos a implementacao do dev.
- **Por que nao e papel do squad-agentic-builder:** Esses guardrails dependem visceralmente de qual linguagem esta sendo usada (Python, Java, Go) e quais versoes estao instaladas. O squad-agentic-builder e agnostico de stack.
- **Roadmap:** Criar um `agent-squad-reviewer-setup` que, dado o esqueleto da squad pronto, analisa a linguagem do repositorio alvo e injeta a esteira de validacao sintatica e de padroes de projeto.

### Agente QA (O Engenheiro de Caos e Caixa Preta)
Apos a aprovacao do Revisor, o QA precisa plugar baterias de testes complexos (Black Box, Chaos Engineering, Stress, Performance e funcionais end-to-end automatizados).
- **Por que nao e papel do squad-agentic-builder:** A infraestrutura para injetar falhas num banco relacional ou fazer teste de carga via K6 em APIs REST foge completamente do escopo de estruturacao de pessoas e papeis.
- **Roadmap:** Criar um `agent-squad-qa-setup` que constroi o scaffolding de testes pesados (ex: gerar k6 scripts, fixtures de cypress, scripts de chaos) adaptado a stack da infraestrutura.

## Estrategia de Distribuicao
Esses novos agentes viverao e serao versionados no mesmo ecosistema do `squad-agentic-builder` e ficarao disponiveis no Repositorio Global de IA da Tribo. O squad-agentic-builder guiara a squad para invocar esses especialistas no momento certo (fase de Onboarding de Stack).
