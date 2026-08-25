# Contexto Persistido: Transformação Agnóstica do Esqueleto (Template)

Este documento centraliza o progresso do esforço de longa duração para tornar o template/esqueleto do `Vic Squad Builder` 100% determinístico e agnóstico. O objetivo final é que o `Vic Squad Builder` pare de tentar "adivinhar" e gere a base da squad de novos projetos simplesmente clonando essa árvore de pastas pré-validada.

## Objetivo
Deixar a pasta `template/` (copiada originalmente do `ultimate-apex-ia`) completamente livre de lógica específica de negócios. Usaremos marcadores padrões (como `{{NOME_DO_PROJETO}}`) para que a IA ou scripts do instalador os substituam durante a fase de `squad-setup`.

## Estrutura do Template Mapeada
1. **Raiz**
   - `ROADMAP.md`
2. **.claude/**
   - `settings.local.json`
   - `agents/`: Agentes específicos (ex: leo-qa, robson-reviewer) que precisam ser limpos e possivelmente renomeados.
   - `skills/`: Pastas de skills de cada persona. Precisam ter os prompts expurgados de informações sobre o sistema Apex.
3. **.squad/**
   - `management/DOMINIOS.yaml`: Redefinir para um domínio base padrão.
   - `management/LEDGER.jsonl`: Limpar o histórico e deixar um handoff virgem.
   - `management/`: Limpar ADRs de escopo fechado, mantendo apenas as estruturais.
   - `integration/ADVISORS.yaml`: Generalizar capacidades exportadas.

## Regras de Refatoração
- **Marcadores**: Use chaves duplas para variáveis (ex: `{{DOMINIO_PRINCIPAL}}`).
- **Nomes Institucionais ("Vic Squad Builder")**: A padronização das personas usa o prefixo "vic" em todas as instâncias (ex: `agente-vic-qa.md`, pasta `vic-qa`, etc), removendo qualquer nome próprio como "leo" ou "gabriel". O prefixo anterior era "brad", em alusão ao nome de uma empresa real, e foi trocado em 2026-08-19 por risco de marca registrada ao publicar este repositório como código aberto. "Vic Squad Builder" deriva de "Vika", termo que remete a turno, revezamento e esforço cooperativo em equipe, sem vínculo com nenhuma marca. Qualquer sessão ou agente que ainda tenha este documento em cache deve tratar "brad" como nome descontinuado, não recriá-lo em nenhuma instância nova.
- Nenhum conhecimento externo deve sobreviver nos arquivos `.md` das skills.
