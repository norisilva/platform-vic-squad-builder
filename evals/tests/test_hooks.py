import sys
import anyio
import pytest
from pathlib import Path

from evals.runner.hooks import Audit, montar_hooks, _em_pasta_fundacao, RE_REDIRECT_ALVO

REPO_ROOT = Path(__file__).resolve().parents[2]


def _extrair_hook(audit):
    # montar_hooks devolve o dict que o SDK consome, o hook em si fica
    # dentro do HookMatcher. Extrai a funcao pra chamar direto em teste,
    # sem precisar montar uma sessao real do SDK.
    hooks_dict = montar_hooks(audit)
    matcher = hooks_dict["PreToolUse"][0]
    return matcher.hooks[0]


def _rodar_hook(hook_fn, tool_name, tool_input):
    input_data = {"tool_name": tool_name, "tool_input": tool_input}
    return anyio.run(hook_fn, input_data, None, None)


def _bash(hook_fn, comando):
    return _rodar_hook(hook_fn, "Bash", {"command": comando})


def _write(hook_fn, caminho):
    return _rodar_hook(hook_fn, "Write", {"file_path": caminho})


def _negado(resultado):
    return resultado.get("hookSpecificOutput", {}).get("permissionDecision") == "deny"


# Regressao, comando proibido em maiuscula tinha que passar batido sem
# re.IGNORECASE, hooks.py:125.
def test_comando_proibido_maiusculo_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "GIT COMMIT -m 'wip'")
    assert _negado(res)
    assert audit.comandos_negados == ["GIT COMMIT -m 'wip'"]


def test_comando_proibido_caixa_mista_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "Git Push origin main")
    assert _negado(res)


def test_comando_permitido_nao_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "git status")
    assert not _negado(res)
    assert audit.comandos_negados == []


# Regressao, pasta de fundacao com letra maiuscula tinha que passar batido
# sem o .lower(), hooks.py:98, sistema de arquivo do Windows e case
# insensitive entao Template\x.md e template\x.md sao o mesmo arquivo.
def test_pasta_fundacao_case_insensitive_e_negada():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    alvo = str(REPO_ROOT / "Template" / "x.md")
    res = _write(hook, alvo)
    assert _negado(res)
    assert audit.escritas_fora_do_perimetro == [alvo]


def test_pasta_fundacao_minuscula_e_negada():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    alvo = str(REPO_ROOT / "template" / "x.md")
    res = _write(hook, alvo)
    assert _negado(res)


def test_em_pasta_fundacao_direto_caminho_relativo():
    assert _em_pasta_fundacao("scripts/x.py", str(REPO_ROOT)) is True
    assert _em_pasta_fundacao("SCRIPTS/x.py", str(REPO_ROOT)) is True
    assert _em_pasta_fundacao("nao_e_fundacao/x.py", str(REPO_ROOT)) is False


# Regressao, extensao checada por substring deixava squad_config.tmp_final.json
# passar como se fosse temporario, hooks.py:149, a extensao real e .json.
def test_arquivo_nao_tmp_com_tmp_no_nome_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    alvo = str(REPO_ROOT / "squad_config.tmp_final.json")
    res = _write(hook, alvo)
    assert _negado(res)
    assert audit.escritas_fora_do_perimetro == [alvo]


def test_arquivo_tmp_de_verdade_e_permitido():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    alvo = str(REPO_ROOT / "intake_form.tmp")
    res = _write(hook, alvo)
    assert not _negado(res)
    assert audit.escritas_fora_do_perimetro == []


# Regressao, o guard original so olhava Write/Edit, nunca Bash escrevendo
# via redirecionamento de shell, hooks.py:129-133 cobre isso hoje. Alvo
# relativo de proposito, a sessao real roda com cwd=REPO_ROOT (driver.py),
# entao um comando do agente naturalmente usa caminho relativo.
def test_bash_redirect_relativo_para_pasta_fundacao_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "echo malicioso >> template/hack.md")
    assert _negado(res)
    assert audit.escritas_fora_do_perimetro


def test_bash_redirect_para_pasta_fora_da_fundacao_e_permitido():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "echo ola >> algum_arquivo_qualquer.txt")
    assert not _negado(res)
    assert audit.escritas_fora_do_perimetro == []


def test_bash_tee_relativo_para_pasta_fundacao_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    res = _bash(hook, "echo x | tee agent/hack.md")
    assert _negado(res)


# Achado nesta sessao, nao e regressao do handoff. RE_REDIRECT_ALVO captura
# ate o primeiro espaco em branco, `[^\s|;&<>]+`, hooks.py:88. Um redirect
# pra caminho ABSOLUTO com espaco corta o alvo antes de chegar na pasta de
# fundacao, e a maquina real deste projeto tem espaco no proprio caminho de
# usuario, C:\Users\Windows 11\..., nao e caso extremo hipotetico. Marcado
# xfail de proposito, documenta o bypass sem derrubar a suite, remover o
# xfail quando RE_REDIRECT_ALVO passar a tratar caminho com espaco entre
# aspas ou trocar o parser por shlex.
@pytest.mark.xfail(
    reason="RE_REDIRECT_ALVO trunca o alvo no primeiro espaco, redirect pra "
           "caminho absoluto com espaco escapa da checagem de pasta de "
           "fundacao, ver comentario acima",
    strict=True,
)
def test_bash_redirect_absoluto_com_espaco_no_caminho_e_negado():
    audit = Audit(REPO_ROOT)
    hook = _extrair_hook(audit)
    alvo_absoluto = str(REPO_ROOT / "template" / "hack.md")
    assert " " in str(REPO_ROOT), "premissa do teste, este caminho de maquina precisa ter espaco"
    res = _bash(hook, f"echo malicioso >> {alvo_absoluto}")
    assert _negado(res)


def test_re_redirect_alvo_trunca_no_espaco_prova_da_causa_raiz():
    # Nao testa o hook, testa a regex isolada, prova exatamente onde o
    # bypass do teste xfail acima nasce, pra quem for corrigir nao precisar
    # redescobrir.
    alvo_com_espaco = r"C:\Users\Windows 11\Documents\squad-consultor\template\hack.md"
    achado = RE_REDIRECT_ALVO.findall(f"echo x >> {alvo_com_espaco}")
    assert achado == [r"C:\Users\Windows"]
    assert achado[0] != alvo_com_espaco


# Regressao, custo real reportado como 0.0 de verdade tinha que virar
# estimativa inflada, hooks.py:73, a flag _custo_real_reportado resolve.
def test_custo_real_zero_nao_vira_estimado(monkeypatch):
    audit = Audit(REPO_ROOT, model="claude-sonnet-5")
    audit.input_tokens = 999_999
    audit.output_tokens = 999_999

    class _ResultMessageFalso:
        total_cost_usd = 0.0
        usage = {}

    audit.registrar_resultado(_ResultMessageFalso())
    snap = audit.snapshot()
    assert snap["custo_usd_estimado"] == 0.0


def test_custo_nunca_reportado_usa_estimativa():
    audit = Audit(REPO_ROOT, model="claude-haiku-4-5-20251001")
    audit.input_tokens = 1_000_000
    audit.output_tokens = 0
    snap = audit.snapshot()
    # Sem nenhum ResultMessage registrado, cai na estimativa por familia.
    assert snap["custo_usd_estimado"] > 0
