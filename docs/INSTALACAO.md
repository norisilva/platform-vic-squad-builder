# Instalacao do squad-agentic-builder

Este repositorio e a **fonte de verdade** do produto `squad-agentic-builder`. A doutrina oficial e todas as evolucoes de arquivos (agente e skills) devem ser feitas exclusivamente aqui na pasta `skills/` e `agent/`. 

O squad-agentic-builder suporta multiplos clientes de IA: **Claude Code** e **GitHub Copilot**. 
O script de instalacao se encarrega de ler a estrutura base e gerar dinamicamente os artefatos com as propriedades corretas no seu ambiente.

## Modos de Operacao (Global vs Projeto)

O `squad-agentic-builder` opera em dois paradigmas de instalacao:

1. **Instalacao Global (Recomendado):** O agente e injetado diretamente no perfil do seu usuario (ex: `~/.copilot` ou `~/.claude`). Com isso, o squad-agentic-builder estara disponivel de forma onipresente em qualquer projeto que voce abra na IDE.
2. **Instalacao Local (Workspace):** O agente e injetado dentro da pasta oculta da IDE correspondente (`.github/` ou `.claude/`) diretamente no repositorio alvo. E o modo que monta squad nova, unico jeito de instalar o motor da pipeline, e que tambem serve pra auditar esse repositorio depois. Isso garante que qualquer membro do time tera acesso ao agente ao clonar o repositorio, sem instalacao adicional.

Pra montar squad nova o modo Global sozinho nao basta, o motor da pipeline, `.squad-consultor/`, so e instalado em modo Projeto. Use `--destino` apontando pro caminho do projeto alvo, ou escolha Projeto no menu interativo ou na GUI. Modo Global cobre as skills de auditoria e diagnostico, que sao auto-contidas.

## Instalacao via Interface Grafica, Windows, recomendado para PMs e Executivos

Se voce utiliza Windows e prefere uma experiencia mais visual, ou caso nao possua o ambiente Python configurado, basta dar um **duplo clique** no arquivo `iniciar_gui.bat` localizado na raiz deste repositorio. 

Esse script e responsavel por:
1. Verificar se o Python existe na maquina. Se nao existir, ele baixara e instalara o Python 3.11 silenciosamente.
2. Iniciar um servidor local leve e abrir automaticamente a **Interface Visual** no seu navegador.
3. Atraves do painel no navegador, voce podera instalar os agentes com apenas um clique, escolhendo formato Claude, Copilot ou os dois, tanto no perfil Global quanto em projetos locais. O botao de remover sempre apaga os dois formatos juntos, sem respeitar a escolha de formato da tela. O botao de atualizar roda so um `git pull` no proprio clone deste repositorio, sem respeitar Global ou Projeto nem o campo de URL do fork, veja a secao Atualizar e desinstalar abaixo pra atualizar um projeto ja instalado de verdade.

Atencao, a tela abre no modo Global por padrao, escolha Projeto Especifico e preencha o campo do caminho pra montar squad nova, campo vazio nesse modo instala dentro deste proprio repositorio squad-agentic-builder em vez do seu projeto.

## Instalacao via Linha de Comando (CLI)

Para desenvolvedores que preferem o terminal, basta rodar o script `instalar.py` de dentro do clone deste repositorio squad-agentic-builder, nunca de dentro do projeto alvo, ele nao existe la.

```bash
python instalar.py
```

O script possui um menu interativo que lhe perguntara qual o modo desejado:
```text
Operacao no perfil Global (recomendado) ou em um Projeto especifico?
Digite G para Global ou P para Projeto [G/p]:
```

Se a opcao escolhida for **Global**, os arquivos serao criados na pasta de usuario (`~/.copilot` e `~/.claude`).
Se a opcao escolhida for **Projeto**, ele perguntara o caminho do repositorio alvo (assumindo `projects/your-project` como padrao).

Tambem e possivel automatizar passando flags diretamente:
```bash
# Para forcar instalacao global
python instalar.py --global-install

# Para instalar em um projeto especifico sem prompt de Global ou Projeto
python instalar.py --destino "C:/caminho/para/seu/projeto"
```

Use aspas no caminho se ele tiver espaco, comum em pasta de usuario do Windows. Mesmo com `--destino`, o script ainda pergunta no terminal se o formato e Claude, Copilot ou os dois, nao ha flag pra pular essa pergunta hoje, responda de acordo com a IDE que voce usa.

O script ira:
1. Criar a estrutura correta de destino (`agents/` e `skills/`).
2. Adaptar dinamicamente o arquivo do agente (ajustando `tools` e a opcao `infer` de acordo com a sintaxe exigida pelo Claude e Copilot).
3. Copiar as skills especializadas pra pasta ou pastas do formato escolhido na pergunta anterior, so pra ambas se voce escolher a opcao 3.

A partir desse momento, ao abrir a IDE, tanto o GitHub Copilot quanto o Claude Code reconhecerao o subagente e o carregarao de forma estavel e confiavel.

## Atualizar e desinstalar

Pra atualizar as fontes do squad-agentic-builder a partir do repositorio remoto do GitHub, usando o controle de versao `.version`, rode, de dentro do clone do squad-agentic-builder,

```bash
python instalar.py --update
```

Pra puxar de um fork especifico em vez do repositorio oficial

```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

Atencao, isso atualiza so as fontes dentro deste clone. Nenhum projeto que ja recebeu a instalacao e tocado automaticamente. Pra um projeto ja instalado receber a atualizacao, rode `--destino` de novo apontando pro caminho dele, depois do update das fontes.

Pra remover de um projeto alvo, modo Projeto, os arquivos de agente, as skills instaladas e o motor `.squad-consultor/` inteiro, rode, tambem de dentro do clone do squad-agentic-builder, com `--destino` apontando pro mesmo caminho usado na instalacao

```bash
python instalar.py --uninstall --destino "caminho/para/o/seu/projeto"
```

Pra remover uma instalacao em modo Global

```bash
python instalar.py --uninstall --global-install
```

Atencao, a mensagem de sucesso aparece mesmo quando nenhum arquivo e encontrado pra remover, ela nao confirma que algo de fato foi apagado. Se voce nao tem certeza de qual modo instalou, confira `~/.claude`, `~/.copilot`, ou `.claude`, `.github` e `.squad-consultor` dentro do projeto, antes e depois de rodar o uninstall.

## E depois de instalar

Ja tem os agentes reconhecidos pela IDE, falta so comecar. Os passos literais pra montar a primeira squad, incluindo um jeito de chamar o agente, ficam em [comece-aqui.md](comece-aqui.md).
