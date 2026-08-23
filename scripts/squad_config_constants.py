"""Constantes compartilhadas entre intake_parser.py, squad_config_validator.py
e qa_context_validator.py.

Modulo deliberadamente sem logica nem efeito colateral, so dados. Os tres
scripts validam o mesmo tipo_projeto em pontos diferentes do pipeline,
intake do formulario, squad_config.json e qa_context.json, e antes desta
extracao cada um carregava a mesma lista de valores aceitos com o nome
proprio, proxima adicao de tipo de projeto exigia lembrar de editar os
tres lugares.
"""

TIPOS_PROJETO_VALIDOS = [
    "python_backend",
    "java_backend",
    "typescript_backend",
    "typescript_frontend",
    "go_backend",
    "outro",
]

# SPEC-046. Mesmos tres valores que intake_parser.py, pipeline_common.py e
# squad_pipeline.py ja aceitavam cada um com a propria copia da lista
# antes desta extracao, board agora tambem atravessa squad_config.json e
# precisa da mesma checagem de valor que squad_config_validator.py ja faz
# para TIPO_PROJETO.
BOARDS_VALIDOS = ["github", "jira", "none"]

# SPEC-038, Fluxo 1. Setima pergunta da Entrevista Classica, decide se o
# alvo e um hub sem codigo de producao (SPEC-032, SPEC-034) ou uma squad
# de repositorio unico, caso especial declarado. squad_validator.py
# (SPEC-040) ja le metadata.topologia com esses dois valores literais.
TOPOLOGIA_VALIDOS = ["hub", "unico"]

# Chaves do contrato que intake_parser.py e squad_config_validator.py
# injetam a partir das respostas da entrevista, nunca exigidas dos
# defaults publicados em contract.json ou no SKILL.md.
CHAVES_INJETADAS = {
    "{{DIR_SRC}}",
    "{{DIR_TESTS}}",
    "{{NOME_DO_PROJETO}}",
    "{{GITHUB_REPO_SLUG}}",
    "{{TIPO_PROJETO}}",
    "{{BOARD}}",
    "{{TOPOLOGIA_REPOSITORIO}}",
}
