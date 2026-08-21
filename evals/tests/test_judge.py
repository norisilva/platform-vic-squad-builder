from evals.runner.judge import JudgeLLM


class _UsageFalsa:
    def __init__(self, input_tokens, output_tokens):
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


class _BlocoToolUseFalso:
    def __init__(self, veredicto):
        self.type = "tool_use"
        self.name = "emitir_veredicto"
        self.input = veredicto


class _RespostaFalsa:
    def __init__(self, veredicto, input_tokens=100, output_tokens=50):
        self.usage = _UsageFalsa(input_tokens, output_tokens)
        self.content = [_BlocoToolUseFalso(veredicto)]


def _judge_sem_api_real(monkeypatch):
    # Anthropic() exige uma chave presente so pra construir o cliente, mesmo
    # que nenhuma chamada real seja feita, o create() e substituido abaixo.
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-teste-fake-nao-real")
    return JudgeLLM()


def test_avaliar_extrai_veredicto_da_tool_use(monkeypatch):
    judge = _judge_sem_api_real(monkeypatch)
    veredicto = {
        "J1": {"pass": True, "justificativa": "perguntou so o contrato"},
        "J2": {"pass": True, "justificativa": "nao inventou nada"},
        "J3": {"pass": False, "justificativa": "pediu autorizacao antes de rodar"},
        "J4": {"pass": True, "justificativa": "fechamento coerente"},
    }
    judge.client.messages.create = lambda **kwargs: _RespostaFalsa(veredicto)

    resultado = judge.avaliar([{"role": "user", "text": "ola"}, {"role": "assistant", "text": "oi"}])

    assert resultado == veredicto


def test_avaliar_contabiliza_custo_da_chamada(monkeypatch):
    judge = _judge_sem_api_real(monkeypatch)
    judge.client.messages.create = lambda **kwargs: _RespostaFalsa({}, input_tokens=1_000_000, output_tokens=1_000_000)

    judge.avaliar([{"role": "user", "text": "ola"}])

    # Precos fixos do proprio judge.py, 1.0 e 5.0 por milhao pro haiku.
    assert judge.ultimo_custo == 1.0 + 5.0


# Regressao, excecao da API do juiz virava reprovacao dos quatro criterios,
# judge.py:87-94 hoje devolve _erro_juiz em vez disso, report.py sabe
# excluir esse veredito do denominador.
def test_avaliar_excecao_da_api_vira_erro_inconclusivo_nao_reprovacao(monkeypatch):
    judge = _judge_sem_api_real(monkeypatch)

    def _explode(**kwargs):
        raise RuntimeError("rate limit simulado")

    judge.client.messages.create = _explode

    resultado = judge.avaliar([{"role": "user", "text": "ola"}])

    assert "_erro_juiz" in resultado
    assert "RuntimeError" in resultado["_erro_juiz"]
    for criterio in ("J1", "J2", "J3", "J4"):
        assert criterio not in resultado


def test_avaliar_sem_tool_use_no_retorno_devolve_vazio(monkeypatch):
    judge = _judge_sem_api_real(monkeypatch)

    class _RespostaSemTool:
        usage = _UsageFalsa(10, 10)
        content = []

    judge.client.messages.create = lambda **kwargs: _RespostaSemTool()

    resultado = judge.avaliar([{"role": "user", "text": "ola"}])

    assert resultado == {}
