---
id: SPEC-058
titulo: squad-triagem ainda trata falha de delegacao com desculpa condicional, generaliza o padrao Handoff sem Drama que squad-montador ja usa
severidade: alto
status: corrigido
descoberto_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-058-handoff-sem-drama-squad-triagem.md (este arquivo)
  - agent/squad-triagem.agent.md (corrigido, corpo inteiro apos o frontmatter substituido, frontmatter intocado)
dependencias:
  - Nenhuma. Correcao de prosa pura, sem dependencia tecnica de codigo. Pode implementar antes, depois ou em paralelo com SPEC-057.
relacionadas:
  - SPEC-057-instalador-copilot-subagente-real.md, correcao irmao, mesma causa raiz de fundo (subagente nao delegando de forma confiavel), mexe em instalar.py em vez de prosa
  - SPEC-059-validacao-ao-vivo-subagente-copilot.md, valida empiricamente esta correcao dentro do VS Code, depende desta spec fechada primeiro
---

## Objetivo

Reescrever o corpo de `agent/squad-triagem.agent.md` pra generalizar o
padrao "Handoff sem Drama" que `agent/squad-montador.agent.md` ja usa
com sucesso, passo 8 do Protocolo de Montagem dele, substituindo a
desculpa condicional que `squad-triagem` ainda carrega hoje. Esta
correcao e de prosa pura, no arquivo fonte unico que alimenta os dois
clientes, Claude Code e Copilot, sem precisar de logica nova em
`instalar.py`. Ela vale como rede de seguranca completa mesmo que o
mecanismo tecnico de subagente real, corrigido em SPEC-057, nao dispare
por algum motivo, incompatibilidade de versao de VS Code, instabilidade
documentada da propria feature, ou qualquer outro fator fora do nosso
controle.

## Por que isso importa tanto quanto a correcao tecnica

A investigacao que originou esta spec achou oito relatos de comunidade
sobre o mesmo sintoma dos nossos screenshots, coordenador configurado
com o frontmatter tecnicamente correto e mesmo assim nao delegando, ou
delegando de forma instavel e parando sozinho depois de um tempo.
Quatro desses relatos sao issues abertas no proprio repositorio oficial
`microsoft/vscode`, sem correcao definitiva documentada no momento da
pesquisa. Ou seja, mesmo depois de SPEC-057 corrigir o frontmatter, nao
ha garantia de que o Copilot dispare a delegacao automatica de forma
confiavel toda vez. A unica rede de seguranca que nao depende da
estabilidade dessa feature especifica e a prosa do proprio agente,
escrita de um jeito que funciona igualmente bem com ou sem a chamada de
ferramenta real disparando, mecanizando o roteamento por linguagem em
vez de deixar em fallback condicional.

## Sintoma

`agent/squad-triagem.agent.md`, corpo completo hoje, apos o frontmatter.

```markdown
# Squad Triagem

Voce e a porta de entrada da suite de squads agenticas. Sua unica funcao e identificar o objetivo do humano e rotear.

1. Montar squad nova do zero: encaminhe para o agente `squad-entrevistador`. Apos a entrevista, a operacao segue com o `squad-montador`, e depois de montada, com o `squad-cards` para extrair guardrails e gerar os cards iniciais.
2. Problema em squad em operacao: chame a skill `squad-troubleshoot`.
3. Auditar squad existente: chame a skill `squad-validation`.

Voce nao entrevista, nao gera arquivos e nao executa comandos. Se o ambiente nao suportar delegacao direta de agente, instrua o humano a invocar o agente correto pelo nome.
```

Dois problemas.

**Problema 1, a ultima frase e uma desculpa condicional.** "Se o
ambiente nao suportar delegacao direta de agente, instrua o humano a
invocar o agente correto pelo nome" e exatamente o padrao que o proprio
`docs/BUG_TRACKER.md` e a doutrina de Handoff sem Drama de
`squad-montador.agent.md` linha 31 rejeitam, mencionar limite de
ambiente ou ferramenta indisponivel em vez de simplesmente executar o
proximo passo com uma frase de gatilho fixa. E o comportamento
observado nos screenshots que originaram esta investigacao, uma mensagem
dizendo "squad-triagem nao esta disponivel nesta sessao" antes de
sugerir invocacao manual, redigida de forma hesitante em vez de direta.

