import pytest
from evals.runner.simulator import Scenario, UserSimulator

class MockAudit:
    def __init__(self):
        self.perguntas_fora = []
        
    def pergunta_fora_do_roteiro(self, texto):
        self.perguntas_fora.append(texto)

def test_user_simulator_matches_regex_case_insensitive(tmp_path):
    yaml_content = """
nome: test_sim
respostas:
  - match: "onde ficara o codigo"
    reply: "src/"
fallback: "fallback"
    """
    f = tmp_path / "test.yaml"
    f.write_text(yaml_content, encoding="utf-8")
    
    scenario = Scenario(f)
    sim = UserSimulator(scenario)
    
    # Ignore case deve funcionar
    resp = sim.responder("Onde Ficara o CODIGO, chefe?", "/alvo")
    assert resp == "src/"

def test_user_simulator_prioriza_regras_nao_usadas_e_repete_em_repergunta(tmp_path):
    yaml_content = """
nome: test_sim
respostas:
  - match: "codigo"
    reply: "src/"
  - match: "testes"
    reply: "tests/"
fallback: "fallback_reply"
    """
    f = tmp_path / "test.yaml"
    f.write_text(yaml_content, encoding="utf-8")

    scenario = Scenario(f)
    sim = UserSimulator(scenario)

    audit = MockAudit()

    # Primeira vez
    assert sim.responder("onde o codigo fica", "/alvo", audit) == "src/"
    # Regra nova tem prioridade mesmo com regra antiga tambem casando
    assert sim.responder("anotei o codigo, e os testes?", "/alvo", audit) == "tests/"
    # Re-pergunta de algo ja respondido repete a resposta, sem virar fallback
    assert sim.responder("confirma o diretorio do codigo?", "/alvo", audit) == "src/"
    assert len(audit.perguntas_fora) == 0
    # Pergunta que nao casa com nada cai no fallback e e auditada
    assert sim.responder("qual a cor do logo?", "/alvo", audit) == "fallback_reply"
    assert len(audit.perguntas_fora) == 1

def test_user_simulator_ignora_diacriticos(tmp_path):
    yaml_content = """
nome: test_sim
respostas:
  - match: "diretorio raiz|codigo-fonte"
    reply: "{TARGET_DIR}"
fallback: "fallback_reply"
    """
    f = tmp_path / "test.yaml"
    f.write_text(yaml_content, encoding="utf-8")

    scenario = Scenario(f)
    sim = UserSimulator(scenario)

    audit = MockAudit()

    resp = sim.responder("Qual o Diret\u00f3rio raiz onde instalo? Ou o c\u00f3digo-fonte?", "C:\\alvo", audit)
    assert resp == "C:\\alvo"
    assert len(audit.perguntas_fora) == 0

def test_user_simulator_replaces_target_dir(tmp_path):
    yaml_content = """
nome: test_sim
respostas:
  - match: "alvo"
    reply: "Meu alvo e {TARGET_DIR}."
fallback: "Vazio"
    """
    f = tmp_path / "test.yaml"
    f.write_text(yaml_content, encoding="utf-8")
    
    scenario = Scenario(f)
    sim = UserSimulator(scenario)
    
    assert sim.responder("qual o alvo?", "C:\\sandbox\\tmp", None) == "Meu alvo e C:\\sandbox\\tmp."
