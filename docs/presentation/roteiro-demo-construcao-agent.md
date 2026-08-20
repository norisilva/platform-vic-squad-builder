# Roteiro de Apresentacao: Squad Agentic Builder, da Motivacao a Arquitetura Final

Este roteiro foi desenhado para ser apresentado a stakeholders, times de engenharia ou diretorias. A narrativa tem tres atos. Primeiro, por que construimos o agente e por que generalizar um modelo que funciona e muito mais dificil do que parece. Segundo, como os testes E2E transformaram um agente criativo mas falho em um produto deterministico. Terceiro, a conclusao arquitetural a que os proprios dados nos levaram, um agente nao basta, sao tres.

---

## Ato 1: A Motivacao e o Desafio

## Slide 1: Abertura e Contexto
- **Titulo do Slide:** O Squad Agentic Builder e a Promessa Agentica
- **Fala Sugerida:** "Bom dia a todos. Hoje vamos contar a historia completa do Squad Agentic Builder, desde o motivo de ele existir ate a arquitetura a que chegamos. A promessa era incrivel, um agente de IA capaz de instanciar squads completas de desenvolvimento, com governanca, personas e processos prontos, em qualquer projeto novo. Mas essa historia comeca antes do agente. Ela comeca com um modelo de trabalho que ja funcionava."

## Slide 2: A Origem - Um Modelo que Funcionava em UM Projeto
- **Titulo do Slide:** O Problema Real, Replicar Sucesso
- **Fala Sugerida:** "Nos tinhamos um modelo de squad agentica rodando bem em um projeto real. Ledger de handoffs, mapa de dominios com donos por pasta, personas com fronteiras claras, quality gates, protocolo de worktrees. Tudo validado na pratica. A pergunta natural foi, como levamos isso para o proximo projeto? E para os dez seguintes? Copiar e colar na mao nao escala e degrada, cada copia manual esquece uma regra, adapta errado um caminho, dilui a governanca."
- **Pontos Chave:**
  - O ativo valioso nao era codigo, era um modelo de operacao comprovado.
  - Replicacao manual e lenta e corrompe o padrao a cada geracao.

## Slide 3: O Desafio - Generalizar e Muito Mais Dificil do que Parece
- **Titulo do Slide:** Extrair o Universal do Especifico
- **Fala Sugerida:** "Pegar o que funciona em um projeto e expandir para outros nao e nada facil. O modelo original estava impregnado do contexto de negocio onde nasceu. Suites de teste, manuais de QA, referencias de arquitetura, tudo citava artefatos daquele dominio especifico. Foi preciso um expurgo sistematico de todo o conhecimento legado e a separacao cirurgica entre o que e universal, a governanca, e o que e variavel, os caminhos e nomes de cada projeto. E ainda mais dificil quando a missao e um agente que gera toda a estrutura sozinho."
- **Pontos Chave:**
  - Template universal com injecao de variaveis, 19 pontos de flexibilidade mapeados um a um.
  - Motor deterministico de instanciacao em Python, o agente nao escreve arquivos na unha, ele preenche o contrato e roda o motor.
  - Cada residuo do projeto original que sobrevive no template nasce dentro de TODA squad nova. O custo de um vazamento e multiplicado.

---

## Ato 2: A Jornada dos Testes

## Slide 4: O Problema - O Caos das Alucinacoes
- **Titulo do Slide:** Criatividade vs. Determinismo
- **Fala Sugerida:** "Quando rodamos os primeiros testes nos cenarios mais complexos, como clientes exigindo integracao com o Jira ou usando estruturas de pastas excentricas, o agente comecou a falhar miseravelmente. O Pass Rate despencou para 0%."
- **Pontos Chave:**
  - **Fuga do Sandbox:** A IA tentava instalar arquivos fora da pasta de projeto acordada na entrevista.
  - **Quebra de Contrato:** Em vez de retornar um JSON perfeito com as 19 chaves obrigatorias, o modelo esquecia a barra no final dos caminhos, inventava valores de configuracao de memoria em vez de copiar do contrato, ou decidia escrever scripts do zero.

