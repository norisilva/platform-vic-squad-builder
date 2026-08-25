---
id: SPEC-052
titulo: Implementacao do VicPilot v1, fundacao da extensao de VS Code de observabilidade estatica
severidade: planejamento
status: planejado
descoberto_em: 2026-08-24
fase: 9
arquivos_afetados:
  - specifications/SPEC-052-implementacao-vicpilot-v1.md, este arquivo
  - specifications/README.md, entrada nova na tabela da Fase 9
  - vic-pilot/package.json
  - vic-pilot/tsconfig.json
  - vic-pilot/eslint.config.mjs
  - vic-pilot/.vscodeignore
  - vic-pilot/.gitignore
  - vic-pilot/README.md
  - vic-pilot/media/vicpilot-icon.svg, placeholder
  - vic-pilot/src/extension.ts
  - vic-pilot/src/rootGuard.ts
  - vic-pilot/src/dominiosTreeProvider.ts
  - vic-pilot/src/ledgerTreeProvider.ts
  - vic-pilot/src/types.ts
---

## Objetivo

Implementar a fundacao da extensao de VS Code VicPilot v1, conforme o
desenho ja fechado em [SPEC-042](SPEC-042-extensao-vscode-companheira.md),
secao "Especificacao de tela da Tree View de v1". Escopo desta SPEC e
estritamente o scaffolding do projeto TypeScript, package.json,
tsconfig.json, configuracao de lint e os modulos vazios de src/, nenhuma
logica de leitura de arquivo nem de Tree View ainda, isso fica para SPEC
de implementacao subsequente depois que este scaffolding for aprovado e
criado.

## Dependencias

Depende de [SPEC-042](SPEC-042-extensao-vscode-companheira.md) para o
desenho de tela e os limites de escopo v1, leitura estrita, zero
execucao de script Python. Depende de
[SPEC-035](SPEC-035-schema-dominios-ledger-servico.md) para o formato de
campo de DOMINIOS.yaml que o parser vai ler, versao, atualizado_em,
metadata.topologia, metadata.board, metadata.spokes, dominios com
caminho, dono e codonos. Depende de
[SPEC-036](SPEC-036-hook-guarda-spoke-para-hub.md) para o algoritmo de
subida de tres niveis que a guarda de raiz aberta reimplementa em
TypeScript puro. Nome VicPilot fechado em
[SPEC-048](SPEC-048-identidade-marca-vic-triade.md).

## Escopo autorizado por esta SPEC

So o scaffolding de configuracao do projeto, package.json, tsconfig.json,
eslint.config.mjs, .vscodeignore e .gitignore, mais o esqueleto de
src/ com cinco modulos, extension.ts, rootGuard.ts,
dominiosTreeProvider.ts, ledgerTreeProvider.ts e types.ts, todos com
corpo vazio nesta rodada. extension.ts registra so as assinaturas de
activate e deactivate exigidas pela API do VS Code, sem chamar nenhum
dos outros quatro modulos ainda. Nenhuma leitura de DOMINIOS.yaml ou
LEDGER.jsonl, nenhum TreeDataProvider funcional, nenhuma guarda de raiz
aberta funcional. Essas quatro pecas ficam para SPEC de implementacao
seguinte.

## Estrutura de pastas criada

Pasta nova vic-pilot/ na raiz do repositorio, irma de installer-ui/,
scripts/, template/, projeto TypeScript independente, package.json
proprio, nenhuma dependencia compartilhada com o projeto Angular de
installer-ui/, conforme ja fechado na secao "Estrutura tecnica de
pastas" de SPEC-042.

```
vic-pilot/
  package.json
  tsconfig.json
  eslint.config.mjs
  .vscodeignore
  .gitignore
  README.md
  media/
    vicpilot-icon.svg     placeholder do icone da Activity Bar
  src/
    extension.ts            ponto de entrada, activate e deactivate vazios
    rootGuard.ts             guarda de raiz aberta, corpo vazio
    dominiosTreeProvider.ts  TreeDataProvider da arvore Dominios, corpo vazio
    ledgerTreeProvider.ts    TreeDataProvider da arvore Ledger, corpo vazio
    types.ts                 tipos do schema de SPEC-035, corpo vazio
```

