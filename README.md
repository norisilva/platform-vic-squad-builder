# Squad Consultor

O `squad-consultor` e um agente de IA composto por quatro skills especializadas que prestam consultoria na montagem, pre-selecao, validacao e diagnostico de squads agenticas. Ele e compativel nativamente com **Claude Code** e **GitHub Copilot**.

Este repositorio e a **unica fonte de verdade** da doutrina de squads agenticas. Todo o conhecimento, regras, invariantes e desvios moram exclusivamente aqui (em `skills/` e `agent/`). Nao ha outro local de definicao. A pasta `targets/` prepara esses artefatos para o formato especifico de cada cliente suportado.

## Invariantes e Desvios

A metodologia defendida pelo consultor baseia-se em:
- **6 Invariantes:** Regras de ouro que nunca devem ser quebradas (como handoffs exclusivos pelo ledger, isolamento de ferramentas por persona, etc).
- **10 Desvios (Anti-patterns):** Mas praticas catalogadas e reconhecidas pelo consultor durante auditorias (como ativacao por palavra-chave, regras em prosa sem validadores, nomes externos fixados no codigo, etc).

O consultor e capaz de ler repositorios, avaliar o nivel de aderencia a metodologia e propor ajustes.

## Relacao com ultimate-apex-ia

Nesta maquina, existe o repositorio `ultimate-apex-ia`. A relacao entre `squad-consultor` e `ultimate-apex-ia` e **estritamente de avaliador e avaliado**.
O `ultimate-apex-ia` atua como um canario de mundo real (test bed) onde o consultor foi e continua sendo aplicado. **Nao ha nenhum acoplamento de codigo** entre eles. O consultor e universal e pode ser apontado para qualquer repositorio que siga a metodologia.

## Como Testar, Usar, Atualizar e Desinstalar

O consultor opera exclusivamente como um **agente de projeto (workspace)** ou de forma global na maquina. Ele deve ser injetado no repositorio que voce deseja auditar, assegurando compatibilidade perfeita com Copilot e Claude Code.

### Interface Grafica Automatica (Usuarios Windows)
Se voce deseja uma experiencia visual e de facil utilizacao (recomendado para PMs e Executivos), simplesmente de um **duplo clique** no arquivo `iniciar_gui.bat`. Ele vai instalar o Python automaticamente (se voce ainda nao tiver) e abrira o painel da aplicacao web no seu navegador, permitindo fazer todas as operacoes com um clique.

### Instalar
Consulte `docs/INSTALACAO.md` para instalar o consultor no seu projeto local rodando o script:
```bash
python instalar.py --destino .
```

### Desinstalar
Para remover os arquivos do agente do seu repositorio alvo, execute:
```bash
python instalar.py --uninstall --destino .
```

### Atualizar
Para atualizar as fontes do consultor a partir do repositorio remoto do GitHub (usando o controle de versao `.version`), basta rodar:
```bash
python instalar.py --update
```
Voce tambem pode customizar o repositorio de onde a atualizacao e puxada, muito util se voce possuir um fork:
```bash
python instalar.py --update --repo-url https://github.com/seu-usuario/squad-consultor
```

O diretorio `fixtures/` contem repositorios sinteticos configurados para exercitar as capacidades do consultor.
Para testar:
1. Navegue ate um dos repositorios em `fixtures/` (ex: `squad-com-desvios` ou `squad-copilot`).
2. Execute sua IA no terminal e invoque a skill apropriada (ex: `squad-validation`).
3. O consultor devera identificar os desvios plantados conforme documentado no README da respectiva fixture.
