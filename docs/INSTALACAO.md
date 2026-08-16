# Instalacao do squad-consultor

Este repositorio e a **fonte de verdade** do produto `squad-consultor`. A doutrina oficial e todas as evolucoes de arquivos (agente e skills) devem ser feitas exclusivamente aqui.

A camada pessoal do Claude Code (`~/.claude`) atua unicamente como **alvo de implantacao**. Nunca edite arquivos do consultor la diretamente; se o fizer, eles serao sobrescritos na proxima instalacao.

## Como instalar localmente

Para aplicar o agente e as skills deste repositorio em sua maquina, rode o script `instalar.py` localizado na raiz do projeto utilizando Python. Este formato garante portabilidade entre sistemas (Windows, macOS, Linux).

```bash
python instalar.py
```

Esse script copiara compulsoriamente os arquivos de `agent/` e `skills/` para as respectivas pastas em `~/.claude/`.
