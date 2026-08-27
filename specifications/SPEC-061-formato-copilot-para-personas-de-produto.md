---
id: SPEC-061
titulo: template so materializa personas de produto em formato Claude, Copilot nunca ganha agente nem skill nativa pra vic-biz, vic-pm, vic-arch e o resto
severidade: alto
status: planejado
descoberto_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-061-formato-copilot-para-personas-de-produto.md (este arquivo, spec inicial, sem plano de correcao fechado, ver Limites)
  - template/.github/ (hoje so tem copilot-profiles/ e workflows/, sem agents/ nem skills/)
  - template/.claude/skills/vic-* e template/.claude/skills/guardrails-* e utilitarios (fonte hoje unico, sem par Copilot)
  - template/.claude/agents/agente-vic-reviewer.md, agente-vic-qa.md, agente-vic-reviewer-guardrails.md (agentes isolados, mesma lacuna)
  - scripts/squad_instantiator.py (copia hoje o template inteiro sem nenhuma nocao de formato de cliente)
  - instalar.py (nunca persiste em disco qual formato foi escolhido na instalacao da Fabrica)
  - agent/squad-montador.agent.md (protocolo de montagem nao sabe hoje que precisa decidir formato)
dependencias:
  - Nenhuma formalmente, mas reusa o vocabulario e a doutrina ja fechados em SPEC-027 e SPEC-057, mesmo padrao fonte unica mais adaptador por cliente, so que numa camada bem maior, a de personas de produto em vez de so os seis agentes da Fabrica.
