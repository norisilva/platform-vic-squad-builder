# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.5-pre-alpha] - 2026-08-30

### Added
- `template/requirements.txt` vira a fonte unica de dependencias que o
  usuario normal precisa pra USAR a squad instanciada, separada de
  `evals/requirements.txt`, harness de avaliacao de quem desenvolve a
  propria Fabrica, agora oferecido a parte como "modo dev de IA"
  opcional em `iniciar_gui.bat`.
- `instalar_gui.py --diagnostico` roda as 5 checagens de ambiente
  (Python, pip, dependencias do projeto, GitHub CLI, autenticacao) sem
  abrir a GUI. `iniciar_gui.bat` chama esse mesmo diagnostico em vez de
  reimplementar as checagens em batch, uma unica fonte de verdade, e
  pula direto pra interface visual quando tudo ja esta pronto.
- `iniciar_gui.bat` ganha fallback de download direto do GitHub CLI
  quando o `winget` falta ou falha, recarrega o PATH da sessao apos a
  instalacao pra reconhecer o `gh` recem-instalado sem precisar abrir
  um terminal novo, confere autenticacao real via `gh auth status` em
  vez de so checar variavel de ambiente, com ponte automatica de
  `GITHUB_PAT` para `GITHUB_TOKEN`, e tenta corrigir sozinho falhas de
  `pip install` por certificado SSL interceptado por antivirus/proxy.
- Identidade visual de terminal, azul e laranja da marca, no
  `instalar.py`, `instalar_gui.py` e `iniciar_gui.bat`.

### Changed
- Consolida os arquivos de demo soltos na raiz de `demo/` dentro de
  `demo/prompts/`.
- Remove a secao de licenca do `README.md` e `README.en.md`.

### Removed
- Remove os agentes e skills legados em `.claude/agents/` e
  `.claude/skills/`, ja substituidos pelas versoes atuais em `agent/`
  e `skills/`, e o `copilot-instructions.md` obsoleto.

### Fixed
- Instalador de Python sem administrador, opcao 1 de
  `iniciar_gui.bat`, para de pedir UAC por causa da flag
  `InstallLauncherAllUsers`, que vem ligada por padrao no instalador
  oficial independente de `InstallAllUsers`.

## [0.1.4-pre-alpha] - 2026-08-29

### Added
- `iniciar_gui.bat` vira preparo de ambiente completo, pergunta escopo
  de instalacao, usuario ou administrador, checa e repara o pip,
  ajeita o PATH da pasta de scripts do usuario, instala
  `evals/requirements.txt`, checa e instala o GitHub CLI via winget,
  orienta a gerar um token classico com escopo repo, SPEC-066.
- Instalador visual ganha o card "Ambiente Tecnico" no painel
  pos-instalacao, autenticacao do GitHub verificada de verdade via
  `gh auth status`, nao so presenca de variavel de ambiente, com
  opcao explicita de nao usar o GitHub CLI agora, SPEC-066.
- Etapa "Calado do Navio" ganha o botao "Criar pra mim a estrutura
  proposta", materializa no disco a arvore ilustrativa de pastas com
  nomes editaveis pelo operador, SPEC-067.
- Etapa "O Desafio" do instalador e o hero de `docs/index.html` trocam
  o texto animado por um video de abertura com narracao em PT-BR.

### Fixed
- Teste de fogo e abertura no VS Code do instalador visual so liberam
  depois do ambiente resolvido, pip e autenticacao do GitHub, ou
  opt-out explicito, evitando o operador chegar no chat com o ambiente
  quebrado sem saber.
- Aviso de soberania humana, SPEC-065, movido pra antes do botao de
  abrir o VS Code, com aceite explicito obrigatorio via checkbox.

## [0.1.3-pre-alpha] - 2026-08-28

### Fixed
- Restaura o modulo `scripts/formato_cliente_adapter.py`, idempotencia real
  de formato de cliente ao encadear traducao, e os 4 testes dedicados,
  apagados por engano numa sincronizacao de branch local desatualizada
  contra `main`.
- Restaura `agent/squad-montador.agent.md` (passo `--formato-cliente`),
  `instalar.py`, `scripts/squad_builder.py` e `scripts/squad_instantiator.py`,
  suporte real a flag e ao marcador de formato instalado, revertidos pela
  mesma sincronizacao.
- Restaura a secao "Personas de produto no Copilot Chat" em
  `template/.github/copilot-profiles/default.md` e
  `java-microservices-agentic.md`, propagada de volta pras fixtures
  `hub-simulado` e `unico-migrado`.
- Restaura a secao "Resolucao do refinamento" de
  `specifications/SPEC-061-formato-copilot-para-personas-de-produto.md`.

## [0.1.2-pre-alpha] - 2026-08-28

### Added
- Aviso destacado de soberania humana quando personas divergem, callout
  novo em `docs/guia-do-usuario.html` e bloco na UI do instalador,
  reafirmando que a decisao final entre personas em desacordo e sempre
  humana, nunca da IA, SPEC-065.

