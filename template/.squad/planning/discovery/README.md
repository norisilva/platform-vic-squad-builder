# Discovery de Negocio

Pasta dona de brad-biz, persona de descoberta de negocio, SPEC-029.

Cada iniciativa gera uma subpasta pelo slug do titulo do BRD, por exemplo
`.squad/planning/discovery/reduzir-atrito-checkout/`, contendo
`brd.md`, legivel por humano, e `brd.json`, estruturado e validado
contra `{{DIR_SKILLS}}brad-biz/schemas/brd.schema.json`, gerado por
`{{DIR_SKILLS}}brad-biz/scripts/brd_parser.py`, nunca escrito a mao.

Esta pasta e o insumo de entrada obrigatorio das secoes 1 e 2 do
`{{PATH_FEATURE_SPEC_TEMPLATE}}` quando a feature nasce de uma
descoberta formal de negocio, nao de um pedido ja pronto. Etapas
futuras de modelagem de processo, SPEC-030, dependem de um `brd.json`
existente aqui antes de comecar.
