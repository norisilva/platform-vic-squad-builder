---
name: squad-setup
description: Setup inicial de uma squad agentica no modelo de convivencia com
  camada global. Templates de estrutura, mapa de dominios, ledger, registro de
  advisors e ADR de criacao, mais checklist para o validador passar. Usar sob
  direcao do consultor de squads ou por invocacao explicita.
---

# squad-setup

Monta o esqueleto minimo de uma squad agentica. O principio e comecar com o
menor modelo que funciona, duas personas, e dividir somente quando aparecer
uma fronteira real. Todos os caminhos abaixo sao relativos a raiz do
repositorio alvo. Nenhum artefato de squad cita caminho de perfil de
usuario, invariante I6.

Referencias desta skill.

- referencias/checklist-squad-inicial.md, o que precisa existir para o
  validador passar e para a squad ser considerada montada.
- referencias/catalogo-desvios.md, os dez desvios que degeneram uma squad,
  com sinal, consequencia, correcao e prioridade.

## 1. Estrutura de diretorios

Molde conceitual. O time troca os nomes de exemplo pelos reais. O diretorio
de skills e o de agents variam por assistente, reconferir na documentacao
vigente antes de criar, nunca assumir de memoria.

```
<repo>/
  .squad/                          area de trabalho da squad
    management/                    governanca, dono e o papel de lideranca tecnica
      DOMINIOS.yaml                fonte unica de propriedade de caminho
      LEDGER.jsonl                 registro vivo de transito, append-only
      HANDOFFS.md                  ciclo, catracas, donos e evidencias
      tools/
        squad_validator.py         validador estrutural, roda em hook e CI
        staging_guard.py           guarda de commit cruzando dominios
    <area-papel-negocio>/          artefatos do papel de negocio
    <area-papel-dev>/              artefatos do papel de implementacao
    integration/
      ADVISORS.yaml                unico ponto que conhece a camada global
  <dir-skills-do-assistente>/
    <slug-persona>/SKILL.md        somente no modo de personas locais
  <dir-agents-do-assistente>/
    <slug>.md                      wrappers gerados, invocacao de modelo desligada
```

Dois modos de roster, decididos pela entrevista.

- **Personas locais.** O time mantem personas proprias no repositorio, uma
  skill por persona, modelo da doutrina. Casamento um a um entre roster do
  DOMINIOS.yaml e diretorios de skill.
- **Papeis de fronteira.** As personas ja existem na camada global e o
  repositorio entrega contexto e roteamento. Papeis sao nomes de fronteira,
  viram donos no mapa e atores no ledger, sem skill local e sem arquivo de
  agente de persona no projeto. Duplicar persona global no projeto cria
  dois pretendentes ao mesmo papel, desvio de excesso de personas.

Regras estruturais que o validador vai cobrar.

- No modo de personas locais, uma skill por persona, casamento um a um com
  o roster do DOMINIOS.yaml.
- Um unico ledger. Pasta de fila, mensagem solta ou segundo jsonl e desvio,
  invariante I5.
- Wrapper de agente sempre com invocacao de modelo desligada, invariante I2.

## 2. Template DOMINIOS.yaml

Duas entradas de persona, uma de negocio e uma de implementacao. Casamento
por prefixo mais longo. Todo caminho listado precisa existir no disco antes
do validador rodar.

```yaml
# Mapa de dominios da squad. Fonte unica de propriedade de caminho.
# Regra de casamento, prefixo mais longo vence. Caminho sem dono exige
# marcador [estrutural] na mensagem de commit.
versao: 1
atualizado_em: "AAAA-MM-DD"
personas:
  - ana-produto
  - bruno-dev
dominios:
  - caminho: docs/
    dono: ana-produto
  - caminho: src/
    dono: bruno-dev
  - caminho: .squad/produto/
    dono: ana-produto
  - caminho: .squad/dev/
    dono: bruno-dev
  - caminho: .squad/management/
    dono: ana-produto
  - caminho: .squad/integration/
    dono: ana-produto
```

Notas.

- Codono e excecao justificada, use a chave codonos com lista de slugs.
- Caminho identico com dois donos e defeito, nao configuracao. O validador
  reprova.
- Advisor externo nunca aparece como dono nem codono, invariante I1.

## 3. Template LEDGER.jsonl, primeira linha