## Dependencias npm instaladas

Runtime, dependencies, so `yaml`, versao 2, unica dependencia real de
runtime necessaria para v1, consumida quando o parser de
DOMINIOS.yaml for implementado. Desenvolvimento, devDependencies,
`typescript`, `@types/vscode` casado com o piso de engines.vscode,
`@types/node`, `eslint`, `@eslint/js` e `typescript-eslint` para lint
em flat config. `@vscode/test-electron` e `@vscode/vsce` ficam de fora
deste scaffolding de proposito, natural proximo passo quando a logica
real e o empacotamento entrarem, nao bloqueiam compilar o esqueleto.

## Execucao desta rodada

Doze arquivos criados em disco exatamente como planejado. `npm install`
rodado dentro de vic-pilot/, 112 pacotes instalados, 0 vulnerabilidade
reportada, um aviso de depreciacao da versao especifica de eslint
resolvida pelo npm, sem efeito sobre o scaffolding. `npm run compile`
rodado em seguida, `tsc -p ./`, saida limpa, sem erro, os cinco modulos
de src/ geraram `.js` e `.js.map` correspondentes dentro de out/.

`npx eslint src` rodado como checagem adicional, achou um erro real na
primeira passada, `context` declarado em extension.ts e nunca usado,
regra `@typescript-eslint/no-unused-vars` do preset recomendado.
Corrigido nesta mesma rodada, parametro renomeado para `_context`,
convencao padrao de prefixo sublinhado para parametro exigido por
assinatura de API mas ainda nao usado, e `eslint.config.mjs` ganhou
regra explicita `argsIgnorePattern` casando esse prefixo. Segunda
passada de compile e lint depois da correcao, ambos limpos, sem erro
nem warning.

## Decisoes fechadas nesta rodada

- Publisher id do package.json, `nori-silva`, decisao do usuario.
- Piso de `engines.vscode` e `@types/vscode`, `^1.90.0`, aprovado pelo
  usuario como valor conservador.
- Quebra de src/ em cinco modulos desde ja, com corpo vazio, aprovada
  pelo usuario, para casar 1 para 1 com as pecas que SPEC-042 ja
  descreve antes da logica real entrar.
- Fase 9 nova em specifications/README.md, aprovada pelo usuario para
  isolar este componente das fases anteriores.
- Status `planejado` mantido por decisao explicita do usuario, seguindo
  a doutrina deste repositorio de que esse valor significa desenho
  fechado sem decisao pendente. Scaffolding criado e compilando nesta
  rodada, mas a funcionalidade completa de v1 descrita em SPEC-042,
  leitura real de DOMINIOS.yaml e LEDGER.jsonl, Tree Views funcionais e
  guarda de raiz aberta funcional, ainda nao esta implementada, fica
  para SPEC de implementacao seguinte.

## Limites

- Esta SPEC nao autoriza nenhuma leitura real de DOMINIOS.yaml nem
  LEDGER.jsonl, nem TreeDataProvider funcional, nem guarda de raiz
  aberta funcional, so scaffolding de configuracao e esqueleto vazio.
- Nenhuma dependencia de processo Python em nenhum arquivo deste
  scaffolding, mesma restricao que SPEC-042 ja fecha para toda a v1.
- `vic-pilot/media/vicpilot-icon.svg` e placeholder generico, nao passou
  por nenhuma revisao de identidade visual da marca Vic, revisitar
  quando SPEC-051 fechar direcao de design.

## Criterio de Saida

- Scaffolding criado, feito, doze arquivos em disco.
- Projeto compilando sem erro, feito, `npm run compile` limpo depois de
  `npm install`.
- Lint limpo, feito, `npx eslint src` sem erro nem warning apos a
  correcao do parametro nao usado.
- specifications/README.md atualizado com a entrada da Fase 9, feito.
- Status continua `planejado` por decisao do usuario, funcionalidade
  completa de v1 fica para SPEC de implementacao seguinte, ainda nao
  registrada.
