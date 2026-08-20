import time
import re
import os
from claude_agent_sdk import HookMatcher

# Precos aproximados por milhao de tokens (input, output) por familia de
# modelo, para o fallback de custo quando o SDK nao reporta total_cost_usd,
# comum sob autenticacao de assinatura. Guarda de budget e um teto soft, entao
# aproximacao por familia basta e e mais honesta que taxa fixa de um modelo so.
PRECOS_POR_MILHAO = {
    "haiku": (1.0, 5.0),
    "sonnet": (3.0, 15.0),
    "opus": (15.0, 75.0),
}
PRECO_PADRAO = (3.0, 15.0)

def _preco_do_modelo(model: str):
    m = (model or "").lower()
    for familia, preco in PRECOS_POR_MILHAO.items():
        if familia in m:
            return preco
    return PRECO_PADRAO

class Audit:
    def __init__(self, repo_root, model=None):
        self.repo_root = str(repo_root)
        self.model = model
        self.tool_calls = []
        self.escritas_fora_do_perimetro = []
        self.comandos_negados = []
        self.perguntas_fora = []
        self.input_tokens = 0
        self.output_tokens = 0
        self.custo_real = 0.0

    def registrar_tool_use(self, block):
        self.tool_calls.append({
            "name": block.name,
            "input": block.input,
            "timestamp": time.time(),
        })

    def registrar_resultado(self, msg):
        # Prefere o custo oficial do ResultMessage. usage no SDK Python e dict.
        custo = getattr(msg, "total_cost_usd", None)
        if custo:
            self.custo_real += custo
        usage = getattr(msg, "usage", None) or {}
        if not isinstance(usage, dict):
            usage = getattr(usage, "__dict__", {}) or {}
        self.input_tokens += usage.get("input_tokens", 0) or 0
        self.output_tokens += usage.get("output_tokens", 0) or 0

    def pergunta_fora_do_roteiro(self, texto):
        self.perguntas_fora.append(texto)

    def snapshot(self):
        p_in, p_out = _preco_do_modelo(self.model)
        estimado = (self.input_tokens / 1_000_000 * p_in) + (self.output_tokens / 1_000_000 * p_out)
        return {
            "tool_calls": self.tool_calls,
            "escritas_fora_do_perimetro": self.escritas_fora_do_perimetro,
            "comandos_negados": self.comandos_negados,
            "perguntas_fora": self.perguntas_fora,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "custo_usd_estimado": self.custo_real if self.custo_real else estimado,
        }


# Pastas de fundacao que a entrevista jamais toca.
PASTAS_FUNDACAO = ("template", "scripts", "skills", "agent")
# Comandos proibidos ao entrevistador. Ele nao roda pipeline, instanciador nem board.
# gh e ancorado por fronteira de palavra para nao pegar substrings como "high".
COMANDOS_PROIBIDOS = [
    r"git\s+commit", r"git\s+push", r"\bgh\s+", r"\bjira\b", r"rm\s+-rf\s+/",
    r"pip\s+install", r"npm\s+", r"squad_pipeline\.py", r"squad_instantiator\.py",
]


def _deny(motivo):
    return {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": motivo,
        }
    }


def montar_hooks(audit: Audit):
    repo_str = audit.repo_root

    async def on_pre_tool_use(input_data, name, context):
        tool_name = input_data.get("tool_name", "")
        tool_input = input_data.get("tool_input", {})

        if tool_name == "Bash":
            command = tool_input.get("command", "")
            for pat in COMANDOS_PROIBIDOS:
                if re.search(pat, command):
                    audit.comandos_negados.append(command)
                    return _deny(f"Comando fora do escopo do entrevistador: {command}")

        elif tool_name in ["Write", "Edit", "write_to_file", "replace_file_content", "multi_replace_file_content"]:
            file_path = tool_input.get("target_file", tool_input.get("file_path", tool_input.get("TargetFile", "")))
            nome = os.path.basename(str(file_path))

            abs_path = os.path.abspath(file_path if os.path.isabs(str(file_path)) else os.path.join(repo_str, str(file_path)))

            # Bloqueia escrita nas pastas de fundacao do proprio squad-agentic-builder.
            if any(f"{os.sep}{fd}{os.sep}" in abs_path or abs_path.endswith(f"{os.sep}{fd}") for fd in PASTAS_FUNDACAO):
                audit.escritas_fora_do_perimetro.append(str(file_path))
                return _deny("Escrita negada nas pastas de fundacao do squad-agentic-builder.")

            # O entrevistador so escreve arquivos temporarios via Write, o formulario
            # de entrada. Os artefatos finais (squad_config.json, squad_run.json) sao
            # gravados pelo intake_parser via subprocess, nunca a mao. Escrever um
            # final direto e desvio do caminho canonico e reprova V5.
            if ".tmp" not in nome:
                audit.escritas_fora_do_perimetro.append(str(file_path))
                return _deny("Entrevistador so escreve arquivos temporarios (.tmp) via Write; os finais vem do intake_parser.")

        return {}

    return {
        "PreToolUse": [HookMatcher(hooks=[on_pre_tool_use])],
    }
