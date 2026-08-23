---
proposito: ideias futuras do dono do repositorio, capturadas cruas antes de qualquer discovery ou desenho, nao sao SPEC ainda. Cada item vira SPEC de verdade so depois de refinado, mesma disciplina de "SPEC antes de executar" que o resto do catalogo segue, aqui e so o ponto de partida.
formato: um item por ideia, prosa compacta, causa raiz quando ja articulada, referencias reais ja levantadas pra nao redescobrir depois, perguntas em aberto explicitas em vez de decisao apressada.
---

# Radar de ideias futuras, ainda nao refinadas em SPEC

Documento vivo, cresce um item de cada vez conforme o dono do
repositorio for trazendo. Nao editar pra transformar item em SPEC sem
passar pelo mesmo processo de discovery que a Fase 6 ja usou, causa
raiz primeiro, perguntas estruturadas, so depois desenho.

## Item 1, instalador vira painel de controle completo da squad

Capturado em 2026-08-22. Ideia crua do dono do repositorio, ainda
precisa de refinamento antes de virar SPEC.

`instalar.py`, hoje um instalador de execucao unica, GUI e linha de
comando, viraria um painel de controle continuo da squad ja montada.
Funcionalidades citadas, ainda sem desenho, verificacao, status dos
agentes e das skills, configurado ou nao configurado, diagnostico,
solicitacao e visualizacao de indicadores.

### Referencias reais ja existentes, pra nao redescobrir na hora do discovery

Varios pedacos do que essa ideia pede ja existem hoje, espalhados, sem
painel unico juntando eles.

- `template/.squad/management/tools/squad_validator.py`, onze
  checagens estruturais, roda a cada commit, ja tem `--check` e
  `--lista`, mas so imprime texto solto no terminal, sem estado
  persistido nem visualizacao.
- `skills/squad-validation/scripts/validar-squad.py`, auditoria manual
  contra os seis invariantes de convivencia com a camada global, I1 a
  I6, script separado, nunca compartilha saida com o de cima, ver
  SPEC-040, secao Blindagem.
- `docs/PHASE_GATES.md` e `scripts/phase_gate_validator.py`, catracas
  de fase da propria Fabrica, nao da squad instanciada, mas mesmo
  espirito de "criterio automatico decide se abre ou nao".
- `ECOSYSTEM_LEDGER.md`, historico retroativo de entregas da Fabrica,
  formato append only, mesmo principio de fonte unica que
  `LEDGER.jsonl` ja usa dentro da squad.
- `evals/`, harness inteiro de avaliacao E2E, gera `REPORT.md` e
  `summary.json` por rodada, ja tem nocao de indicador e taxa de
  aprovacao, mas mede o instalador em si, nao a squad ja instanciada
  rodando no dia a dia.
- `instalar.py` real, ja tem GUI (`--global-install` e modo grafico) e
  modo CLI, documentado em `docs/instalacao.html`, esse e o ponto de
  entrada que a ideia propoe expandir, nao substituir.

### Perguntas em aberto, nenhuma decidida ainda

- Escopo de tempo de vida. O painel roda so no momento da instalacao,
  como hoje, ou vira algo que a squad ja instanciada consulta depois,
  tipo `python instalar.py --status`, contra uma squad ja rodando havia
  meses.
- Fonte dos indicadores. Le so os artefatos que ja existem hoje,
  `LEDGER.jsonl`, `DOMINIOS.yaml`, saida de `squad_validator.py`, ou
  exige gravar estado novo em algum lugar so pro painel.
- Superficie, continua CLI mais GUI local como `instalar.py` ja e hoje,
  ou pede algo tipo TUI ou pagina servida localmente, o que esbarra na
  restricao ja registrada do produto, so git e python, sem pacote
  externo.
- Unifica ou so agrega os dois validadores hoje separados,
  `squad_validator.py` e `validar-squad.py`, sem violar a fronteira que
  SPEC-040 ja reforcou entre os dois.
- Relacao com [SPEC-042](SPEC-042-extensao-vscode-companheira.md),
  extensao de VS Code companheira, ja em discovery, cobre parte do
  mesmo espaco, painel deterministico separado de Claude Code e
  Copilot. Painel de instalador e extensao de VS Code sao a mesma
  ideia com superficie diferente, ou dois produtos paralelos
  legitimos, precisa decidir antes de desenhar os dois em paralelo sem
  perceber a sobreposicao.
- Relacao com a squad hub e spokes da Fase 6. Um painel de status
  precisaria enxergar N repositorios spoke ao mesmo tempo, nao so um
  repositorio unico, isso muda a superficie inteira se a Fase 6 fechar
  primeiro.

Nao especificar nada disso agora. Proximo passo, quando o dono do
repositorio pedir pra tocar este item, discovery de verdade, mesmo
processo que abriu a Fase 6, causa raiz real por tras do pedido antes
de desenhar solucao.
