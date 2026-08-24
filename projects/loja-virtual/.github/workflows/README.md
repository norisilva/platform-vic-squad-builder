# Workflows reutilizaveis do hub

Arquivos desta pasta sao chamados pelos spokes via `uses`, nunca copiados nem editados fora do hub. Cada spoke ganha um `.github/workflows/ci.yml` proprio, gravado por `spoke_registrador.py` no momento do registro, SPEC-037, apontando pro workflow certo aqui dentro pela sintaxe `{owner}/{repo}/.github/workflows/{arquivo}@main`.

## guardrail-generico.yml

Guardrail transversal, sem suposicao de stack, todo spoke sempre chama este arquivo. Hoje confere ausencia de marcador de conflito de merge esquecido no codigo. Roda no runner do proprio spoke, com o checkout do spoke, nunca do hub.

Spoke sem `github_repo_slug` preenchido no hub nunca ganha `ci.yml`, `spoke_registrador.py` pula essa etapa com aviso suave e conclui o resto do registro normalmente, nunca bloqueia cenario puramente local.

## Workflows por stack, ainda nao criados

O desenho completo do SPEC-037 previu tambem um workflow por stack, `guardrail-java_backend.yml` e equivalentes, chamado so pelos spokes daquela stack, declarada por `--tipo-projeto` no momento do registro e gravada em `metadata.spokes.<nome>.tipo_projeto`. Essa parte ficou fora desta rodada de implementacao porque o conteudo real depende dos renderers `guardrails-backend-*`, que esta rodada nao mexeu, ver SPEC-037 secao Limites. `tipo_projeto` ja fica gravado no spoke desde ja, preparando o terreno pra quando os workflows por stack forem fechados numa rodada seguinte.
