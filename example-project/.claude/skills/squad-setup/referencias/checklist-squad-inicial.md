# Checklist da squad inicial

O que precisa existir para o validador passar e para a squad ser
considerada montada. Caminhos relativos a raiz do repositorio alvo. As
checagens mecanicas citadas sao as do script validar-squad.py da skill
squad-validation.

## Bloco A, estrutura minima

- [ ] .squad/management/DOMINIOS.yaml existe e parseia. Checagem estrutura
      e dominios.
- [ ] .squad/management/LEDGER.jsonl existe com ao menos a linha SQ-001 de
      criacao. Checagem estrutura e ledger.
- [ ] .squad/management/HANDOFFS.md existe com ciclo, catracas, dono e
      evidencia de cada uma. Gabarito manual.
- [ ] Instructions do projeto escritas, geral, por area com escopo de
      caminho e orientacao para agentes de codigo. Gabarito manual.
- [ ] No modo de personas locais, diretorio de skills do assistente
      vigente existe com uma pasta por persona e SKILL.md dentro. Checagem
      personas.
- [ ] Validador estrutural presente em .squad/management/tools/ ou
      equivalente. Checagem estrutura.
- [ ] Todos os caminhos citados em DOMINIOS.yaml existem no disco.
      Checagem dominios.

## Bloco B, coerencia de roster

Bloco aplicavel somente ao modo de personas locais. No modo de papeis de
fronteira nao ha skill de persona no repositorio e este bloco e pulado
por decisao registrada.

- [ ] Cada persona do roster tem exatamente uma skill em disco. Checagem
      personas.
- [ ] Nenhuma skill de persona sem entrada no roster. Skill de ferramenta
      pura e excecao consciente, documentada. Checagem personas.
- [ ] Descricao de cada SKILL.md de persona contem a clausula de invocacao
      explicita, adotar somente por invocacao ou mencao direta, nunca por
      inferencia de palavra-chave.

## Bloco C, transito

- [ ] Um unico arquivo jsonl de ledger sob .squad/. Checagem
      transito-unico.
- [ ] Nenhuma pasta de fila, inbox, outbox ou mensagens sob .squad/.
      Checagem transito-unico.
- [ ] Ids do ledger unicos, no padrao SQ-NNN, atores conhecidos, datas
      AAAA-MM-DD. Checagem ledger.

## Bloco D, enforcement

- [ ] Hook de pre-commit instalado na maquina de cada operador, rodando o
      validador.
- [ ] Guarda de staging reprovando commit que cruza dominios de personas
      diferentes sem marcador de handoff, intervencao ou estrutural.
- [ ] CI rodando o validador em todo push.
- [ ] Para cada regra que o time chama de invariante, existe uma checagem
      mecanica correspondente. Regra sem checagem e sugestao. Se nao da
      para mecanizar hoje, registrar divida no ledger com prazo.
- [ ] Guardioes reusam o validador global por padrao. Cada guardiao
      especifico tem linha de ledger com a justificativa da excecao.

## Bloco E, convivencia com a camada global

- [ ] ADVISORS.yaml existe, mesmo sem capability nenhuma no inicio.
- [ ] Toda entrada tem mode advisory-readonly. Checagem advisors.
- [ ] allowed_callers so contem slugs do roster. Checagem advisors.
- [ ] Nenhum advisor aparece como dono ou codono em DOMINIOS.yaml nem como
      de ou para no ledger. Checagem advisors.
- [ ] Nenhum nome de binding aparece fora do ADVISORS.yaml. Checagem
      advisors.
- [ ] Nenhuma regra viva cita caminho de perfil de usuario. Checagem
      caminho-usuario.
- [ ] Wrappers de agente, se existirem, com invocacao de modelo desligada.
      Checagem invocacao.

## Bloco F, board de tarefas, se houver

- [ ] Provider do board, GitHub Issues ou Jira, citado somente na skill
      de ferramenta de board. Provider em regra de persona e o desvio de
      nome externo espalhado.
- [ ] Skill de board com clausula de autoridade na descricao, executa
      somente sob a persona dona do backlog.
- [ ] Board nunca usado como transito entre personas, handoff continua no
      ledger. A checagem transito-unico nao enxerga servico externo, este
      item e gabarito manual.
- [ ] Troca de provider ensaiada no papel, nenhuma regra viva fora da
      skill de board precisaria mudar.
- [ ] Credencial do board vinda do ambiente, nada em arquivo versionado.

## Bloco G, prova de ciclo

- [ ] Menor item real de produto escolhido e registrado no ledger.
- [ ] Um ciclo completo rodou sob a mecanica, handoff por ledger, commit
      pela guarda, validador verde, sem bypass.
- [ ] Retrospectiva do ciclo registrada. So depois disso a squad esta
      comprovada. Ate la e desenho.
