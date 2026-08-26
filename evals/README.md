# Evals E2E para o Squad Agentic Builder

Harness de avaliacao ponta a ponta do fluxo de montagem de squad, alinhado a topologia V5 em duas fases.

- **Fase 1, entrevista (estocastica, consome API).** O driver carrega o `squad-entrevistador` como system prompt, um simulador de usuario responde por cenario, e o entrevistador produz `squad_config.json` e `squad_run.json`. E a fase que mede a assertividade do modelo.
- **Fase 2, pipeline (deterministica, sem API extra).** O driver roda `squad_pipeline.py` com o run_file gerado, instanciando a squad num sandbox temporario.
- **Verificadores** auditam as duas fases, V3 confere o contrato do config, V8 o run_file, V1/V2/V6/V7 a squad instanciada, V4 o sucesso da pipeline, V5 o perimetro do entrevistador.

A fase 2 e toda a cadeia de verificadores rodam sem API em `evals/tests/test_e2e_fase2.py`, entao um smoke local barato valida a mecanica antes de gastar cota com a fase 1.

## Setup

1. Instale as dependencias do Python:
   ```bash
   pip install -r evals/requirements.txt
   ```
2. Instale o CLI oficial do Claude, que e uma dependencia do `claude-agent-sdk`.
3. Credenciais, em ordem de precedencia do SDK. `CLAUDE_CODE_OAUTH_TOKEN`, depois `ANTHROPIC_API_KEY`, depois o login de assinatura do proprio CLI. Para plano Pro ou Max o caminho estavel e gerar o token com `claude setup-token` e exportar `CLAUDE_CODE_OAUTH_TOKEN`. O modo `--judge` e a excecao, ele chama a API direto e exige `ANTHROPIC_API_KEY` com billing de plataforma.

## Como Executar

Rode a matriz completa de testes:
```bash
python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios all --runs 5
```

Para rodar com o Juiz LLM avaliando o aspecto subjetivo das conversas:
```bash
python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios feliz_defaults --runs 1 --judge
```

Preservar falhas para debug:
```bash
python evals/run_matrix.py --models claude-haiku-4-5-20251001 --scenarios all --runs 1 --keep-failures
```

`evals/tests/test_eval_handoff_dirty_state.py` cobre um agente fora da entrevista (squad-montador) num pytest a parte, tambem vivo e consumindo API. Ele fica de fora da bateria padrao do pytest por padrao, so roda com `EVALS_LIVE=1` no ambiente:
```bash
EVALS_LIVE=1 python -m pytest evals/tests/test_eval_handoff_dirty_state.py -v
```

## Cenarios de Teste

A bateria de testes E2E contempla diversos cenarios interativos, desde usuarios solicitando instanciacao com defaults simples ate perfis complexos (`expert_github_issues` e `pm_detalhista_jira`), que testam o guarda-corpo do agente e sua capacidade de alocar os arquivos no destino correto. 
O ambiente sandbox do E2E agora e mais robusto:
1. Intercepta ativamente escritas fora do perimetro estrito.
2. Afere validacao deterministica do formato do config, induzindo o agente a usar o `squad_config_validator.py` para provar a sanidade dos parametros gerados.

## Relatorios

Os resultados serao gerados em `evals/results/<timestamp>/`.
La voce encontrara o `REPORT.md` contendo as tabelas de "Pass Rate por Modelo e Criterio" e "Pass Rate Geral por Modelo e Cenario".
Cada sessao fica isolada numa subpasta `run<N>` com seu respectivo `transcript.json` e `run_result.json`.
