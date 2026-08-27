---
id: SPEC-056
titulo: selecao dinamica de perfil de instrucoes do Copilot conforme tipo de projeto
severidade: medio
status: corrigido
descoberto_em: 2026-08-27
corrigido_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-056-perfis-dinamicos-copilot-instructions.md (este arquivo)
  - template/.github/copilot-profiles/default.md (novo)
  - template/.github/copilot-profiles/java-microservices-agentic.md (novo)
  - template/.github/copilot-instructions.md (removido, absorvido pelos dois perfis acima)
  - scripts/squad_instantiator.py (logica de selecao e limpeza)
  - tests/test_copilot_profile_selection.py (cobertura nova)
  - specifications/README.md (entrada nova na tabela da Fase 10)
---

## Objetivo

Evoluir o arquivo `.github/copilot-instructions.md` que `squad_instantiator.py` ja
grava em toda squad instanciada, de um texto generico fixo e identico pra
qualquer projeto, pra um sistema com dois perfis de origem, um generico e um
especifico pra stack Java microsservicos, escolhido em tempo de instanciacao
pelo valor de `{{TIPO_PROJETO}}` que a entrevista ja coleta hoje.

## Contexto, evolucao de feature existente

`template/.github/copilot-instructions.md` ja existe e ja e copiado hoje pra
raiz de toda squad instanciada via `squad_instantiator.py`, dentro do passo
generico que copia a arvore inteira de `template/` pro alvo, SPEC-012.
Conteudo fixo hoje, mesmo texto de fronteiras de dominio, qualidade e
processos, personas e comandos frequentes pra qualquer squad, independente do
tipo de projeto escolhido na entrevista. Esta spec fecha essa lacuna sem
inventar mecanismo novo de copia, so ramifica a origem do conteudo.

Distinto do outro `copilot-instructions.md` que mora na raiz deste
repositorio e que `instalar.py` usa pra instalar o proprio motor da Fabrica,
Vic Squad Builder, dentro do cliente Copilot do usuario. Esse segundo arquivo
fica fora do escopo desta spec, mesma exclusao ja registrada em SPEC-048.

## Decisao de desenho

Novo diretorio `template/.github/copilot-profiles/` com dois arquivos fonte,
nunca copiados como diretorio pro alvo final.

`default.md`, perfil generico, foco em codigo limpo, cobertura de testes e
leitura previa da pasta docs/ antes de sugerir implementacoes.

`java-microservices-agentic.md`, perfil especifico pra stack Java
microsservicos Spring Boot e Clean Architecture, board Kanban via GitHub
Issues com quatro status rigidos, Backlog, Todo, In Progress e Done, coluna
Backlog acrescentada por pedido explicito do usuario durante esta mesma
sessao, e governanca agentica que reserva planejamento e decisao de
arquitetura pros agentes vic-biz, vic-solution-arch, vic-pm e vic-arch,
deixando o Copilot restrito a execucao tecnica das tasks sem sobrescrever
regra de negocio nem gate de CI e CD, ArchUnit e PMD incluidos.

Mapeamento fechado, o unico valor de `{{TIPO_PROJETO}}` que corresponde a
Java microsservicos no vocabulario ja fechado em `squad_config_constants.py`
e `java_backend`, nao existe enum mais especifico hoje. `squad_instantiator.py`
escolhe `java-microservices-agentic.md` quando `{{TIPO_PROJETO}}` for
exatamente `java_backend`, e `default.md` pra qualquer outro valor valido,
`python_backend`, `typescript_backend`, `typescript_frontend`, `go_backend`
ou `outro`.

Nenhum dos dois perfis carrega placeholder `{{VAR}}`, com uma excecao
proposital em `java-microservices-agentic.md`, que usa `{{DIR_DOCS_ARCH}}` no
lugar do caminho fixo `docs/architecture/`, mesma variavel que o resto do
template ja usa pra essa pasta, resolvida pelo loop de substituicao que ja
roda antes do passo novo descrito abaixo.

`squad_instantiator.py` ganha um passo novo, depois da checagem de token
orfao e antes da mensagem final de sucesso. Le `{{TIPO_PROJETO}}` do config ja
carregado, resolve o nome do perfil, copia o arquivo escolhido de
`<alvo>/.github/copilot-profiles/<perfil>` pra
`<alvo>/.github/copilot-instructions.md`, sobrescrevendo, e remove o
diretorio `<alvo>/.github/copilot-profiles/` inteiro do alvo final, pra squad
instanciada nunca carregar a pasta de perfis solta na raiz. Roda depois da
checagem de token orfao de proposito, pra nao alterar a lista
`arquivos_copiados` que os dois loops anteriores, substituicao e checagem, ja
percorrem.

