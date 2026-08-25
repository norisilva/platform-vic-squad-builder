# Roteiro de Apresentação: Vic Squad Builder, da Motivação à Arquitetura Final

Este roteiro foi desenhado para ser apresentado a stakeholders, times de engenharia ou diretorias. A narrativa tem três atos. Primeiro, por que construímos o agente e por que generalizar um modelo que funciona é muito mais difícil do que parece. Segundo, como os testes E2E transformaram um agente criativo mas falho em um produto determinístico. Terceiro, a conclusão arquitetural a que os próprios dados nos levaram, um agente não basta, são três.

---

## Ato 1: A Motivação e o Desafio

## Slide 1: Abertura e Contexto
- **Título do Slide:** O Vic Squad Builder e a Promessa Agêntica
- **Fala Sugerida:** "Bom dia a todos. Hoje vamos contar a história completa do Vic Squad Builder, desde o motivo de ele existir até a arquitetura a que chegamos. A promessa era incrível, um agente de IA capaz de instanciar squads completas de desenvolvimento, com governança, personas e processos prontos, em qualquer projeto novo. Mas essa história começa antes do agente. Ela começa com um modelo de trabalho que já funcionava."

## Slide 2: A Origem - Um Modelo que Funcionava em UM Projeto
- **Título do Slide:** O Problema Real, Replicar Sucesso
- **Fala Sugerida:** "Nós tínhamos um modelo de squad agêntica rodando bem em um projeto real. Ledger de handoffs, mapa de domínios com donos por pasta, personas com fronteiras claras, quality gates, protocolo de worktrees. Tudo validado na prática. A pergunta natural foi, como levamos isso para o próximo projeto? E para os dez seguintes? Copiar e colar na mão não escala e degrada, cada cópia manual esquece uma regra, adapta errado um caminho, dilui a governança."
- **Pontos Chave:**
  - O ativo valioso não era código, era um modelo de operação comprovado.
  - Replicação manual é lenta e corrompe o padrão a cada geração.

## Slide 3: O Desafio - Generalizar é Muito Mais Difícil do que Parece
- **Título do Slide:** Extrair o Universal do Específico
- **Fala Sugerida:** "Pegar o que funciona em um projeto e expandir para outros não é nada fácil. O modelo original estava impregnado do contexto de negócio onde nasceu. Suítes de teste, manuais de QA, referências de arquitetura, tudo citava artefatos daquele domínio específico. Foi preciso um expurgo sistemático de todo o conhecimento legado e a separação cirúrgica entre o que é universal, a governança, e o que é variável, os caminhos e nomes de cada projeto. É ainda mais difícil quando a missão é um agente que gera toda a estrutura sozinho."
- **Pontos Chave:**
  - Template universal com injeção de variáveis, 19 pontos de flexibilidade mapeados um a um.
  - Motor determinístico de instanciação em Python, o agente não escreve arquivos na unha, ele preenche o contrato e roda o motor.
  - Cada resíduo do projeto original que sobrevive no template nasce dentro de TODA squad nova. O custo de um vazamento é multiplicado.

---

## Ato 2: A Jornada dos Testes

## Slide 4: O Problema - O Caos das Alucinações
- **Título do Slide:** Criatividade vs. Determinismo
- **Fala Sugerida:** "Quando rodamos os primeiros testes nos cenários mais complexos, como clientes exigindo integração com o Jira ou usando estruturas de pastas excêntricas, o agente começou a falhar miseravelmente. O Pass Rate despencou para 0%."
- **Pontos Chave:**
  - **Fuga do Sandbox:** A IA tentava instalar arquivos fora da pasta de projeto acordada na entrevista.
  - **Quebra de Contrato:** Em vez de retornar um JSON perfeito com as 19 chaves obrigatórias, o modelo esquecia a barra no final dos caminhos, inventava valores de configuração de memória em vez de copiar do contrato, ou decidia escrever scripts do zero.

