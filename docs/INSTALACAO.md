# Instalação do Vic Squad Builder

Este repositório é a **fonte de verdade** do produto `Vic Squad Builder`. A doutrina oficial e todas as evoluções de arquivos (agente e skills) devem ser feitas exclusivamente aqui na pasta `skills/` e `agent/`. 

O Vic Squad Builder suporta múltiplos clientes de IA: **Claude Code** e **GitHub Copilot**. 
O script de instalação se encarrega de ler a estrutura base e gerar dinamicamente os artefatos com as propriedades corretas no seu ambiente.

## Modos de Operação (Global vs Projeto)

O `Vic Squad Builder` opera em dois paradigmas de instalação:

1. **Instalação Global:** O agente é injetado diretamente no perfil do seu usuário (ex: `~/.copilot` ou `~/.claude`). Com isso, o Vic Squad Builder estará disponível de forma onipresente em qualquer projeto que você abra na IDE, mas só pras skills de auditoria e diagnóstico, o motor da pipeline não é provisionado nesse escopo.
2. **Instalação Local (Workspace, Recomendado):** O agente é injetado dentro da pasta oculta da IDE correspondente (`.github/` ou `.claude/`) diretamente no repositório alvo. É o modo que monta squad nova, único jeito de instalar o motor da pipeline, e que também serve pra auditar esse repositório depois. Isso garante que qualquer membro do time terá acesso ao agente ao clonar o repositório, sem instalação adicional.

Pra montar squad nova o modo Global sozinho não basta, o motor da pipeline, `.squad-consultor/`, só é instalado em modo Projeto. Use `--destino` apontando pro caminho do projeto alvo, ou escolha Projeto no menu interativo ou na GUI. Modo Global cobre as skills de auditoria e diagnóstico, que são auto-contidas.

## Instalação via Interface Gráfica, Windows, recomendado para PMs e Executivos

Se você utiliza Windows e prefere uma experiência mais visual, ou caso não possua o ambiente Python configurado, basta dar um **duplo clique** no arquivo `iniciar_gui.bat` localizado na raiz deste repositório. 

Esse script é responsável por:
1. Verificar se o Python existe na máquina. Se não existir, ele baixará e instalará o Python 3.11 silenciosamente.
2. Iniciar um servidor local leve e abrir automaticamente a **Interface Visual** no seu navegador.
3. Através do painel no navegador, você poderá instalar os agentes com apenas um clique, escolhendo formato Claude, Copilot ou os dois, tanto no perfil Global quanto em projetos locais. O botão de remover sempre apaga os dois formatos juntos, sem respeitar a escolha de formato da tela. O botão de atualizar roda só um `git pull` no próprio clone deste repositório, sem respeitar Global ou Projeto nem o campo de URL do fork, veja a seção Atualizar e desinstalar abaixo pra atualizar um projeto já instalado de verdade.

Atenção, a tela abre no modo Projeto Específico por padrão, é o modo recomendado pra montar squad nova, mas o campo do caminho vem vazio, campo vazio nesse modo instala dentro deste próprio repositório Vic Squad Builder em vez do seu projeto. Preencha o caminho do repositório alvo antes de instalar. Modo Global fica disponível na mesma tela pra quem só quer as skills de auditoria e diagnóstico.

## Instalação via Linha de Comando (CLI)

Para desenvolvedores que preferem o terminal, basta rodar o script `instalar.py` de dentro do clone deste repositório Vic Squad Builder, nunca de dentro do projeto alvo, ele não existe lá.

```bash
python instalar.py
```

O script possui um menu interativo que lhe perguntará qual o modo desejado:
```text
Operação em um Projeto específico (recomendado, monta a squad nova) ou no perfil Global (só auditoria e diagnóstico, não provisiona o motor da pipeline)?
Digite P para Projeto ou G para Global [P/g]:
```

Se a opção escolhida for **Global**, os arquivos serão criados na pasta de usuário (`~/.copilot` e `~/.claude`).
Se a opção escolhida for **Projeto**, ele perguntará o caminho do repositório alvo (assumindo `projects/your-project` como padrão).

Também é possível automatizar passando flags diretamente:
```bash
# Para forçar instalação global
python instalar.py --global-install

# Para instalar em um projeto específico sem prompt de Global ou Projeto
python instalar.py --destino "C:/caminho/para/seu/projeto"
```

Use aspas no caminho se ele tiver espaço, comum em pasta de usuário do Windows. Mesmo com `--destino`, o script ainda pergunta no terminal o formato de instalação, não há flag pra pular essa pergunta hoje. O padrão é o **Formato Copilot** (opção 1, Enter vazio confirma). Formato Claude é a opção 2 e Ambos é a opção 3. Escolha pelo cliente que você realmente usa, cada cliente lê apenas o próprio formato, e instalar num formato pra usar no outro cliente pode até parecer funcionar, mas perde funções como a delegação automática de subagentes.

O script irá:
1. Criar a estrutura correta de destino (`agents/` e `skills/`).
2. Adaptar dinamicamente o arquivo do agente (ajustando `tools` e a opção `infer` de acordo com a sintaxe exigida pelo Claude e Copilot).
3. Copiar as skills especializadas pra pasta ou pastas do formato escolhido na pergunta anterior, só pra ambas se você escolher a opção 3.
4. Fechar com os primeiros passos do caminho recomendado, no Copilot isso inclui selecionar o agente **squad-triagem** no seletor do chat antes de qualquer conversa.

A partir desse momento, ao abrir a IDE no formato que você instalou, o cliente reconhecerá os agentes e os carregará de forma estável e confiável.

## Atualizar e desinstalar

Pra atualizar as fontes do Vic Squad Builder a partir do repositório remoto do GitHub, usando o controle de versão `.version`, rode, de dentro do clone do Vic Squad Builder,

```bash
python instalar.py --update
```

Pra puxar de um fork específico em vez do repositório oficial

```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

Atenção, isso atualiza só as fontes dentro deste clone. Nenhum projeto que já recebeu a instalação é tocado automaticamente. Pra um projeto já instalado receber a atualização, rode `--destino` de novo apontando pro caminho dele, depois do update das fontes.

Pra remover de um projeto alvo, modo Projeto, os arquivos de agente, as skills instaladas e o motor `.squad-consultor/` inteiro, rode, também de dentro do clone do Vic Squad Builder, com `--destino` apontando pro mesmo caminho usado na instalação

```bash
python instalar.py --uninstall --destino "caminho/para/o/seu/projeto"
```

Pra remover uma instalação em modo Global

```bash
python instalar.py --uninstall --global-install
```

Atenção, a mensagem de sucesso aparece mesmo quando nenhum arquivo é encontrado pra remover, ela não confirma que algo de fato foi apagado. Se você não tem certeza de qual modo instalou, confira `~/.claude`, `~/.copilot`, ou `.claude`, `.github` e `.squad-consultor` dentro do projeto, antes e depois de rodar o uninstall.

## E depois de instalar

Já tem os agentes reconhecidos pela IDE, falta só começar. Os passos literais pra montar a primeira squad, incluindo um jeito de chamar o agente, ficam em [comece-aqui.md](comece-aqui.md).
