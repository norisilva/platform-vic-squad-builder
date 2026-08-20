# Instalacao do squad-agentic-builder

Este repositorio e a **fonte de verdade** do produto `squad-agentic-builder`. A doutrina oficial e todas as evolucoes de arquivos (agente e skills) devem ser feitas exclusivamente aqui na pasta `skills/` e `agent/`. 

O squad-agentic-builder suporta multiplos clientes de IA: **Claude Code** e **GitHub Copilot**. 
O script de instalacao se encarrega de ler a estrutura base e gerar dinamicamente os artefatos com as propriedades corretas no seu ambiente.

## Modos de Operacao (Global vs Projeto)

O `squad-agentic-builder` opera em dois paradigmas de instalacao:

1. **Instalacao Global (Recomendado):** O agente e injetado diretamente no perfil do seu usuario (ex: `~/.copilot` ou `~/.claude`). Com isso, o squad-agentic-builder estara disponivel de forma onipresente em qualquer projeto que voce abra na IDE.
2. **Instalacao Local (Workspace):** O agente e injetado dentro da pasta oculta da IDE correspondente (`.github/` ou `.claude/`) diretamente no repositorio alvo que deseja auditar. Isso garante que qualquer membro do time tera acesso ao agente ao clonar o repositorio, sem instalacao adicional.

## Instalacao via Interface Grafica (Windows - Recomendado para PMs/Executivos)

Se voce utiliza Windows e prefere uma experiencia mais visual, ou caso nao possua o ambiente Python configurado, basta dar um **duplo clique** no arquivo `iniciar_gui.bat` localizado na raiz deste repositorio. 

Esse script e responsavel por:
1. Verificar se o Python existe na maquina. Se nao existir, ele baixara e instalara o Python 3.11 silenciosamente.
2. Iniciar um servidor local leve e abrir automaticamente a **Interface Visual** no seu navegador.
3. Atraves do painel no navegador, voce podera instalar, atualizar ou remover os agentes (para formato Claude ou Copilot) com apenas um clique, tanto no perfil Global quanto em projetos locais.

## Instalacao via Linha de Comando (CLI)

Para desenvolvedores que preferem o terminal, basta rodar o script `instalar.py` na raiz do projeto.

```bash
python instalar.py
```

O script possui um menu interativo que lhe perguntara qual o modo desejado:
```text
Deseja instalar no perfil Global (recomendado) ou em um Projeto especifico?
Digite G para Global ou P para Projeto [G/p]:
```

Se a opcao escolhida for **Global**, os arquivos serao criados na pasta de usuario (`~/.copilot` e `~/.claude`).
Se a opcao escolhida for **Projeto**, ele perguntara o caminho do repositorio alvo (assumindo `projects/your-project` como padrao).

Tambem e possivel automatizar passando flags diretamente:
```bash
# Para forcar instalacao global
python instalar.py --global-install

# Para instalar em um projeto especifico sem prompt
python instalar.py --destino C:/caminho/para/seu/projeto
```

O script ira:
1. Criar a estrutura correta de destino (`agents/` e `skills/`).
2. Adaptar dinamicamente o arquivo do agente (ajustando `tools` e a opcao `infer` de acordo com a sintaxe exigida pelo Claude e Copilot).
3. Copiar todas as skills especializadas para ambas as pastas simultaneamente.

A partir desse momento, ao abrir a IDE, tanto o GitHub Copilot quanto o Claude Code reconhecerao o subagente e o carregarao de forma estavel e confiavel.
