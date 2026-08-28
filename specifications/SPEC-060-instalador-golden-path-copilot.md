---
id: SPEC-060
titulo: instalador adota golden path Copilot, default novo, fim da recomendacao cruzada de formato e pos-instalacao que ensina o caminho
severidade: alto
status: corrigido
descoberto_em: 2026-08-27
corrigido_em: 2026-08-27
fase: 10
arquivos_afetados:
  - specifications/SPEC-060-instalador-golden-path-copilot.md (este arquivo)
  - instalar.py (menu de formato, mapeamento de escolha, funcao nova de primeiros passos)
  - instalar_gui.py (mapeamento duplicado de escolha, virado junto)
  - installer-ui/src/app/app.html (texto do aviso, ordem e rotulos dos radios, checklist de golden path no painel pos-instalacao)
  - installer-ui/src/app/app.ts (prompt do teste de fogo)
  - installer-ui/dist/ (bundle recompilado)
  - tests/test_instalar_menu.py (novo, trava default, mapeamento e textos do golden path)
  - docs/INSTALACAO.md (descricao do menu de formato na secao CLI)
  - docs/instalacao.html (mesma descricao na versao html)
  - docs/comece-aqui.md e docs/comece-aqui.html (achado da revisao adversarial, ver Resolucao)
  - docs/assets/search-index.js (indice regenerado)
  - specifications/README.md (linha de indice desta spec)
dependencias:
  - SPEC-057-instalador-copilot-subagente-real.md, fechada, o golden path Copilot so faz sentido com o mecanismo real de subagente habilitado
  - SPEC-058-handoff-sem-drama-squad-triagem.md, fechada, as frases de gatilho fixas que o passo a passo ensina vem dela
relacionadas:
  - SPEC-059-validacao-ao-vivo-subagente-copilot.md, a validacao ao vivo em andamento gerou os achados que motivaram esta spec
  - SPEC-051-redesenho-visual-docs-instalador-vic.md, dona do visual atual da UI e dos textos que esta spec corrige
---

## Objetivo

Aplicar o conceito de golden path ao instalador. Existe um unico
caminho abencoado de inicio, GitHub Copilot no VS Code com o agente
squad-triagem selecionado no seletor do chat, e o instalador inteiro,
menu, avisos e mensagem final, passa a ensinar esse caminho em vez de
apresentar um cardapio de opcoes equivalentes. Decisao do dono do
produto em 2026-08-27, durante a validacao ao vivo da SPEC-059, apos a
primeira sessao real de Copilot com delegacao automatica funcionando.

## Requisitos, nas palavras do dono do produto

1. O default do menu de formato passa a ser Copilot.
2. O instalador para de recomendar o formato Claude e para de afirmar
   que o formato Claude funciona dentro do Copilot.
3. O instalador alerta que instalar num formato e usar no outro
   cliente parece funcionar mas perde funcoes, como a delegacao
   automatica de subagente e o controle de quem pode invocar cada
   agente.
4. O final da instalacao fica muito mais rico, especialmente no ramo
   Copilot, instruindo que pra iniciar o squad builder o operador tem
   que necessariamente selecionar o agente squad-triagem no seletor do
   Copilot Chat. Ir por outro caminho parece funcionar mas degrada.
5. O final traz um passo a passo com exemplo de prompt real, tom de
   professor, um passo por vez, nunca o manual inteiro de uma vez,
   usando demo/prompts_respostas_fabrica.demo como fonte dos exemplos.
6. O passo a passo fecha convidando o operador a estudar
   docs/index.html pra conhecer o quadro inteiro.

## Desenho

**Menu.** A opcao 1 vira Formato Copilot, padrao. A opcao 2 vira
Formato Claude. A opcao 3 segue Ambos, com o aviso de conflito mantido.
O bloco de recomendacoes antigo, quatro linhas que empurravam o formato
Claude como universal, e substituido por um aviso unico sobre perda de
funcao em uso cruzado de formato e uma regra simples, escolha pelo
cliente que voce realmente usa.