relacionadas:
  - SPEC-057-instalador-copilot-subagente-real.md, resolveu exatamente este mesmo tipo de gap, so que pros agentes da Fabrica, agent/*.agent.md. Este spec e o mesmo problema, uma camada acima, no template/ que vira a squad de produto.
  - SPEC-013-renomeacao-triagem.md, criou o vocabulario de engine dir .squad-consultor/ que este spec pode precisar referenciar pro marcador de formato instalado.
---

## Objetivo

Registrar o problema, achado ao vivo pelo dono do produto rodando o
primeiro fluxo real de ponta a ponta com a Fabrica instalada em formato
Copilot, e esbocar a direcao de correcao pra outra sessao refinar e
fechar o plano antes de implementar. Este arquivo e deliberadamente uma
spec inicial, nao um plano de correcao fechado como SPEC-057, existem
perguntas reais em aberto que precisam de investigacao antes de qualquer
linha de codigo, marcadas explicitamente na secao Perguntas Abertas.

## Sintoma, com evidencia real

Print 1, Fabrica instalada em C:\Users\Windows 11\Documents\vic\fabrica,
formato Copilot confirmado pela arvore do VS Code, `.github/agents/`
com os seis agentes, `squad-cards.agent.md` ate `squad-triagem.agent.md`,
e `.github/skills/` com as oito skills da Fabrica. A sessao rodou o fluxo
completo de montagem com subagente de verdade funcionando, confirmando
na pratica que SPEC-057 e SPEC-058 resolveram o problema que motivaram
elas. Sincronizacao de cards fechou com sucesso, "Sincronizacao concluida
com sucesso no GitHub Issues de norisilva/vendas", 9 issues, nenhuma
duplicata.

Print 2, a squad de produto que essa mesma Fabrica acabou de montar, pasta
vendas aberta no VS Code. A arvore mostra `.claude/agents/`,
`.claude/skills/` completos, e `.github/` so com `workflows/` e
`copilot-instructions.md`. Nenhum `.github/agents/` nem `.github/skills/`
existe no alvo. Ou seja, mesmo a Fabrica estando instalada e operando em
formato Copilot, a squad de produto que ela monta so nasce em formato
Claude.

## Causa raiz, confirmada por leitura direta do codigo

Duas camadas completamente diferentes resolvem "formato de cliente" hoje,
e so uma delas foi corrigida.

**Camada 1, os seis agentes da propria Fabrica**, `agent/*.agent.md`.
Fonte unica, e `instalar.py`, funcao `instalar()`, aplica um adaptador
por cliente em tempo de instalacao, ramo `if cliente == 'claude'`
convertendo pra formato Claude, ramo `elif cliente == 'copilot'`
convertendo pra formato Copilot, corrigido de verdade em SPEC-027 e
SPEC-057. Essa camada funciona hoje, print 1 comprova.

**Camada 2, as personas de produto e os utilitarios da squad montada**,
tudo que mora em `template/.claude/skills/` (vic-biz, vic-pm, vic-arch,
vic-dev, vic-reviewer, vic-qa, vic-solution-arch, guardrails-backend-*,
guardrails-qa-k6, guardrails-setup, github-issue-sync, migrar-para-hub,
registrar-spoke) e `template/.claude/agents/` (os tres agentes isolados,
agente-vic-reviewer, agente-vic-qa, agente-vic-reviewer-guardrails). Essa
camada nao tem nenhum adaptador. `template/.github/` hoje so contem
`copilot-profiles/` (perfil de `copilot-instructions.md`, SPEC-056) e
`workflows/` (CI generico), nunca um `agents/` nem `skills/` espelhando
o conteudo de `.claude/`. `scripts/squad_instantiator.py`, funcao
`main()`, copia `template/` inteiro pro alvo com `shutil.copytree`,
substituicao de variavel e resolucao de `{{#if_hub}}`, sem nenhuma
nocao de "formato de cliente" em lugar nenhum da funcao. Copia
exatamente o que existe na origem, e a origem so tem formato Claude
pra essa camada.

**Gap adicional, sem o qual nenhuma correcao da Camada 2 funciona**.
Nada no repositorio hoje persiste em disco qual formato foi escolhido
quando a Fabrica foi instalada. `instalar.py`, funcao `obter_clientes()`,
resolve a escolha (Claude, Copilot ou Ambos) só em memoria, pra decidir
onde escrever os proprios `agent/*.agent.md` e as skills da Fabrica, e
nunca grava essa decisao em nenhum arquivo. Confirmado por busca no
proprio `.squad-consultor/`, engine dir da Fabrica instalada neste
repositorio, nenhum arquivo de config ou marcador de formato existe la.
Squad-montador, quando roda, nao tem hoje nenhuma fonte de verdade pra
saber "a Fabrica que me invocou esta em formato Claude, Copilot ou
ambos", informacao que qualquer correcao da Camada 2 precisa ter
disponivel antes de decidir o que copiar pro alvo.

## Direcao proposta pelo dono do produto

Nao duplicar o template inteiro por cliente. Dentro do proprio
`template/`, ter representacao em formato Claude e em formato Copilot
convivendo, e o agente `squad-montador` variando o que materializa no
alvo de acordo com o formato em que a propria Fabrica esta instalada.
Passos que essa direcao provavelmente exige, citados pelo dono do
produto, uma skill nova cobrindo formato Claude e Copilot pra cada
persona, atualizar os scripts que fazem a montagem e copia do template,
e o if/else do montador.

## Perguntas abertas, resolver antes de fechar o plano de correcao

**Pergunta 1, prioritaria, pode reduzir drasticamente o escopo.** Uma
investigacao anterior desta mesma sessao, durante a pesquisa de
SPEC-057, achou uma citacao de release note oficial do VS Code, versao
1.107, novembro de 2025, registrando chegada de "suporte experimental a
`.claude/skills` em `~/.claude/skills` e workspace" dentro do proprio
Copilot Chat. Se esse suporte cobrir de verdade o caso de uso das
personas de produto, descoberta automatica e invocacao real de skill
Claude nativa dentro do Copilot sem nenhuma conversao, a Camada 2 deste
spec pode nao precisar de duplicacao nenhuma, so de validacao pratica e
talvez de uma instrucao clara em `copilot-instructions.md` orientando o
humano a habilitar o setting relevante, se ele nao vier ligado por
padrao. Essa citacao nunca foi reverificada de forma independente contra
documentacao oficial atual nem testada ao vivo dentro de uma instancia
real de Copilot Chat aberta na squad de produto. **Antes de qualquer
outra linha de trabalho deste spec, a sessao que refinar precisa
pesquisar isso a fundo e testar ao vivo**, abrindo a propria squad
vendas do print 2 no Copilot e checando se `/vic-biz` ou `/vic-pm`
aparecem disponiveis mesmo sem nenhum `.github/skills/vic-biz/` existir.
Se a resposta for sim de forma confiavel, o spec de correcao vira
essencialmente documentacao e validacao, nao construcao de adaptador
novo. Se a resposta for nao, ou for so parcial, ou depender de setting
que a maioria dos usuarios nunca vai descobrir sozinho, ai sim a direcao
proposta pelo dono do produto vale a pena, e as perguntas abaixo passam
a valer.

**Pergunta 2, se a duplicacao for mesmo necessaria, skill Claude e
agente Copilot sao o mesmo tipo de coisa?** Uma Skill Claude, formato
`SKILL.md`, e um modulo de capacidade carregado por convencao, nao tem
o mesmo modelo de invocacao nem o mesmo conjunto de campos de
frontmatter que um Custom Agent Copilot, formato `.agent.md`, ja
mapeado a fundo por SPEC-057, `tools`, `disable-model-invocation`,
`user-invocable`, `agents`. Traduzir vic-pm de Skill Claude pra Custom
Agent Copilot pode nao ser so trocar frontmatter, pode exigir repensar
como a persona e descoberta e ativada do lado Copilot. Definir isso e
prerequisito antes de desenhar qualquer "skill nova" cobrindo os dois
formatos.

**Pergunta 3, como squad-montador aprende o formato instalado da propria
Fabrica.** Nao existe hoje nenhum marcador em disco. Provavel solucao,
`instalar.py` passa a gravar um arquivo pequeno dentro de
`.squad-consultor/`, por exemplo `.squad-consultor/formato_cliente.json`
ou campo equivalente, no momento da instalacao, registrando `claude`,
`copilot` ou `ambos`. `agent/squad-montador.agent.md`, protocolo de
montagem, ganha um passo novo lendo esse marcador antes de invocar
`scripts/squad_builder.py`, e `squad_instantiator.py` ganha um argumento
novo, tipo `--formato-cliente`, decidindo o que copiar ou gerar pro
alvo. Esboço, nao plano fechado, a sessao que refinar decide o nome e o
formato exato do marcador.

**Pergunta 4, o que acontece quando a Fabrica esta instalada em Ambos.**
`instalar.py` ja aceita esse terceiro modo hoje. Se a Fabrica esta em
Ambos, a squad de produto deveria nascer tambem em Ambos, dobrando o
numero de arquivo por persona no alvo, ou deveria perguntar ao humano na
propria entrevista qual formato ele quer pro alvo especifico, que pode
ser diferente do formato da Fabrica. Nenhuma decisao tomada aqui, so
registrado como pergunta real que o plano de correcao precisa responder.

**Pergunta 5, escopo da duplicacao, se ela for necessaria mesmo.** A
Camada 2 tem hoje sete personas vic-*, tres agentes isolados, e mais
onze skills utilitarias e de guardrail-backend, dezenove arquivos fonte
ao todo. Traduzir os dezenove de uma vez e um trabalho grande, provavel
candidato a mais de um spec, priorizando primeiro as personas que o
proprio dono do produto ja usou no demo do primeiro dia, vic-biz,
vic-pm, vic-solution-arch, vic-arch, vic-dev, deixando guardrails-* e os
agentes isolados pra uma rodada seguinte, decisao explicita de
faseamento a confirmar na sessao de refino.

## Limites

- Este spec nao autoriza nenhuma linha de codigo. Existe pra registrar o
  problema com evidencia real e a direcao inicial, a sessao que refinar
  fecha o plano de correcao de verdade, plano de teste e criterio de
  saida antes de qualquer implementacao, mesma disciplina de SPEC antes
  de executar que o resto do repositorio segue.
- Fase 10 esta sob feature freeze declarado em `docs/MVP-HARDENING-PLAN.md`.
  Dado o tamanho real deste problema, dezenove arquivos fonte candidatos
  e uma pergunta em aberto que pode mudar o escopo inteiro, este spec
  NAO se enquadra automaticamente na mesma excecao pontual de
  SPEC-053/055/056/057/058, que tocavam um a tres arquivos. A sessao que
  refinar deve tratar a extensao dessa excecao, ou o adiamento pra fora
  do freeze, como a primeira decisao a registrar, antes de estimar
  qualquer plano de correcao.

## Criterio de Saida desta spec inicial

- Problema documentado com evidencia real, prints e leitura direta de
  `template/`, `squad_instantiator.py` e `instalar.py`, feito.
- Pergunta 1 respondida com investigacao real, nao suposicao, define se
  o resto do spec vira trabalho de construcao ou so de validacao e
  documentacao.
- Perguntas 2 a 5 respondidas ou explicitamente herdadas pro plano de
  correcao final como decisao pendente.
- Spec de correcao final, com plano de teste e criterio de saida
  fechados, registrada como revisao deste mesmo arquivo ou como spec
  nova numerada em sequencia, a decidir na sessao de refino.