A primeira linha do ledger e a decisao de criacao da squad. Uma linha por
item, JSON por linha, id sequencial unico no padrao SQ-NNN.

```json
{"id":"SQ-001","tipo":"decisao","status":"fechado","de":"humano","para":"squad","data":"AAAA-MM-DD","titulo":"Criacao da squad com duas personas","caminhos":[".squad/management/DOMINIOS.yaml",".squad/management/LEDGER.jsonl"],"detalhe":"Squad criada com ana-produto e bruno-dev. Modelo minimo, novas personas somente por fronteira real registrada em ADR. Handoff exclusivamente por linha deste ledger. Validador e guarda de staging instalados antes do primeiro commit de produto"}
```

Esquema dos campos.

- id, SQ mais tres digitos, unico no arquivo, nunca reutilizado.
- tipo, um de handoff, intervencao, barragem, decisao, checkpoint.
- status, um de aberto, em-execucao, fechado, obsoleto.
- de e para, slug de persona do roster ou os atores especiais humano e
  squad. Advisor externo jamais, invariante I1.
- data, AAAA-MM-DD.
- caminhos, lista de caminhos relativos existentes. Sufixo " (planejado)"
  para caminho ainda nao criado.
- detalhe, texto livre curto.

## 4. Template ADVISORS.yaml

Registro da camada global. Comeca com binding nulo, modo degradado e o
default. Ausencia de advisor nunca bloqueia trabalho, a persona segue com
conhecimento proprio e registra a ausencia de consulta.

```yaml
# Registro de advisors externos. Unica superficie de acoplamento com a
# camada global. Personas citam capability, nunca nome externo.
advisors:
  - capability: exemplo-arquitetura-cloud
    consult_when: "decisao de arquitetura que toque infraestrutura corporativa"
    allowed_callers: [bruno-dev]
    mode: advisory-readonly
    binding: null
    binding_kind: null
    pinned_at: null
    notes: "binding preenchido somente no ambiente com acesso a camada global"
```

Invariantes do registro.

- mode e a constante advisory-readonly, existe para ser verificado.
- binding_kind prefere agent sobre skill, contexto isolado contem conteudo
  nao auditavel, invariante I4.
- Nome de binding nao aparece em nenhum outro arquivo do repositorio.
- Consulta se registra como linha tipo decisao no ledger, com a capability
  na referencia, autoria da persona que consultou. Nenhum tipo novo de
  linha.

## 5. Exemplo de ADR da decisao de criar a squad

Grave a decisao de inventar a squad como ADR na area de governanca, com
linhas Autor e ID que o validador de identidade cobra.

```markdown
# ADR-001 -- Criacao da squad agentica

| Campo | Valor |
|---|---|
| Data | AAAA-MM-DD |
| Participantes | nome do humano responsavel e personas fundadoras |
| Status | Decidido |

**Autor:** ana-produto
**ID:** ADR-001

## 1. Contexto

O produto X precisa de fluxo com papeis separados de negocio e de
implementacao. Um papel unico cruzaria a fronteira entre priorizar e
construir, o que ja causou retrabalho nos itens A e B.

## 2. Decisao

Squad minima com duas personas, ana-produto e bruno-dev. Coordenacao por
ledger unico e mapa de dominios com prefixo mais longo. Enforcement por
validador e guarda de staging em pre-commit e CI. Camada global consumida
somente por consulta via registro de advisors, binding nulo ate existir
acesso real.

## 3. Consequencias

Toda nova persona exige novo ADR justificando a fronteira que um papel
existente nao deveria cruzar. Handoff fora do ledger e defeito. A squad so
se considera comprovada apos um ciclo completo de produto sob a mecanica.
```

## 6. Board de tarefas, provider e plugavel

O repositorio e o sistema e o ledger e a fonte de verdade do transito entre
personas. Board externo de tarefas, GitHub Issues ou Jira, os dois
providers suportados, e espelho tatico do backlog para humanos, nunca
segundo mecanismo de transito da squad, invariante I5. Handoff entre personas continua sendo linha de
ledger, o board carrega itens de produto.

Regras de acoplamento, o mesmo raciocinio do registro de advisors.

- O nome do provider aparece somente dentro da skill de ferramenta que fala
  com ele. Persona cita a skill de ferramenta pelo nome, nunca o provider.
  Provider espalhado em regra de persona e o mesmo padrao do desvio de nome
  externo espalhado.
