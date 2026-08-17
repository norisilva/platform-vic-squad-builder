# Changelog

## [1.3.0] - 2026-08-16

### Adicionado
- **Instalacao Global (User Profile)**: Suporte para instalar agentes globalmente em `~/.copilot` e `~/.claude`, os tornando onipresentes em todas as pastas da IDE.
- Menu interativo CLI adicionado ao `instalar.py` para escolher entre instalacao Global ou em Projeto.

### Modificado
- Arquitetura Centralizada: Remocao completa da pasta intermediaria `targets/`. O instalador agora le o agente e skills fonte e gera dinamicamente os metadados (como `tools` e `infer`) baseando-se no cliente alvo em tempo real de execucao.
- `instalar_gui.py` totalmente refatorado com injeccao de dependencia, corrigindo APIs quebradas e adicionando suporte a Desinstalacao, Atualizacao e Instalacao no novo paradigma Global.
- `example-squad` renomeado para `example-project` para refletir melhor a estruturacao pratica de um repositorio de software.
- Documentacao em `docs/INSTALACAO.md` e `README.md` atualizadas com as instrucoes corretas.
## [1.2.0] - 2026-08-16

### Adicionado
- Suporte estrutural ao GitHub Copilot.
- Criacao da pasta \	argets/\ para separar os artefatos implantaveis de Claude Code (\	argets/claude\) e GitHub Copilot (\	argets/copilot\).
- Instrucoes globais especificas para Copilot em \	argets/copilot/copilot-instructions.md\.
- Fixture de teste para projetos em Copilot (\ixtures/squad-copilot\).

### Modificado
- Script \instalar.py\ atualizado com suporte aos parametros \--cliente\ e \--repo-destino\.
- Documentacao revisada para explicar a arvore de instalacao unificada.
## [1.1.0] - 2026-08-16

### Adicionado
- Script de instalacao portavel \instalar.py\ substituindo o antigo em PowerShell.
- Hook de \pre-commit\ funcional em \skills/squad-setup/referencias/pre-commit.template\.
- `example-project/`: Estrutura modelo funcional ilustrando a correta montagem da doutrina.

### Modificado
- Fixtures de teste homogeneizadas para representar o design atual com codigo restrito a \src/\ e configuracoes em \.squad/\.
## [1.0.0] - 2026-08-16

### Adicionado
- Criacao do repositorio `squad-consultor` como unica fonte de verdade.
- Agente `squad-consultor.agent.md`.
- Skills migradas: `squad-setup`, `squad-preselecao`, `squad-validation`, `squad-troubleshoot`.
- Script de instalacao `instalar.ps1` e documentacao em `docs/INSTALACAO.md`.
- Fixtures de teste sinteticas (`squad-saudavel`, `squad-com-desvios`, `squad-em-operacao`) para validacao.


