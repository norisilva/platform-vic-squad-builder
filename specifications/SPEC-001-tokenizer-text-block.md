---
id: SPEC-001
titulo: tokenizer de comentarios corrompe a checagem do arquivo inteiro apos um text block
severidade: bloqueante
status: corrigido
descoberto_em: 2026-08-18
corrigido_em: 2026-08-18
arquivos_afetados:
  - template/.claude/skills/guardrails-backend-comentarios/templates/checar_comentarios.py.tmpl (funcao extrair_comentarios, linhas 37 a 97, ponto exato do defeito linhas 57 a 64 e 73 a 76)
  - template/.claude/skills/guardrails-backend-comentarios/SKILL.md (linha que descreve a limitacao como conhecida e aceitavel)
  - tests/test_guardrails_comentarios.py (cobertura atual, nenhum caso com text block)
---

## Sintoma

O tokenizer trata cada aspas dupla isolada como toggle liga desliga de
`dentro_string`. Um text block Java 15+ e delimitado por `"""`, tres
aspas seguidas, que o tokenizer decompoe em tres toggles independentes em
vez de reconhecer como um unico delimitador atomico. Se o conteudo do
text block tiver uma quantidade impar de aspas duplas soltas, comum em
SQL embutido com identificador entre aspas, em JSON de teste ou em
qualquer citacao dentro de mensagem multilinha, o estado
`dentro_string` fica travado em `True` para todo o resto do arquivo.

Efeito comprovado por reproducao direta, chamando `extrair_comentarios`
com a variavel de template substituida por um valor fixo:

Entrada:
```java
public class X {
    String s = """
        abc def" // fake comment inside block
        """;
    int m() {
        // int velho = 10;
        // TODO sem id
        return 1;
    }
}
```

Saida real, unico item retornado:
```
[(3, 'linha', ' fake comment inside block')]
```

Dois efeitos simultaneos. Falso positivo, o trecho `// fake comment
inside block`, que e conteudo literal dentro do text block, e apontado
como comentario de codigo real. Falso negativo em cascata, as duas
violacoes genuinas depois do text block, `// int velho = 10;`, codigo
comentado, e `// TODO sem id`, TODO sem identificador rastreavel,
desaparecem por completo do resultado. Um arquivo com violacao real
passa a checagem em silencio a partir do primeiro text block com
paridade impar de aspas internas.

## Causa raiz

`extrair_comentarios` implementa uma maquina de estados de dois estados
de string, `dentro_string` e `dentro_char`, cada um comutado por uma
unica aspas correspondente, `"` ou `'`. Essa maquina nunca foi desenhada
para reconhecer sequencias de tres aspas como unidade, entao qualquer
sequencia `"""` e vista como tres transicoes separadas em vez de uma
entrada e saida de bloco. O docstring da funcao, linhas 42 a 43 do
mesmo arquivo, documenta isso como limitacao conhecida, mas descreve o
efeito como local, quando na pratica o estado corrompido se propaga
para o restante do arquivo inteiro.

## Comportamento esperado

O tokenizer deve reconhecer `"""` como delimitador atomico de text
block, entrar num estado dedicado `dentro_text_block`, e so sair dele ao
encontrar outro `"""`, ignorando aspas simples soltas dentro do
conteudo do bloco. Comentarios `//` e `/* */` que aparecem apos o
fechamento de um text block devem continuar sendo detectados
normalmente, e nenhum texto dentro do bloco deve ser interpretado como
comentario de codigo.

## Plano de correcao

1. Adicionar um terceiro estado a maquina, por exemplo
   `dentro_text_block`, verificado antes do teste de aspas simples.
   Detectar a entrada olhando tres caracteres `"` consecutivos em vez de
   um so, e a saida da mesma forma, procurando a proxima ocorrencia de
   `"""` a partir do ponto de entrada, sem decompor em transicoes de
   aspas simples enquanto esse estado estiver ativo.
