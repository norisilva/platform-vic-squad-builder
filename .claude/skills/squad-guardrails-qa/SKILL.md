---
name: squad-guardrails-qa
description: Extrai tarefas de configuracao (Cards de Fundacao) do catalogo de ferramentas de QA com base no Tipo de Projeto. Invocar durante a Etapa 5 do squad-agentic-builder.
---

# squad-guardrails-qa

> **Nota Arquitetural:** O caminho canonico para instanciar projetos e a execucao do `scripts/squad_pipeline.py`. Esta skill e apenas documentacao fina para uso avulso ou debugging manual.

Sua funcao e disparar o extrator de guardrails de QA para materializar os cards no disco, caso seja estritamente necessario rodar isso fora do pipeline.

## Protocolo

1. O script `.squad/management/tools/guardrails_extractor.py` contem a logica deterministica.
2. Execute o script passando a flag de dominio e o caminho do output:
   `python .squad/management/tools/guardrails_extractor.py --domain qa --output .squad/management/tools/cards_qa.json`
3. Certifique-se de que o console retornou `[qa] Cards extraidos com sucesso`.
4. Avise ao orquestrador que o arquivo JSON foi gerado. Voce **nao precisa** ler o JSON para a memoria conversacional. O handoff ocorre por arquivo.

## Limites
- Nao tente ler o `CATALOGO_GUARDRAILS.yaml` com ferramentas de leitura (ex: cat, read_file).
- Nao rode comandos de board (`gh`, `jira`). Apenas extraia os dados pelo script para o disco.
