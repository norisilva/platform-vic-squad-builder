# Squad Consultor

[English](README.md) | [Portugues](README.pt-br.md)

O Squad Consultor e um conjunto de ferramentas de arquitetura, validacao e diagnostico voltado para squads agenticas autonomas em ambientes de desenvolvimento orientados por IA. Este repositorio atua como a unica fonte de verdade da doutrina de squads agenticas, aplicando invariantes de engenharia e identificando desvios arquiteturais.

## Visao Geral

O projeto fornece consultoria automatizada, auditoria de repositorios e diagnostico em tempo de execucao para projetos que adotam fluxos de trabalho com multiplos agentes. O consultor e desacoplado de regras de negocio especificas e pode ser aplicado de forma universal em qualquer repositorio que adote a metodologia.

## Metodologia

A doutrina baseia-se em dois pilares fundamentais.

### Os 6 Invariantes

Regras obrigatorias que asseguram a integridade de operacao das squads.

- Handoffs Orientados por Ledger. Toda transicao de tarefa e troca de contexto deve ocorrer exclusivamente por meio do ledger do dominio.
- Isolamento de Ferramentas por Persona. O acesso a ferramentas deve ser delimitado explicitamente para cada papel, sem vazamento de privilegios.
- Invocacao Explicita de Personas. Personas sao acionadas estritamente por identificador formal, nunca por inferencia de palavras-chave.
- Validadores Automatizados. Regras operacionais criticas devem possuir verificacao por ferramentas automaticas, linters, hooks de git ou esteiras de CI, e nao apenas descricao em texto.
- Governanca do Catalogo de Advisors. Especialistas globais e locais devem ser registrados e catalogados formalmente.
- Modo Degradado. A squad deve manter capacidade operacional mesmo quando buckets externos de especialistas estiverem inacessiveis.

### Os 10 Desvios e Anti-patterns

Praticas inadequadas mapeadas e identificadas durante as auditorias.

- Ativacao por Palavra-chave. Troca de contexto disparada por adivinhacao semantica em vez de roteamento explicito.
- Regra em Prosa sem Validador. Restricoes do sistema descritas apenas em texto sem verificadores automaticos correspondentes.
- Identificadores Externos Fixados no Codigo. Dependencia direta de caminhos locais, nomes de maquinas ou usuarios especificos.
- Persona Monolitica. Concentracao excessiva de responsabilidades de multiplos dominios em um unico agente.
- Handoff Fantasma. Transicao de tarefas sem o devido registro formal no ledger.
- Portoes de Verificacao Violados. Tarefas ou pull requests concluidos sem aprovacao dos criterios automatizados de aceite.
- Dominio sem Dono Definido. Trechos de codigo sem vinculacao clara a uma persona ou responsavel humano.
- Uso de Especialista Nao Catalogado. Invocacao direta de instrucoes externas sem registro formal.
- Bloqueio de Fluxo em Operacao. Tarefas travadas indefinidamente em execucao sem mecanismo de resolucao de timeout.
- Ingestao Indiscriminada de Contexto. Leitura massiva de arquivos que gera poluicao de contexto e perda de precisao do modelo.

## Guias de Uso

### 1. Passo a Passo Inicial para Montagem da Squad

Siga esta sequencia para estruturar e configurar uma nova squad do zero.

1. Instale as ferramentas no ambiente local executando `python instalar.py`.
2. Abra o repositorio do seu projeto no assistente de IA.
3. Inicie a sessao chamando `@squad-consultor` ou invocando a skill `squad-setup`.
4. Responda a entrevista estruturada de cinco blocos cobrindo metodo de trabalho, stack de codigo, infraestrutura, dominios do time e ambiente de IA.
5. Revise os artefatos gerados, incluindo a pasta `.squad/`, o ledger de handoffs e os hooks de validacao.
6. Execute a skill `squad-preselecao` para vincular os especialistas adequados a stack do projeto.
7. Execute a skill `squad-validation` para confirmar a conformidade inicial com zero desvios.

### 2. Passo a Passo Periodico para Validacao e Auditoria

