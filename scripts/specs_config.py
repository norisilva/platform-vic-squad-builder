"""Constantes compartilhadas do indice deterministico e do expurgo de SPECs, SPEC-029.

Numeros unicos aqui, nunca duplicados em specs_readme_gerador.py e
specs_expurgo.py, pra mudar o limiar exigir editar um lugar so.
"""

# SPEC corrigida ou risco aceito ha mais de LIMIAR_DIAS dias vira elegivel
# pro expurgo. Contado a partir de corrigido_em, ou descoberto_em quando
# corrigido_em nao existe no frontmatter.
LIMIAR_DIAS = 3

# SPEC corrigida ou risco aceito com JANELA_SPECS ou mais SPECs de numero
# maior que o dela ainda ativas em specifications/ tambem vira elegivel,
# independente da idade. Duas regras independentes, OR entre elas, nao AND,
# qualquer uma das duas sozinha ja arquiva.
JANELA_SPECS = 10
