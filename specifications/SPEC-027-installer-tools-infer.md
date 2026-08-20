---
id: SPEC-027
titulo: instalar.py nao converte infer para disable-model-invocation e formata tools fora do padrao Claude Code
severidade: alto
status: corrigido
descoberto_em: 2026-08-19
corrigido_em: 2026-08-19
fase: 1
arquivos_afetados:
  - instalar.py (linhas 131 a 139)
  - tests/test_instalar.py (novo)
---

## Sintoma

`instalar.py` linhas 131 a 139, transformacao de frontmatter aplicada a
todo `agent/*.agent.md` na hora de instalar pro cliente Claude

```python
if cliente == 'claude':
    # Claude: ferramentas padrao e remover infer
    content = re.sub(r"tools:\s*\[.*\]", "tools: ['Read', 'Grep', 'Glob', 'Bash', 'Write']", content)
    content = re.sub(r"infer:\s*(true|false)\n?", "", content)
```

Rodei essa transformacao de verdade, chamando `instalar.instalar(...)`
programaticamente contra um diretorio de teste, e conferi o resultado
gravado em disco para `squad-montador.agent.md`, `squad-consultor.agent.md`
e `squad-entrevistador.agent.md`. Os tres saem com dois problemas.

Primeiro, `tools` sai como `['Read', 'Grep', 'Glob', 'Bash', 'Write']`,
com colchetes e aspas. O formato que os agentes de produto ja usam de
verdade, gerados fora dessa rotina, por exemplo
`template/.claude/agents/agente-brad-qa.md` linha 4, e
`tools: Read, Grep, Glob, Bash, Write`, sem colchetes. A propria fixture
`fixtures/squad-saudavel/.claude/agents/squad-consultor.agent.md`,
linhas 4 a 9, documenta em comentario esse segundo formato como o
vigente para o Claude Code, com uma nota explicita de que `Write` foi
adicionado em 2026-08-15 e que a conversao completa fica registrada num
documento de compatibilidade. `instalar.py` nunca segue essa nota.

Segundo, mais serio, a linha 134 so apaga a chave `infer`, nunca
converte para `disable-model-invocation`. O par correto ja existe
documentado na mesma fixture, linha 5, `disable-model-invocation: true`
onde a fonte tinha `infer: false`. O resultado pratico, squad-consultor,
squad-entrevistador e squad-montador, quando instalados pro Claude,
ficam sem nenhuma trava de auto invocacao pelo modelo, exatamente o
oposto do design de origem. Os tres arquivos fonte em `agent/` tem
`infer: false` de proposito, `agent/squad-consultor.agent.md` linha 5,
`agent/squad-entrevistador.agent.md` linha 5, `agent/squad-montador.agent.md`
linha 5, o mesmo padrao que os agentes de produto expressam via
`disable-model-invocation: true`, por exemplo
`template/.claude/agents/agente-brad-qa.md` linha 5, com a descricao
`Nunca ativar por inferencia de palavra-chave`.

Esse sintoma e observavel na sessao de revisao que descobriu este
achado, squad-consultor apareceu listado como agente livremente
invocavel pelo modelo via ferramenta de agente generica, quando pelo
design de origem deveria ser so user-invocable.

Confirmado por `git log -p --follow instalar.py`, essa logica existe
desde o commit `39c9f84`, bem antes de SPEC-010. Nao e regressao da
decomposicao do operador, e bug pre existente que os tres agentes da
fabrica so herdam por seguir a rotina de instalacao comum.

## Causa raiz

A rotina de instalacao pro cliente Claude foi escrita assumindo que
bastava trocar `tools` por uma lista fixa e descartar `infer`, sem
espelhar o mapeamento que o proprio par de fixtures de teste, Claude e
Copilot, ja registra em comentario como o contrato correto.

## Plano de correcao

1. `instalar.py` linha 133, trocar o replacement de
   `"tools: ['Read', 'Grep', 'Glob', 'Bash', 'Write']"` para
   `"tools: Read, Grep, Glob, Bash, Write"`, sem colchetes nem aspas,
   igual ao formato ja usado em `template/.claude/agents/*.md`.
2. `instalar.py` linha 134, trocar a remocao pura de `infer` por
   conversao, `infer: false` vira `disable-model-invocation: true`,
   `infer: true` vira ausencia da chave, mesmo mapeamento que a fixture
   `fixtures/squad-saudavel/.claude/agents/squad-consultor.agent.md`
   linha 5 ja documenta como correto.
3. Adicionar teste de unidade pra `instalar.py` que roda a instalacao
   contra um diretorio temporario e confere, por agente, que o
   frontmatter final bate exatamente com o formato das fixtures
   existentes em `fixtures/squad-saudavel/.claude/agents/`.

## Criterio de Saida

- Agente instalado pro cliente Claude tem `tools: Read, Grep, Glob,
  Bash, Write`, sem colchetes.
- Agente instalado pro cliente Claude tem `disable-model-invocation:
  true` quando a fonte tinha `infer: false`.
- Teste novo cobrindo os tres agentes da fabrica passa, vermelho
  confirmado contra o codigo atual antes da correcao.

## Resolucao

`instalar.py` linhas 131 a 141 reescritas exatamente conforme o plano.
`re.sub` de `infer:` agora usa funcao de substituicao em vez de string
fixa, `infer: false` vira `disable-model-invocation: true`, `infer: true`
vira ausencia da chave. A fabrica hoje so tem seis agentes fonte, todos
com `infer: false`, entao `infer: true` nunca aparece de verdade, mas o
mapeamento fica completo mesmo assim, coerente com o contrato registrado
na fixture.

`tests/test_instalar.py`, 3 testes, `instalar.instalar(...)` rodado de
verdade contra diretorio temporario, sem mock. Primeiro teste confere
que todo agente gerado tem `tools: Read, Grep, Glob, Bash, Write`, sem
colchete nem aspa. Segundo confere que todo agente fonte com `infer:
false` sai com `disable-model-invocation: true` e sem nenhuma linha
`infer:` sobrando. Terceiro compara linha a linha contra a fixture
golden, `fixtures/squad-saudavel/.claude/agents/squad-consultor.agent.md`,
confirmando que o formato batem exatamente, mesmo a fixture sendo de um
agente com corpo totalmente diferente, SPEC-013, a comparacao aqui e so
de formato de frontmatter, nao de conteudo.

Confirmado manualmente tambem, rodando a instalacao real contra um
diretorio de teste, `squad-triagem.agent.md` e `squad-montador.agent.md`
gerados saem com `tools: Read, Grep, Glob, Bash, Write` e
`disable-model-invocation: true`, igual ao que a fixture sempre
descreveu como correto.
