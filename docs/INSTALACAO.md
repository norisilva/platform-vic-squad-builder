# Instalacao do squad-consultor

Este repositorio e a **fonte de verdade** do produto `squad-consultor`. A doutrina oficial e todas as evolucoes de arquivos (agente e skills) devem ser feitas exclusivamente aqui na pasta `skills/` e `agent/`. 

O consultor suporta multiplos clientes de IA: **Claude Code** e **GitHub Copilot**. 
O script de instalacao se encarrega de implantar os artefatos corretos da pasta `targets/` no seu ambiente.

## Como instalar localmente

Para aplicar o agente e as skills deste repositorio, rode o script `instalar.py` localizado na raiz do projeto utilizando Python.

### Para Claude Code
O alvo padrao e a camada pessoal (`~/.claude`).

```bash
python instalar.py --cliente claude
```
*(Se omitir os argumentos, o comportamento padrao tentara instalar para Claude).*

### Para GitHub Copilot
O Copilot armazena agentes e instrucoes na pasta `.github/` do **repositorio de trabalho** onde voce esta escrevendo o codigo. Voce precisa informar qual e esse repositorio.

```bash
python instalar.py --cliente copilot --repo-destino C:/caminho/para/seu/projeto
```

Isso copiara o agente, as skills e o `copilot-instructions.md` para a pasta `.github/` do projeto especificado.