## Slide 5: A Descoberta no Harness (V3 e V8)
- **Título do Slide:** Monitorando o Fracasso
- **Fala Sugerida:** "A única forma de enxergar isso foi graças à nossa bateria de testes E2E. Um simulador de usuário conversa com o agente de verdade, e oito verificadores determinísticos auditam o resultado no disco. Os avaliadores V3, o contrato JSON, e V8, o alvo do sandbox, acusaram o golpe. Enquanto um humano executando o agente manualmente poderia não notar um erro silencioso num arquivo de configuração, o teste E2E logou e reprovou a IA sem piedade."
- **Pontos Chave:** "Testar agentes não é como testar software determinístico. O agente toma decisões dinâmicas. O Harness atua como um inspetor implacável, e ainda gera uma taxonomia automática de falhas que nos disse exatamente onde atacar."

## Slide 6: A Solução - O Guarda-Corpo Determinístico
- **Título do Slide:** Blindando a IA contra si mesma
- **Fala Sugerida:** "A virada de chave não foi trocar para um modelo mais caro ou refazer o prompt gigante. A virada foi o acoplamento de ferramentas clássicas da engenharia de software ao fluxo do agente. Criamos o validador de configuração e os bloqueios preventivos de sandbox."
- **Como Funciona:** "Ensinamos o agente a: 1. Escrever o JSON. 2. Ele mesmo rodar o validador no terminal. 3. Se quebrar, ele lê o log de erro e conserta o próprio erro antes de continuar. Ou seja, criamos um laço de auto-correção em tempo de execução. E o que ele não consegue corrigir, o harness bloqueia na hora, como uma tentativa de instalar fora do diretório combinado."

## Slide 7: Os Resultados - A Caminho dos 100%
- **Título do Slide:** De 0% a 100% de Pass Rate
- **Fala Sugerida:** "Com a introdução do validador de schema e das proteções de sandbox no harness, rodamos nossa bateria contra os cenários complexos. O resultado?"
- **Impacto:** "Batemos 8/8 verificadores passando nos cenários estabilizados. O agente não tem mais margem para alucinar a infraestrutura base. Ele só avança se o output estiver estruturalmente perfeito. E a mesma bateria mede modelos lado a lado, então a escolha de qual modelo opera o Vic Squad Builder virou decisão baseada em dados, não em opinião."

---

## Ato 3: A Conclusão Arquitetural

## Slide 8: A Lição Final - Não é Um Agente, São Três
- **Título do Slide:** A Trindade da Replicação
- **Fala Sugerida:** "E aqui está a conclusão mais importante do projeto. Ao tentar replicar o funcionamento completo do modelo original, entendemos que um único agente não dá conta. A replicação fiel exige três agentes especializados."
- **Pontos Chave:**
  - **Agente 1, o Construtor de Estrutura.** O Vic Squad Builder de hoje. Entrevista, contrato de 19 variáveis, motor de instanciação. Entrega a fundação da squad.
  - **Agente 2, o Gerador de Guardrails de Reviewer.** Configura para cada projeto os analisadores estáticos que o revisor usa como lei, Checkstyle, ArchUnit, regras de lint específicas da stack e da arquitetura daquela squad.
  - **Agente 3, o Gerador de Guardrails de QA.** Monta a malha de validação de qualidade específica do projeto, contratos de teste, gates de cobertura e verificações executáveis do domínio.
  - "Atenção ao ponto central. Não estamos falando de relatórios ou documentos. Estamos falando de analisadores estáticos executáveis, específicos de cada projeto, que complementam os guardrails globais da organização. Guardrail que não roda em pipeline é apenas opinião."

## Slide 9: Conclusão
- **Título do Slide:** Agentes em Produção exigem Testes e Especialização
- **Fala Sugerida:** "Duas lições ficam. Primeira, agentes baseados em LLMs brilham na tomada de decisão, mas falham em rigor sintático, e o único jeito de escalar IA generativa é com infraestrutura robusta de E2E Evals e validadores coercitivos. Segunda, generalizar um modelo de trabalho é um problema de engenharia sério, e a resposta madura foi especializar, um agente para a estrutura, um para os guardrails de revisão, um para os guardrails de qualidade. Hoje o construtor de estrutura está maduro e medido, e a trindade completa é o nosso Roadmap."
- **Call to Action:** "Abrimos agora para dúvidas e próximos passos do Roadmap!"
