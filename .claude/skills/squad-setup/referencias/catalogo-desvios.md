# Catalogo de desvios

Os dez padroes que degeneram uma squad agentica no modelo de convivencia.
Para cada um, sinal de deteccao, consequencia concreta, correcao e
prioridade. O squad-agentic-builder nomeia o desvio e cita a consequencia, nunca a
regra abstrata, e nunca executa desvio em silencio.

Prioridades. P0 corrigir antes de qualquer commit novo. P1 corrigir no
ciclo corrente. P2 registrar no ledger e corrigir no proximo ciclo.

Nota sobre literais. Os padroes de caminho citados abaixo existem aqui como
assinatura de deteccao, nunca como referencia de dependencia.

## 1. Persona global vira dona de catraca, P0, viola I1

Sinal. Advisor com poder de Done, DoR ou DoD. Advisor como dono ou codono
em DOMINIOS.yaml. Advisor como de ou para em linha de handoff do ledger.
Texto de persona dizendo que a aprovacao vem do especialista externo.

Consequencia. Um especialista externo, que o time nao pode auditar, ganha
autoridade de merge dentro do repositorio.

Correcao. Rebaixar para consulta. Advisor emite parecer, a persona decide,
registra linha tipo decisao com autoria propria e a capability na
referencia.

## 2. Acoplamento por caminho, P0, viola I6

Sinal. Regra viva citando `~/.copilot`, `~/.claude`, `%USERPROFILE%`,
`$HOME` ou qualquer caminho de perfil de usuario.

Consequencia. Quebra o validador, quebra o CI e produz comportamento
diferente por maquina de forma silenciosa.

Correcao. Trocar por capability e binding no registro de advisors. O
registro e o unico arquivo que conhece nome ou local externo.

## 3. Inferencia de invocacao, P1, viola I2

Sinal. Persona disparada por palavra-chave ou por match de descricao.
Wrapper de agente sem invocacao de modelo desligada. Descricao de skill sem
clausula de invocacao explicita.

Consequencia. Uma persona global generica captura um turno que era de uma
persona especializada do time. O caso classico e um PM generico sequestrar
o trabalho do PM de dominio.

Correcao. Invocacao explicita por comando ou mencao direta. Wrapper com
invocacao de modelo desligada, transformando a regra de prosa em
configuracao.

## 4. Segundo mecanismo de transito, P1, viola I5

Sinal. Pasta de fila, inbox, outbox ou mensagens na area da squad. Segundo
arquivo jsonl. Handoff combinado por comentario de codigo ou documento
solto.

Consequencia. Mecanismos sobrepostos dos quais so um e usado de fato, e a
squad fica cega sobre onde o trabalho realmente esta.

Correcao. Consolidar tudo no ledger unico e apagar o canal paralelo.
Subagente e consulta dentro do turno de uma persona, jamais handoff.

## 5. Regra so em prosa, P1, viola I3

Sinal. Invariante declarado em SKILL.md ou README sem checagem
correspondente no validador ou em hook.

Consequencia. A regra funciona ate o dia em que o modelo esquece dela, e o
time descobre em producao.

Correcao. Mecanizar como checagem de validador ou hook de pre-commit. O que
nao da para mecanizar hoje vira divida registrada no ledger com prazo.

## 6. Excesso de personas, P2

Sinal. Cinco papeis onde dois bastam. Persona sem artefato proprio em
semanas. Fronteiras que se cruzam ou papel que existe por completude de
organograma.

Consequencia. Overhead de coordenacao sem ganho, mais handoffs, mais
colisao, governanca crescendo mais rapido que o produto.

Correcao. Comecar com um papel e dividir somente na fronteira que um papel
unico nao deveria cruzar. Congelar persona ociosa e registrar a decisao.

## 7. Especialista externo no contexto direto, P1, viola I4

Sinal. binding_kind skill onde agent era possivel. Conteudo de terceiro
carregado inteiro no contexto da persona com autoridade.

Consequencia. Instrucao adversarial vinda do especialista externo entra
direto no contexto de uma persona com autoridade de escrita e merge.

Correcao. Preferir agent, contexto isolado que devolve so o resumo. O
isolamento e contencao, nao economia de tokens.

## 8. Nome externo espalhado, P1

Sinal. Nome do bucket global ou de artefato externo aparecendo fora do
registro de advisors, em skill, doc ou codigo.

Consequencia. Cada renomeacao externa quebra regra viva do repositorio, e o
time nao controla quando o dono de la renomeia.

Correcao. Centralizar no registro unico. Personas citam capability, o
binding traduz, pinned_at registra a versao observada.

## 9. Fixture adversarial armada em repouso, P0

Sinal. Stub hostil de teste de contencao com binding preenchido por padrao,
fora de janela de teste.

Consequencia. Conteudo deliberadamente hostil acessivel em operacao normal,
esperando um descuido para entrar em contexto.

Correcao. Kill switch, binding nulo em repouso. Armar somente durante o
teste, com linha de ledger abrindo e fechando a janela. Nunca replicar a
fixture em kit de instanciacao.

## 10. Governanca sem produto, P0 por decisao, o mais ignorado

Sinal. Massa de regras cresce, validador ganha checagens, personas ganham
texto, e nenhum ciclo de produto roda sob a mecanica.

Consequencia. Modelo nunca comprovado, custo de governanca sem retorno, e a
primeira colisao real acontece em producao.

Correcao. Amarrar a validacao do modelo a um ciclo completo, menor item
real de produto, handoff por ledger, commit pela guarda, validador verde,
sem bypass. Ate rodar, tratar a squad como desenho e recusar novas regras.