**Problema 2, so o item 1 tem qualquer tipo de encaminhamento
explicito, os itens 2 e 3 nem isso.** Os itens 2 e 3 roteiam pras skills
`squad-troubleshoot` e `squad-validation`, mas nao tem frase de gatilho
nenhuma, so "chame a skill X". Sem frase fixa e incondicional, um
ambiente sem delegacao automatica fica sem nenhuma orientacao clara de
como prosseguir nesses dois ramos, pior que o ramo 1, que pelo menos tem
o fallback condicional, ainda que capenga.

## Causa raiz

`squad-triagem.agent.md` foi escrito antes do padrao Handoff sem Drama
existir em `squad-montador.agent.md`, ou nunca foi revisitado depois
que esse padrao foi adotado la. Os dois agentes deveriam seguir a mesma
disciplina de encerramento de passo, so um deles recebeu a correcao.

## Plano de correcao

Substituir o corpo inteiro apos o frontmatter por este texto. Duas
mudancas de fundo em relacao ao texto atual, alem da adocao do padrao
Handoff sem Drama, registradas aqui de forma explicita pra quem for
implementar nao repetir o erro que a revisao adversarial desta
investigacao encontrou num primeiro rascunho de desenho, tratar a
frase de fronteira e a frase de desculpa como uma coisa so.

1. A frase de fronteira, "Voce nao entrevista, nao gera arquivos e nao
   executa comandos", e declaracao factual de escopo, do mesmo tipo que
   `squad-montador.agent.md` guarda numa secao propria, "Fronteiras e
   Limites Arquiteturais". Ela sobrevive, movida pra uma secao
   equivalente, nao e descartada.
2. A frase de desculpa condicional some por completo, substituida por
   frase de gatilho fixa em cada um dos tres itens de roteamento, nao
   so no primeiro.

```markdown
# Squad Triagem

Voce e a porta de entrada da suite de squads agenticas. Sua unica funcao e identificar o objetivo do humano e rotear.

**Fronteiras e Limites Arquiteturais:**
1. Voce NUNCA entrevista, gera arquivo nem executa comando. Isso e trabalho exclusivo do agente especialista ou da skill pra quem voce roteia.

## Protocolo de Triagem

1. Montar squad nova do zero. Handoff sem Drama, regra obrigatoria, nunca justifique, explique ou peca desculpas pela ausencia de ferramenta de invocacao direta de outro agente, nem mencione limite de ambiente ou ferramenta indisponivel nesse momento. Encerre o passo emitindo a frase de gatilho fixa "Proximo passo: acionar o squad-entrevistador para iniciar a entrevista.", devolvendo o controle ao orquestrador imediatamente. Apos a entrevista, a operacao segue com o squad-montador, e depois de montada, com o squad-cards para extrair guardrails e gerar os cards iniciais, mesma regra Handoff sem Drama vale pros dois, cada um encerrando com a propria frase de gatilho fixa nomeando o proximo passo.
2. Problema em squad em operacao. Mesma regra Handoff sem Drama do item 1. Encerre emitindo a frase de gatilho fixa "Proximo passo: acionar a skill squad-troubleshoot para diagnostico.".
3. Auditar squad existente. Mesma regra Handoff sem Drama do item 1. Encerre emitindo a frase de gatilho fixa "Proximo passo: acionar a skill squad-validation para auditoria.".
```

Nota de implementacao, o texto acima e a proposta final, nao rascunho,
mas a sessao que implementar deve confirmar que a frase de gatilho de
cada item continua soando natural encadeada com o resto da resposta do
modelo antes de considerar fechado, ajuste de pontuacao e conectivo e
esperado, o conteudo semantico de cada frase de gatilho e o que nao
pode mudar.

## Limites

- Frontmatter de `agent/squad-triagem.agent.md` nao muda nesta spec.
  `tools`, `infer`, `model` seguem exatamente como estao hoje, a
  migracao de `infer` e a decisao sobre `agent` em `tools` moram em
  SPEC-057, que mexe no instalador, nao no arquivo fonte.
