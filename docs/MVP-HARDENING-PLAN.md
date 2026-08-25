# Plano Tatico de Hardening do MVP

Feature freeze declarado. O objetivo dos proximos tres dias e blindagem, testes de resiliencia e correcao de bugs reportados por humanos. Nenhuma feature nova entra neste periodo.

## 1. Roadmap de 3 Dias

### Dia 1, Testes de Stress e Edge Cases Automaticos

Foco em quebrar o sistema de forma controlada e automatizada.

- YAMLs malformados de proposito, chaves faltando, tipos errados, encoding quebrado, arquivos vazios e arquivos gigantes.
- Simulacao de falta de permissao no Git e no GitHub, token invalido, remote inacessivel, diretorio somente leitura.
- Caminhos invalidos, caminhos com espaco, caminhos relativos fora do repo, symlinks quebrados, unicode em nomes de arquivo.
- Interrupcao no meio de uma operacao, processo morto no meio da escrita, disco cheio simulado.
- Saida esperada, todo teste deve validar que a falha produz erro claro e nao corrompe estado (LEDGER.jsonl, DOMINIOS.yaml, .gitignore).

### Dia 2, Plano de Testes Humanos Exploratorios

Roteiros manuais, cada um documentado com passos, resultado esperado e espaco para anotar desvios.

1. O caminho feliz do Hub, criar hub do zero ate primeiro spoke funcional.
2. A migracao interrompida, cancelar a migracao no meio e verificar se o sistema recupera ou avisa com clareza.
3. Tentativa de burlar o validador, entradas que tentam passar por validacao invalida (YAML valido mas semanticamente errado, campos duplicados, referencias circulares).
4. Instalacao em ambiente hostil, permissao negada, ferramenta faltando no PATH, versao de dependencia incompativel.
5. Uso incorreto intencional, comandos fora de ordem, flags conflitantes, repetir uma acao ja concluida.

### Dia 3, Zero Bug Bounce e Polimento

- Meta do dia, fila de bugs criticos chegando a zero antes do fim do dia.
- Revisao de todas as mensagens de erro e logs da CLI voltados para o usuario final, linguagem clara, sem jargao interno, sem stack trace cru exposto sem necessidade.
- Ultima passada de pytest tests/ -q com suite completa verde.
- Congelamento final, so entra correcao cirurgica documentada no protocolo abaixo.

## 2. Protocolo de Gestao e Triagem de Bugs

### Registro

Cada bug encontrado durante o teste humano vai para docs/BUG_TRACKER.md, arquivo temporario criado no Dia 2. Formato por entrada, id sequencial, data, roteiro que originou, severidade (critico, alto, medio, baixo), descricao curta, status (aberto, em reproducao, corrigido, verificado). O LEDGER.jsonl continua reservado para eventos de dominio da squad, nao para bugs de desenvolvimento.

### Reproducao Isolada

Nenhuma correcao comeca sem um teste unitario ou e2e minimo que reproduza a falha primeiro. Esse teste falha antes da correcao e passa depois. Ele entra na suite permanente em tests/, nao fica descartavel.

### Correcao Cirurgica

Sem refatoracao ampla durante o freeze. A correcao afeta o menor numero de linhas possivel, no arquivo e na funcao onde o bug vive. Se a correcao exigir mexer em mais de um modulo, isso e sinal de alerta e deve ser discutido antes de aplicar.

### Verificacao

Apos cada correcao, rodar pytest tests/ -q completo. So marcar o bug como verificado no BUG_TRACKER.md se a suite inteira passar, sem excecao e sem skip.

### Ciclo resumido

Encontrar, registrar em BUG_TRACKER.md, reproduzir com teste minimo, corrigir de forma cirurgica, rodar suite completa, marcar como verificado.
