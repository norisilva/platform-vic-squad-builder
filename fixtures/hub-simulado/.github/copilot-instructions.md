# Regras de Operacao do Copilot, perfil generico

Perfil padrao de instrucoes para o GitHub Copilot nesta squad. Aplicado
quando o tipo de projeto instanciado nao tem um perfil especifico proprio.

## Foco

- Codigo limpo, nomes claros, funcoes pequenas e sem duplicacao
  desnecessaria.
- Cobertura de testes obrigatoria pra toda mudanca de comportamento, nunca
  logica de negocio nova sem teste correspondente.
- Leitura previa da pasta docs/ antes de sugerir qualquer implementacao
  nova, pra entender decisao ja tomada antes de propor outra.

## Personas de produto no Copilot Chat

As personas de produto desta squad, `vic-biz`, `vic-pm`, `vic-arch` e
demais skills em `.claude/skills/`, ja aparecem como slash command no
Copilot Chat assim que o VS Code confiar neste workspace, descoberta
nativa via Agent Skills, sem nenhum passo manual adicional de
configuracao, SPEC-062.