### Fixed
- Gate 1 de `QUALITY_GATES.md` cobrava prova fora do proprio checklist
  normativo, contrato versionado, aprovacao formal de topologia,
  benchmark e teste de failover, nenhum desses itens existe no Gate 1.
  Virou tabela numerada com coluna de fonte da evidencia e regra de teto
  de prova por fase, vic-arch para de cobrar prova medida de
  vic-solution-arch antes do Gate 3, SPEC-064.

## [0.1.1-pre-alpha] - 2026-08-27

### Added
- Golden path do instalador, Copilot vira formato padrao de instalacao,
  selecao da skill squad-triagem passa a ser obrigatoria e a
  pos-instalacao ensina o caminho certo pro usuario seguir, SPEC-060.
- Materializacao de `.github/agents` pros agentes isolados de produto,
  SPEC-062.
- Subagente real no ramo Copilot, preserva tools por agente na
  instalacao, SPEC-057.

### Changed
- Handoff sem Drama generalizado no squad-triagem, deixa de ser
  amarrado a um agente so, SPEC-058.
- Documentacao registra SPEC-057, SPEC-058, SPEC-059, SPEC-061 e
  SPEC-062, fecha doutrina de que persona de produto nunca ganha
  formato Copilot nativo.

## [0.1.0-pre-alpha] - 2026-08-27

### Added
- Selecao dinamica de perfil de instrucoes do Copilot conforme o tipo de
  projeto, perfil generico e perfil especifico pra stack Java
  microsservicos, escolhidos automaticamente na instanciacao da squad.
- Persona vic-solution-arch, dona do C4 Model e das integracoes externas,
  com deck fundacional de cards de arquitetura na instanciacao de toda
  squad nova.
- Scaffolding inicial da extensao VS Code VicPilot, projeto TypeScript
  compilando em `vic-pilot/`, funcionalidade completa ainda em
  desenvolvimento.
- Versao em ingles da documentacao principal, `README.en.md` e paginas
  correspondentes em `docs/`.

### Changed
- Identidade de marca migrada de squad-agentic-builder para Vic, dividida
  em VicFramework o template estrutural, VicEngine o ecossistema de
  agentes e scripts, e VicPilot a extensao companheira de VS Code.

## [1.3.0] - 2026-08-16

### Added
- **Instalacao Global (User Profile)**: Suporte para instalar agentes globalmente em `~/.copilot` e `~/.claude`, os tornando onipresentes em todas as pastas da IDE.
- Menu interativo CLI adicionado ao `instalar.py` para escolher entre instalacao Global ou em Projeto.

### Changed
- Arquitetura Centralizada: Remocao completa da pasta intermediaria `targets/`. O instalador agora le o agente e skills fonte e gera dinamicamente os metadados (como `tools` e `infer`) baseando-se no cliente alvo em tempo real de execucao.
- `instalar_gui.py` totalmente refatorado com injeccao de dependencia, corrigindo APIs quebradas e adicionando suporte a Desinstalacao, Atualizacao e Instalacao no novo paradigma Global.
- `example-squad` renomeado para `example-project` para refletir melhor a estruturacao pratica de um repositorio de software.
- Documentacao em `docs/INSTALACAO.md` e `README.md` atualizadas com as instrucoes corretas.

## [1.2.0] - 2026-08-16

### Added
- Suporte estrutural ao GitHub Copilot.
- Criacao da pasta `targets/` para separar os artefatos implantaveis de Claude Code (`targets/claude`) e GitHub Copilot (`targets/copilot`).
- Instrucoes globais especificas para Copilot em `targets/copilot/copilot-instructions.md`.
- Fixture de teste para projetos em Copilot (`fixtures/squad-copilot`).

### Changed
- Script `instalar.py` atualizado com suporte aos parametros `--cliente` e `--repo-destino`.
- Documentacao revisada para explicar a arvore de instalacao unificada.

## [1.1.0] - 2026-08-16

### Added
- Script de instalacao portavel `instalar.py` substituindo o antigo em PowerShell.
- Hook de `pre-commit` funcional em `skills/squad-setup/referencias/pre-commit.template`.
- `example-project/`: Estrutura modelo funcional ilustrando a correta montagem da doutrina.

### Changed
- Fixtures de teste homogeneizadas para representar o design atual com codigo restrito a `src/` e configuracoes em `.squad/`.

## [1.0.0] - 2026-08-16

### Added
- Criacao do repositorio `squad-consultor` como unica fonte de verdade.
- Agente `squad-consultor.agent.md`.
- Skills migradas: `squad-setup`, `squad-preselecao`, `squad-validation`, `squad-troubleshoot`.
- Script de instalacao `instalar.ps1` e documentacao em `docs/INSTALACAO.md`.
- Fixtures de teste sinteticas (`squad-saudavel`, `squad-com-desvios`, `squad-em-operacao`) para validacao.
