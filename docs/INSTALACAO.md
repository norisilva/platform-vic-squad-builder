# Instalacao do squad-consultor

Este repositorio e a **fonte de verdade** do produto `squad-consultor`. A doutrina oficial e todas as evolucoes de arquivos (agente e skills) devem ser feitas exclusivamente aqui na pasta `skills/` e `agent/`. 

O consultor suporta multiplos clientes de IA: **Claude Code** e **GitHub Copilot**. 
O script de instalacao se encarrega de implantar os artefatos corretos da pasta `targets/` no seu ambiente.

## Paradigma Local (Workspace)

O `squad-consultor` opera estritamente no paradigma de agente de projeto (workspace). Ele nao e instalado de forma global na maquina do usuario. Em vez disso, ele e injetado dentro da pasta oculta da IDE correspondente (`.github/` ou `.claude/`) diretamente no repositorio alvo que deseja auditar. Isso elimina atritos de carregamento e garante que qualquer membro do time tera acesso ao agente ao clonar o repositorio.

## Instalacao via Interface Grafica (Windows - Recomendado para PMs/Executivos)

Se voce utiliza Windows e prefere uma experiencia mais visual, ou caso nao possua o ambiente Python configurado, basta dar um **duplo clique** no arquivo `iniciar_gui.bat` localizado na raiz deste repositorio. 

Esse script e responsavel por:
1. Verificar se o Python existe na maquina. Se nao existir, ele baixara e instalara o Python 3.11 silenciosamente.
2. Iniciar um servidor local leve e abrir automaticamente a **Interface Visual** no seu navegador.
3. Atraves do painel no navegador, voce podera instalar, atualizar ou remover os agentes (para formato Claude ou Copilot) com apenas um clique, tanto no perfil Global quanto em projetos locais.

## Instalacao via Linha de Comando (CLI)

Para desenvolvedores que preferem o terminal, basta rodar o script `instalar.py` passando o diretorio alvo.

```bash
python instalar.py --destino C:/caminho/para/seu/projeto
```

Se executado sem argumentos, o script usara a pasta corrente como destino:

```bash
cd C:/caminho/para/seu/projeto
python /caminho/do/squad-consultor/instalar.py
```

O script ira:
1. Criar a estrutura `.github/agents/` e `.github/skills/` (para o Copilot).
2. Criar a estrutura `.claude/agents/` e `.claude/skills/` (para o Claude Code).
3. Copiar a identidade do agente consultor e todas as skills especializadas para ambas as pastas simultaneamente.

A partir desse momento, ao abrir a IDE na pasta do seu projeto, tanto o GitHub Copilot quanto o Claude Code reconhecerao o subagente e o carregarao de forma estavel e confiavel.