- Uma skill de ferramenta de board por squad, subordinada a persona dona do
  backlog, com clausula de autoridade na descricao.
- Trocar de provider, por exemplo do GitHub Issues do ambiente pessoal para
  o Jira do ambiente corporativo, troca o miolo dessa unica skill e nada
  mais. Nenhuma outra regra viva muda.
- Id de item do board pode entrar em linha de ledger como referencia no
  campo ref, nunca como substituto de handoff.
- Credencial de acesso ao board vem do ambiente, jamais de arquivo
  versionado.

Template da skill de ferramenta de board. Sintaxe exata dos comandos e
reconferida na documentacao vigente do provider, nunca assumida de memoria.

```markdown
---
name: board-sync
description: Sincroniza roadmap e tarefas da squad com o board de tarefas
  do time. Executa somente sob autoridade da persona <dona-do-backlog>,
  dona exclusiva do board. Unico artefato autorizado a conhecer o provider.
---

# board-sync

Provider atual. <GitHub Issues ou Jira>

Operacoes cobertas, criar item, atualizar status, fechar item, sincronizar
roadmap. Toda operacao registra o id retornado pelo board para uso como
referencia em ledger e commit.

Variante GitHub Issues, via gh CLI.

    gh issue create -R <org>/<repo> -t "Titulo" -b "Descricao" -l "label"
    gh issue close -R <org>/<repo> <numero>

Variante Jira, via CLI ou REST do ambiente corporativo.

    jira issue create -p <PROJETO> -t Task -s "Titulo" -b "Descricao"
    jira issue move <CHAVE> "Concluido"

Regras. O board espelha, o ledger transita. Item de board nunca dispara
adocao de persona, invocacao continua explicita. Falha de acesso ao board
nunca bloqueia o ciclo, registra-se a pendencia de sincronizacao no ledger
e segue-se o trabalho.
```

## 7. Mapa dos sete entregaveis da montagem

Onde vive o template de conteudo real de cada entregavel.

| Entregavel | Template |
|---|---|
| 1 estrutura .squad/ com donos declarados | secao 1 desta skill |
| 2 mapa de dominios, prefixo mais longo | secao 2 desta skill |
| 3 ledger append-only, primeira linha de criacao | secao 3 desta skill |
| 4 documento de handoffs, ciclo, catracas, donos, evidencias | referencias/templates-entregaveis.md |
| 5 registro de advisors, uma entrada por capability | secao 4 desta skill, entradas geradas pela skill squad-preselecao |
| 6 instructions do projeto, geral, por area e para agentes de codigo | referencias/templates-entregaveis.md |
| 7 guardioes, somente se a escolha for exotica | referencias/templates-entregaveis.md |

## 8. Ordem de montagem recomendada

Para garantir conformidade deterministica, os artefatos base e as pastas sao gerados por um script, com parametros fornecidos pelas decisoes da entrevista.

1. Gerar localmente um arquivo temporario `payload.json` com os dados semanticos:
   ```json
   {
     "personas": ["nome-1", "nome-2"],
     "dominios": [{"caminho": "pasta/", "dono": "nome-1"}],
     "ledger_primeira_linha": {"de": "humano", "para": "squad", "titulo": "...", "detalhe": "..."}
   }
   ```
2. Executar o scaffold para construir a base deterministica:
   ```bash
   python scripts/scaffold-squad.py --config payload.json
   ```
3. Excluir o `payload.json` temporario apos o sucesso.
4. Escrever o ADR de criacao com Autor e ID.
5. Escrever o documento de handoffs com ciclo, catracas, donos e evidencias, template em referencias/templates-entregaveis.md.
6. No modo de personas locais, escrever uma SKILL.md por persona com fronteira, proibicoes e clausula de invocacao explicita.
7. Atualizar o ADVISORS.yaml (criado vazio pelo script) com as entradas propostas pela skill squad-preselecao.
8. Escrever as instructions do projeto, geral, por area e orientacao para agentes de codigo.
9. Se o time usa board, escrever a skill de ferramenta de board da secao 6.
10. Guardioes. Reusar os validadores globais por padrao.
11. Instalar validador e guarda de staging, hook de pre-commit e CI.
12. Rodar o checklist de referencias/checklist-squad-inicial.md ate verde.
13. Escolher o menor item real de produto e rodar um ciclo completo sob a mecanica.