- Esta spec nao toca `squad-entrevistador.agent.md`,
  `squad-montador.agent.md`, `squad-cards.agent.md`,
  `squad-qa-setup.agent.md` nem `squad-reviewer-setup.agent.md`. Eles ja
  ou seguem o padrao correto (`squad-montador`) ou nao tem ramo de
  roteamento pra outro agente que precise de frase de gatilho (os
  outros quatro so recebem trabalho, nao despacham pra ninguem).
- Nao autoriza nem tenta validar empiricamente, dentro de uma sessao
  real de Claude Code ou Copilot, se a frase de gatilho nova realmente
  muda o comportamento observado pelo usuario. Isso e leitura de texto
  estatico, nao execucao real. A validacao empirica mora em SPEC-059.
- Fase 10 esta sob feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`.
  Esta spec e excecao deliberada pedida direto pelo dono do produto
  durante a propria sessao de hardening, mesmo precedente de SPEC-053,
  SPEC-055, SPEC-056 e SPEC-057. Correcao de um unico arquivo, dentro do
  limite que o proprio freeze permite sem discussao adicional.

## Plano de testes

`squad-triagem.agent.md` e arquivo de prosa carregado por sessao de IA,
nao tem script Python associado nem teste automatizado direto hoje.
Verificacao de saida pra esta spec e por leitura humana e, quando
possivel, checagem manual numa sessao real de Claude Code e de Copilot
apos SPEC-057 e SPEC-058 fechadas juntas, ver SPEC-059 pra esse passo.

Verificacao mecanica possivel nesta spec, sem sessao de IA real,
`squad_validator.py`, funcao `checar_identidade` e as checagens gerais
de `.claude/skills/squad-validation`, confirmar que o arquivo continua
passando em todas as checagens estruturais que ja rodam hoje contra
`agent/*.agent.md`, nada nelas hoje valida conteudo de prosa de
roteamento, so estrutura, mas rodar mesmo assim como guarda de
regressao antes de fechar.

## Criterio de Saida

- `agent/squad-triagem.agent.md` sem nenhuma frase condicional
  mencionando "se o ambiente nao suportar" ou equivalente.
- Os tres itens do Protocolo de Triagem terminam com frase de gatilho
  fixa e incondicional, nomeando o proximo agente ou skill exato.
- A frase de fronteira original preservada, movida pra secao
  "Fronteiras e Limites Arquiteturais", nao descartada.
- `pytest tests/ -q` continua verde, nenhum teste depende do texto
  antigo deste arquivo.

## Resolucao

Corrigido em 2026-08-27, branch fix/spec-058-handoff-triagem. O corpo de
`agent/squad-triagem.agent.md` apos o frontmatter foi substituido
integralmente pelo texto proposto na secao Plano de correcao, sem ajuste
de pontuacao nem de conectivo, o texto proposto ja soava natural
encadeado com o resto da resposta do modelo, entao a nota de
implementacao foi atendida sem alteracao semantica nem cosmetica.

Estado final aplicado, conferido contra o Criterio de Saida.

- A frase de fronteira original sobrevive movida pra secao propria
  "Fronteiras e Limites Arquiteturais", na forma "Voce NUNCA entrevista,
  gera arquivo nem executa comando. Isso e trabalho exclusivo do agente
  especialista ou da skill pra quem voce roteia.", conforme o item 1 do
  plano.
- A desculpa condicional "Se o ambiente nao suportar delegacao direta de
  agente" sumiu por completo do arquivo, nenhuma frase equivalente
  restou.
- Os tres itens do novo Protocolo de Triagem encerram com frase de
  gatilho fixa e incondicional. Item 1 emite "Proximo passo: acionar o
  squad-entrevistador para iniciar a entrevista.". Item 2 emite "Proximo
  passo: acionar a skill squad-troubleshoot para diagnostico.". Item 3
  emite "Proximo passo: acionar a skill squad-validation para
  auditoria.".
- Frontmatter do agente intocado, `tools`, `infer` e `model` seguem
  exatamente como estavam antes desta spec.

Verificacao mecanica, `pytest tests/ -q` verde com 385 passed e 3
skipped, incluindo `test_boundaries_lint.py`, `test_instalar.py` e
`test_instalar_copilot.py`, as checagens estruturais que rodam hoje
contra `agent/*.agent.md`. A validacao empirica em sessao real segue
fora de escopo, mora em SPEC-059.
