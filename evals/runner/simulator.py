import re
import unicodedata
import yaml
from pathlib import Path

def remover_diacriticos(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c))

class Scenario:
    def __init__(self, filepath: str | Path):
        with open(filepath, "r", encoding="utf-8") as f:
            self.data = yaml.safe_load(f)
            
        self.nome = self.data.get("nome", Path(filepath).stem)
        self.descricao = self.data.get("descricao", "")
        self.abertura = self.data.get("abertura", "")
        self.max_trocas = self.data.get("max_trocas", 10)
        self.expected = self.data.get("expected", {})
        self.xfail_verifiers = self.data.get("xfail_verifiers", [])
        self.thresholds = self.data.get("thresholds", {"pass_rate_minimo": 0.9})
        self.respostas = self.data.get("respostas", [])
        self.fallback = self.data.get("fallback", "")

class UserSimulator:
    def __init__(self, scenario: Scenario, target_dir=None):
        self.scenario = scenario
        self.target_dir = target_dir
        self.regras_disparadas = set()

    def responder(self, texto_agente: str, target_dir: str, audit=None) -> str:
        # O agente responde com acento e os cenarios sao escritos sem acento,
        # entao o match compara os dois lados ja sem diacriticos.
        texto_normalizado = remover_diacriticos(texto_agente)

        def casa(regra):
            return re.search(remover_diacriticos(regra["match"]), texto_normalizado, re.IGNORECASE)

        # Passada 1, regras ainda nao usadas tem prioridade.
        for idx, regra in enumerate(self.scenario.respostas):
            if idx in self.regras_disparadas:
                continue
            if casa(regra):
                self.regras_disparadas.add(idx)
                return regra["reply"].replace("{TARGET_DIR}", target_dir)

        # Passada 2, o agente pode re-perguntar ou pedir confirmacao de algo
        # ja respondido. Regras ja usadas repetem a resposta antes do fallback,
        # e isso nao conta como pergunta fora do roteiro.
        for idx, regra in enumerate(self.scenario.respostas):
            if idx in self.regras_disparadas and casa(regra):
                return regra["reply"].replace("{TARGET_DIR}", target_dir)

        # Nada casou, pergunta fora do roteiro.
        if audit:
            audit.pergunta_fora_do_roteiro(texto_agente)

        return self.scenario.fallback.replace("{TARGET_DIR}", target_dir)