`template/.github/copilot-instructions.md`, o arquivo estatico antigo, e
removido do template fonte. Conteudo antigo de fronteiras de dominio nao
migra pra nenhum dos dois perfis novos, decisao deliberada, os dois perfis
novos carregam so o conteudo especifico pedido. Squad instanciada depois
desta spec troca o texto generico de fronteiras por um dos dois perfis
novos.

## Limites

- Fixtures `fixtures/hub-simulado`, `fixtures/unico-migrado` e
  `projects/loja-virtual` sao artefato regenerado a partir de `template/`,
  doutrina ja fechada em SPEC-041 e SPEC-045, nao editadas a mao nesta spec,
  ganham o perfil novo so quando o gerador correspondente rodar de novo.
- Arquivo `copilot-instructions.md` na raiz deste repositorio, usado por
  `instalar.py` pra instalar o motor da Fabrica no cliente Copilot do
  usuario, fica fora do escopo, mesma exclusao ja registrada em SPEC-048.
- Nenhuma mudanca em `intake_parser.py`, `squad_config_validator.py` nem no
  vocabulario de `TIPOS_PROJETO_VALIDOS`, o valor `java_backend` ja existe e
  ja cobre o caso.
- Fase 10 esta sob feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`.
  Esta spec e excecao deliberada pedida direto pelo dono do produto durante a
  propria sessao de hardening, mesmo precedente de SPEC-053.

## Plano de testes

Novo arquivo `tests/test_copilot_profile_selection.py`, mesmo padrao de
`tests/test_squad_builder.py`, roda `scripts/squad_instantiator.py` direto
contra diretorio temporario, sem mock.

- Config com `{{TIPO_PROJETO}}` igual `java_backend`, confirma que
  `.github/copilot-instructions.md` do alvo bate com o conteudo de
  `java-microservices-agentic.md` ja com `{{DIR_DOCS_ARCH}}` substituido, e
  que `.github/copilot-profiles/` nao existe mais no alvo.
- Config com `{{TIPO_PROJETO}}` igual `python_backend`, confirma que
  `.github/copilot-instructions.md` do alvo bate com o conteudo de
  `default.md`, e que `.github/copilot-profiles/` tambem foi removida.
- Suite completa, `pytest tests/ -q`, precisa continuar verde, cobrindo em
  especial `test_pipeline_e2e.py` e `test_squad_builder.py`, que ja passam
  por `squad_instantiator.py` de ponta a ponta e nao esperavam a pasta
  `copilot-profiles` sobrevivendo no alvo.

Rodado de verdade nesta sessao, `pytest tests/ -q`, 383 passaram, 5
falharam. Tres falhas sao a divergencia esperada e ja registrada em
Limites, `test_hub_simulado_atualizado.py`, `test_unico_migrado_atualizado.py`
e `test_loja_virtual_atualizada.py`, os tres artefatos regenerados ainda
carregam o `.github/copilot-instructions.md` antigo e so voltam a bater
quando o gerador correspondente rodar de novo, acao destrutiva sobre
checkout existente que esta sessao nao executou, bloqueada pelo
classificador de permissao do proprio ambiente ao tentar. Duas falhas sao
pre-existentes e sem nenhuma relacao com esta spec,
`test_phase_gate_validator.py::test_sem_referencia_viva_a_squad_operador_ignora_arquivos_de_meta_checagem`
e `test_fase_1_para_2_nao_bloqueia_por_squad_operador`, causadas por
`.squad-consultor/scripts/phase_gate_validator.py`, copia solta e nao
versionada, mesma familia de arquivo ja registrada como fora de escopo em
SPEC-055, ainda citando squad-operador.

## Criterio de Saida

- Os dois arquivos de perfil escritos em `template/.github/copilot-profiles/`.
  Feito.
- `squad_instantiator.py` selecionando o perfil certo pelo valor de
  `{{TIPO_PROJETO}}` e limpando a pasta de perfis do alvo final. Feito.
- Arquivo estatico antigo `template/.github/copilot-instructions.md` removido
  do template fonte. Feito.
- Teste novo cobrindo os dois ramos, java_backend e o resto, verde. Feito,
  `tests/test_copilot_profile_selection.py`, dois testes, dois passaram.
- Suite completa `pytest tests/ -q` verde, exceto as tres falhas de
  divergencia de artefato regenerado descritas acima em Plano de testes,
  que ficam abertas ate a proxima rodada autorizada dos tres geradores de
  fixture, e as duas falhas pre-existentes sem relacao com esta spec.