## Slide 5: A Descoberta no Harness (V3 e V8)
- **Titulo do Slide:** Monitorando o Fracasso
- **Fala Sugerida:** "A unica forma de enxergar isso foi gracas a nossa bateria de testes E2E. Um simulador de usuario conversa com o agente de verdade, e oito verificadores deterministicos auditam o resultado no disco. Os avaliadores V3, o contrato JSON, e V8, o alvo do sandbox, acusaram o golpe. Enquanto um humano executando o agente manualmente poderia nao notar um erro silencioso num arquivo de configuracao, o teste E2E logou e reprovou a IA sem piedade."
- **Pontos Chave:** "Testar agentes nao e como testar software deterministico. O agente toma decisoes dinamicas. O Harness atua como um inspetor implacavel, e ainda gera uma taxonomia automatica de falhas que nos disse exatamente onde atacar."

## Slide 6: A Solucao - O Guarda-Corpo Deterministico
- **Titulo do Slide:** Blindando a IA contra si mesma
- **Fala Sugerida:** "A virada de chave nao foi trocar para um modelo mais caro ou refazer o prompt gigante. A virada foi o acoplamento de ferramentas classicas da engenharia de software ao fluxo do agente. Criamos o validador de configuracao e os bloqueios preventivos de sandbox."
- **Como Funciona:** "Ensinamos o agente a: 1. Escrever o JSON. 2. Ele mesmo rodar o validador no terminal. 3. Se quebrar, ele le o log de erro e conserta o proprio erro antes de continuar. Ou seja, criamos um laco de auto-correcao em tempo de execucao. E o que ele nao consegue corrigir, o harness bloqueia na hora, como uma tentativa de instalar fora do diretorio combinado."

## Slide 7: Os Resultados - A Caminho dos 100%
- **Titulo do Slide:** De 0% a 100% de Pass Rate
- **Fala Sugerida:** "Com a introducao do validador de schema e das protecoes de sandbox no harness, rodamos nossa bateria contra os cenarios complexos. O resultado?"
- **Impacto:** "Batemos 8/8 verificadores passando nos cenarios estabilizados. O agente nao tem mais margem para alucinar a infraestrutura base. Ele so avanca se o output estiver estruturalmente perfeito. E a mesma bateria mede modelos lado a lado, entao a escolha de qual modelo opera o squad-agentic-builder virou decisao baseada em dados, nao em opiniao."

---

## Ato 3: A Conclusao Arquitetural

## Slide 8: A Licao Final - Nao e Um Agente, Sao Tres
- **Titulo do Slide:** A Trindade da Replicacao
- **Fala Sugerida:** "E aqui esta a conclusao mais importante do projeto. Ao tentar replicar o funcionamento completo do modelo original, entendemos que um unico agente nao da conta. A replicacao fiel exige tres agentes especializados."
- **Pontos Chave:**
  - **Agente 1, o Construtor de Estrutura.** O Squad Agentic Builder de hoje. Entrevista, contrato de 19 variaveis, motor de instanciacao. Entrega a fundacao da squad.
  - **Agente 2, o Gerador de Guardrails de Reviewer.** Configura para cada projeto os analisadores estaticos que o revisor usa como lei, Checkstyle, ArchUnit, regras de lint especificas da stack e da arquitetura daquela squad.
  - **Agente 3, o Gerador de Guardrails de QA.** Monta a malha de validacao de qualidade especifica do projeto, contratos de teste, gates de cobertura e verificacoes executaveis do dominio.
  - "Atencao ao ponto central. Nao estamos falando de relatorios ou documentos. Estamos falando de analisadores estaticos executaveis, especificos de cada projeto, que complementam os guardrails globais da organizacao. Guardrail que nao roda em pipeline e apenas opiniao."

## Slide 9: Conclusao
- **Titulo do Slide:** Agentes em Producao exigem Testes e Especializacao
- **Fala Sugerida:** "Duas licoes ficam. Primeira, agentes baseados em LLMs brilham na tomada de decisao, mas falham em rigor sintatico, e o unico jeito de escalar IA generativa e com infraestrutura robusta de E2E Evals e validadores coercitivos. Segunda, generalizar um modelo de trabalho e um problema de engenharia serio, e a resposta madura foi especializar, um agente para a estrutura, um para os guardrails de revisao, um para os guardrails de qualidade. Hoje o construtor de estrutura esta maduro e medido, e a trindade completa e o nosso Roadmap."
- **Call to Action:** "Abrimos agora para duvidas e proximos passos do Roadmap!"