2. Tratar escape dentro do text block da mesma forma que ja e feito
   dentro de string normal, `\` consome o proximo caractere sem
   interpretar.
3. Nao alterar o comportamento de string normal de aspas simples nem de
   char, ambos ja funcionam para os casos sem text block, cobertos pelos
   testes existentes.
4. Atualizar o docstring da funcao para remover a frase que descreve a
   limitacao como aceitavel, e documentar o suporte real a text block em
   vez disso.

## Criterios de aceitacao

- Novo teste em `tests/test_guardrails_comentarios.py` reproduzindo o
  caso deste documento, um text block com aspas dupla solta no
  conteudo seguido de um metodo com codigo comentado e TODO sem id,
  precisa detectar as duas violacoes reais e nao detectar o conteudo do
  text block como comentario.
- Teste adicional com text block sem nenhuma aspas interna, caso trivial,
  para garantir que a mudanca nao regressa o caminho feliz.
- Teste adicional com dois text blocks no mesmo arquivo, para garantir
  que o estado nao vaza de um bloco para o outro nem para fora deles.
- `pytest tests/test_guardrails_comentarios.py -q` verde.
- `pytest tests/ evals/tests -q` continua com todos os testes verdes
  apos a mudanca, nenhuma regressao em outro guardrail.

## Evidencia

Reproduzido nesta sessao chamando `extrair_comentarios` diretamente
apos substituir a variavel de template `${max_comment_length}` por um
valor numerico fixo, sem passar por render, ambiente descartavel fora
do repositorio.

## Resolucao

Corrigido via TDD. Quatro testes novos escritos primeiro em
`tests/test_guardrails_comentarios.py`, confirmado vermelho no caso
critico contra o codigo antigo, `test_text_block_com_aspas_interna_nao_mascara_violacoes_reais_apos_ele`
falhava com o conjunto de regras disparadas vazio. Implementado o
terceiro estado `dentro_text_block` em `extrair_comentarios`, tratando
`"""` como delimitador atomico de entrada e saida, verificado antes do
teste de aspas simples, com o mesmo tratamento de escape `\` ja usado
em string e char. Docstring da funcao atualizado para descrever o
suporte real em vez da limitacao antiga. Suite completa de comentarios,
22 testes, verde. Suite total do repositorio, `pytest tests/
evals/tests -q`, 124 passaram, sem regressao, contra 120 antes desta
correcao.

## Revisao da correcao

Autorevisao ceptica feita numa segunda passada, depois do primeiro
ciclo verde, procurando especificamente caso que a bateria original de
quatro testes nao cobria.

Cinco cenarios adicionais testados por chamada direta de
`extrair_comentarios`, fora do repositorio, contra o codigo ja
corrigido.

- Aspas escapada, `\"`, logo antes do delimitador de fechamento real.
  Recupera corretamente, TODO depois do bloco continua detectado.
- Barra invertida escapada, `\\`, logo antes do fechamento. Mesma
  recuperacao correta.
- Text block nunca fechado ate o fim do arquivo. Nao lanca excecao, nao
  trava, so para de emitir comentario a partir dali, mesmo
  comportamento ja existente para string comum nao fechada, nao e
  regressao nova.
- Text block vazio, seis aspas seguidas sem conteudo. Abre e fecha
  corretamente na mesma passada.
- Tres ou mais aspas duplas cruas, sem escape, dentro do conteudo do
  bloco. Esse padrao especifico nao compila no javac sem escape, a JLS
  exige `\"` na ultima aspas da sequencia, entao codigo Java valido
  nunca produz essa entrada. Testado mesmo assim por rigor, o parser se
  recupera e continua achando a violacao real depois do bloco no caso
  testado, mas isso nao e garantia formal para toda variacao desse
  padrao invalido, so caracterizacao do comportamento atual.

Nenhum dos cinco cenarios expos regressao nem quebra. O quinto virou
limite conhecido, documentado tanto no docstring de
`extrair_comentarios` quanto num teste de caracterizacao dedicado,
`test_text_block_com_tres_aspas_cruas_seguidas_no_conteudo_ainda_recupera`,
para impedir que uma mudanca futura piore esse caso sem se dar conta.
Diferente da limitacao original que este SPEC corrigiu, essa aqui e
estreita por construcao, exige entrada que o proprio compilador Java
recusa, entao nao ha risco pratico equivalente em codigo real que
compila.

Testes finais depois da revisao, oito cobrindo text block dentro da
suite de comentarios, 25 testes na suite de comentarios inteira, 127 na
suite total do repositorio. Nenhuma mudanca de codigo de producao foi
necessaria alem da nota adicionada ao docstring, a implementacao do
ciclo anterior ja cobria corretamente os cinco casos revisados.