Ciclo de governanca recomendado para manutencao continua da squad.

- **Frequencia recomendada** - Executar antes de releases, no fechamento de sprints ou apos refatoracoes estruturais.
- **Etapa 1 - Validacao Estatica** - Execute a skill `squad-validation` no repositorio para checar a integridade do ledger, o isolamento de ferramentas e a ausencia dos 10 desvios.
- **Etapa 2 - Diagnostico Operacional** - Em caso de itens travados ou handoffs com falhas, execute `squad-troubleshoot` para identificar gargalos no fluxo de execucao.
- **Etapa 3 - Correcao** - Aplique as recomendacoes indicadas pelo consultor e atualize os registros correspondentes no ledger.

## Componentes

A estrutura do projeto e dividida nos seguintes modulos.

### Agente

- `agent/squad-consultor.agent.md` - Persona principal de consultoria que conduz entrevistas estruturadas, coordena auditorias e propoe planos de correcao.

### Skills

- `skills/squad-setup` - Cria a estrutura inicial da squad, configurando pastas, ledgers e hooks.
- `skills/squad-preselecao` - Mapeia a stack tecnologica do projeto com os especialistas adequados.
- `skills/squad-validation` - Realiza a auditoria estatica do repositorio confrontando o codigo com os 6 invariantes e 10 desvios.
- `skills/squad-troubleshoot` - Analisa gargalos operacionais, travamentos de execucao e falhas de handoff.

### Arquitetura de Referencia e Fixtures

- `example-project/` - Template funcional demonstrando a disposicao correta de pastas e configuracoes.
- `fixtures/` - Repositorios sinteticos estruturados para testar o comportamento do consultor.

## Instalacao, Desinstalacao e Atualizacao

O consultor opera exclusivamente como um **agente de projeto (workspace)** ou de forma global na maquina. Ele e injetado no repositorio que voce deseja auditar, assegurando compatibilidade perfeita com Copilot e Claude Code.

### Instalar com Interface Grafica (Recomendado para PMs/Executivos)
Para usuarios Windows que preferem uma interface visual ou nao possuem o Python configurado na maquina, basta dar um **duplo clique** no arquivo `iniciar_gui.bat`.
Ele verificara se o Python existe, instalara silenciosamente caso necessario, e abrira o painel web no seu navegador. No painel voce podera instalar, atualizar ou remover os agentes com facilidade.

### Instalar
Para injetar o agente e as skills no seu ambiente de trabalho, execute o script apontando para o seu repositorio alvo:

```bash
python instalar.py --destino .
```
Ou instale globalmente com:
```bash
python instalar.py --global-install
```

### Desinstalar
Para remover o agente e as skills de um projeto:
```bash
python instalar.py --uninstall --destino .
```
Ou remova globalmente:
```bash
python instalar.py --uninstall --global-install
```

### Atualizar
O script de instalacao possui um mecanismo proprio de atualizacao por arquivo ZIP puxado direto do repositorio (baseado na versao do arquivo `.version`). Para atualizar a propria pasta onde o `squad-consultor` reside:
```bash
python instalar.py --update
```
Se voce fez um fork ou quiser baixar as atualizacoes de outro repositorio, basta informar a url:
```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

O comando criara a estrutura oculta da sua IDE localmente e copiara os arquivos do agente para dentro do projeto. Consulte `docs/INSTALACAO.md` para detalhes detalhados.

## Validacao e Testes

O diretorio `fixtures/` contem cenarios preparados para validar a precisao das analises.

- `fixtures/squad-saudavel` - Squad valida utilizada para verificar fluxos conformes.
- `fixtures/squad-com-desvios` - Squad contendo anti-patterns plantados para exercitar a deteccao de desvios.
- `fixtures/squad-em-operacao` - Squad com gargalos de execucao para testar ferramentas de diagnostico.

Para executar um teste em uma fixture.

1. Acesse o diretorio da fixture desejada dentro de `fixtures/`.
2. Inicie o assistente de IA.
3. Execute a skill correspondente ao objetivo, como `squad-validation` ou `squad-troubleshoot`.