**Mapeamento de escolha.** A semantica da string escolha vira 1 igual
copilot, 2 igual claude, 3 igual ambos, nos tres lugares que carregam
copia da regra hoje, instalar.py, instalar_gui.py e os radios de
installer-ui/src/app/app.html. O default do signal Angular ja e '1' e
permanece, passando a significar Copilot. Na opcao Ambos o Copilot
instala primeiro, ordem de impressao coerente com o golden path.

**Primeiros passos.** Funcao nova imprimir_primeiros_passos, chamada
no fim de instalar, imprime o passo a passo por cliente instalado. No
Copilot, cinco passos, abrir o projeto no VS Code, selecionar
squad-triagem no seletor com o aviso de que falar com o agente padrao
parece funcionar mas perde as protecoes do fluxo, um prompt de exemplo
real tirado da demo, a mecanica das frases de gatilho com a instrucao
de seguir o agente indicado e deixar seguir quando o encadeamento
automatico acontecer, e o caminho do roteiro completo
demo/prompts_respostas_fabrica.demo. No Claude, versao curta
equivalente, sem a exigencia de seletor, que la nao existe. Nos dois,
fecho unico convidando a estudar docs/index.html, com caminho absoluto
resolvido a partir da raiz da Fabrica. No modo global o passo a passo
de montagem nao se aplica, imprime so a orientacao de instalar por
projeto e o convite a documentacao.

## Limites

- Fase 10 esta sob feature freeze declarado em
  docs/MVP-HARDENING-PLAN.md. Esta spec e excecao deliberada por ordem
  direta do dono do produto, mesmo precedente das specs 057 a 059,
  restrita a texto de UX, mapeamento de escolha e mensagem final, sem
  tocar na logica de geracao de agente.
- O bundle compilado de installer-ui em dist nao e regenerado por esta
  spec se exigir toolchain npm ausente, nesse caso a divergencia entre
  src e dist fica registrada aqui como pendencia explicita.
- A pergunta P de projeto ou G de global e o caminho de destino ficam
  como estao, fora do escopo.

## Resolucao

Implementado em 2026-08-27, no mesmo dia do registro. Alem do desenho
original, tres achados entraram durante a rodada.

1. Revisao adversarial multi agente confirmou que docs/comece-aqui.md e
   docs/comece-aqui.html, pagina de entrada da documentacao, ainda
   ensinavam o fluxo antigo sem o seletor, contradizendo o proprio
   instalador. As duas paginas foram alinhadas ao golden path, secao de
   entrevista e Quick Starter, e o indice de busca regenerado.
2. Dois achados da lente de regressao ficaram sem veredito dos
   verificadores por limite de sessao e foram julgados manualmente,
   procedentes. O passo a passo do Claude prometia acionamento
   automatico a partir de pedido generico, mas o formato Claude instala
   com disable-model-invocation true, o inicio confiavel e por citacao
   explicita do agente. Todos os pontos de teste de fogo convergiram
   pro prompt unico "quero montar uma squad nova, use o agente
   squad-triagem", forma fixada pelo dono do produto na UI e provada na
   sessao ao vivo de SPEC-059. Um terceiro achado, falta de teste
   comparando a frase de gatilho citada com o agente fonte, foi
   refutado pelos verificadores.
3. O dono do produto reafirmou durante a rodada que o golden path
   encerra a instalacao, e o checklist pos-instalacao da UI manteve a
   exigencia do seletor squad-triagem no ramo Copilot.

## Criterio de Saida

- Enter vazio no menu instala Copilot, coberto por teste.
- Nenhuma ocorrencia de recomendacao do formato Claude ou da alegacao
  de formato universal nos textos do instalador CLI e da UI.
- Aviso de perda de funcao em uso cruzado presente no menu, coberto
  por teste.
- Passo a passo pos-instalacao presente por cliente, com a exigencia
  do seletor squad-triagem no ramo Copilot, exemplo de prompt, caminho
  da demo e convite ao docs/index.html, coberto por teste.
- instalar_gui.py e app.html virados junto, mesma semantica de escolha
  nos tres lugares.
- docs/INSTALACAO.md e docs/instalacao.html atualizados, indice de
  busca regenerado.
- pytest tests/ -q verde.
