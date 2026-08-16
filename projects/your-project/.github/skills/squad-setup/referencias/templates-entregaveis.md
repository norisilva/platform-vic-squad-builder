# Templates dos entregaveis 4, 6 e 7

Conteudo real parametrizado pelas respostas da entrevista de cinco blocos.
Troque os marcadores <assim> pelos valores declarados pelo time. Tudo em
ASCII puro, caminhos relativos a raiz do repositorio alvo.

## Entregavel 4, documento de handoffs

Vive em .squad/management/HANDOFFS.md. As catracas vem do metodo declarado
no bloco produto e metodo, o dono do aceite final vem da resposta direta da
entrevista.

```markdown
# HANDOFFS -- ciclo, catracas e evidencias

**Autor:** <papel de lideranca tecnica>
**ID:** HANDOFFS-001

## 1. Ciclo padrao de um item

descoberta -> especificacao -> implementacao -> revisao -> validacao -> fechado

Cada seta e um handoff, e handoff e linha no ledger com de, para e
caminhos. Item que anda sem linha e defeito de processo. Os estados do
board espelham estas etapas, estados declarados na entrevista, <estados do
fluxo>.

## 2. Catracas

| Catraca | Entre | Dono | Evidencia exigida |
|---|---|---|---|
| DoR, pronto para fazer | especificacao e implementacao | <papel de negocio> | especificacao com criterios de aceite verificaveis e caminhos citados existentes |
| Revisao | implementacao e validacao | <papel de revisao ou lideranca tecnica> | parecer registrado, achados resolvidos ou aceitos com registro no ledger |
| DoD, pronto de verdade | validacao e fechado | <quem da o aceite final, resposta da entrevista> | suite verde, validador verde, evidencia do criterio de aceite, <criterio declarado> |

Regras.

- Advisor externo nunca e dono de catraca nem fonte de evidencia de
  aprovacao, invariante I1. Parecer de especialista e insumo anexado, quem
  aprova e o dono da catraca.
- Catraca sem dono declarado nao existe, vira gargalo invisivel.
- Evidencia e artefato verificavel, caminho ou link, nunca confianca
  declarada.

## 3. Excecoes

Bypass de catraca so com linha de ledger tipo intervencao registrando
quem, por que e qual divida nasce. Bypass silencioso e o fim do modelo.
```

## Entregavel 6, instructions do projeto

Tres artefatos. O mecanismo de carga varia por assistente, reconferir na
documentacao vigente qual arquivo e auto carregado e qual mecanismo de
escopo por caminho existe. O conteudo abaixo e o canonico, o envelope e do
assistente.

### 6a. Instrucoes gerais do repositorio

No arquivo de regras auto carregado pelo assistente vigente, na raiz do
repositorio.

```markdown
# Instrucoes do repositorio <nome>

## Contexto tecnico

- Linguagem <linguagem e versao exata, ex Java 21>.
- Framework <framework e versao>.
- Build e dependencias <gerenciador declarado, ex Maven>.
- Nuvem <nuvem declarada> em <plataforma de execucao>.
- Banco <banco declarado>.
- Metodo <Kanban ou Scrum> com board <GitHub Issues ou Jira>.

## Squad

- Fronteiras de propriedade em .squad/management/DOMINIOS.yaml, prefixo
  mais longo vence.
- Transito de trabalho em .squad/management/LEDGER.jsonl, append-only.
- Ciclo e catracas em .squad/management/HANDOFFS.md.
- Especialistas externos somente por capability, registro em
  .squad/integration/ADVISORS.yaml. Nunca cite nome externo fora dele.

## Regras duras

- Handoff e linha de ledger, nunca outro canal.
- Commit nao cruza dominios sem marcador de handoff, intervencao ou
  estrutural.
- Persona ou papel nao se adota por inferencia, invocacao e explicita.
```

### 6b. Instrucoes por area, escopo por padrao de caminho

Um arquivo por area, para a regra de teste entrar somente quando o assunto
e teste, e assim por diante. No Copilot o escopo e por padrao applyTo no
frontmatter do arquivo de instrucoes, no Claude Code o escopo e por
arquivo de regras dentro do diretorio da area. Exemplo para a area de
testes.

```markdown
---
applyTo: "<padrao de caminho de teste, ex src/test/**>"
---

# Instrucoes da area de testes

- Framework de teste <framework declarado>.
- Teste novo primeiro falha, depois passa, TDD e mandatorio.
- A arvore de testes espelha a arvore de producao.
- Cobertura de regra de negocio se prova por caso de teste nomeado pela
  regra, nao por porcentagem.
```

Repita o molde para as demais areas com regra propria, exemplo dados,
infra e interface. Area sem regra propria nao ganha arquivo, completude
nao e motivo.

### 6c. Orientacao de repositorio para agentes de codigo

No arquivo de orientacao que os agentes de codigo leem, na raiz do
repositorio.

```markdown
# Orientacao para agentes de codigo

## Comandos

- Build <comando de build declarado, ex mvn -q compile>.
- Teste <comando de teste declarado, ex mvn -q test>.
- Lint e formato <comando declarado>.

## Convencoes

- Mensagem de commit <convencao declarada, ex tipo(escopo): resumo>.
- Commit por dominio, staging cruzado exige marcador, ver
  .squad/management/DOMINIOS.yaml.
- Antes de commit de artefato de squad, rodar o validador da squad.

## Fronteiras

- Nao editar .squad/management/LEDGER.jsonl fora de append.
- Nao citar nome de especialista externo fora de
  .squad/integration/ADVISORS.yaml.
```

## Entregavel 7, guardioes

Regra de decisao, nesta ordem.

1. **Reusar o global por padrao.** Se o validador global da camada
   corporativa ou o validador portavel do kit cobre a regra, use-o e nao
   crie nada. Guardiao duplicado diverge e vira duas fontes de verdade.
2. **Criar especifico somente com justificativa registrada.** Escolha do
   time exotica demais para o script global cobrir, exemplo convencao de
   linguagem que nenhum linter global conhece. A criacao exige linha de
   ledger tipo decisao com a justificativa, sem a linha o guardiao nao
   nasce.

Molde minimo de guardiao especifico, vive em .squad/management/tools/ e
roda em pre-commit e CI junto do validador.

```python
"""Guardiao especifico, <regra exotica coberta>.

Justificativa registrada em <id da linha do ledger>. Reavaliar quando o
validador global cobrir esta regra, e entao remover este arquivo.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]


def checar() -> list[str]:
    falhas: list[str] = []
    # a checagem exotica do time entra aqui, deterministica e sem rede
    return falhas


if __name__ == "__main__":
    problemas = checar()
    for problema in problemas:
        print(f"[FALHA] {problema}")
    sys.exit(1 if problemas else 0)
```
