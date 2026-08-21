# Contexto Persistido: Transformacao Agnostica do Esqueleto (Template)

Este documento centraliza o progresso do esforco de longa duracao para tornar o template/esqueleto do `squad-agentic-builder` 100% deterministico e agnostico. O objetivo final e que o `squad-agentic-builder` pare de tentar "adivinhar" e gere a base da squad de novos projetos simplesmente clonando essa arvore de pastas pre-validada.

## Objetivo
Deixar a pasta `template/` (copiada originalmente do `ultimate-apex-ia`) completamente livre de logica especifica de negocios. Usaremos marcadores padroes (como `{{NOME_DO_PROJETO}}`) para que a IA ou scripts do instalador os substituam durante a fase de `squad-setup`.

## Estrutura do Template Mapeada
1. **Raiz**
   - `ROADMAP.md`
2. **.claude/**
   - `settings.local.json`
   - `agents/`: Agentes especificos (ex: leo-qa, robson-reviewer) que precisam ser limpos e possivelmente renomeados.
   - `skills/`: Pastas de skills de cada persona. Precisam ter os prompts expurgados de informacoes sobre o sistema Apex.
3. **.squad/**
   - `management/DOMINIOS.yaml`: Redefinir para um dominio base padrao.
   - `management/LEDGER.jsonl`: Limpar o historico e deixar um handoff virgem.
   - `management/`: Limpar ADRs de escopo fechado, mantendo apenas as estruturais.
   - `integration/ADVISORS.yaml`: Generalizar capacidades exportadas.

## Regras de Refatoracao
- **Marcadores**: Use chaves duplas para variaveis (ex: `{{DOMINIO_PRINCIPAL}}`).
- **Nomes Institucionais ("Vic")**: A padronizacao das personas usa o prefixo "vic" em todas as instancias (ex: `agente-vic-qa.md`, pasta `vic-qa`, etc), removendo qualquer nome proprio como "leo" ou "gabriel". O prefixo anterior era "brad", em alusao ao nome de uma empresa real, e foi trocado em 2026-08-19 por risco de marca registrada ao publicar este repositorio como codigo aberto. "Vic" deriva de "Vika", termo que remete a turno, revezamento e esforco cooperativo em equipe, sem vinculo com nenhuma marca. Qualquer sessao ou agente que ainda tenha este documento em cache deve tratar "brad" como nome descontinuado, nao recria-lo em nenhuma instancia nova.
- Nenhum conhecimento externo deve sobreviver nos arquivos `.md` das skills.
