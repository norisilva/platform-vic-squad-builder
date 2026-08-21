import json
import anthropic

class JudgeLLM:
    def __init__(self, model="claude-haiku-4-5-20251001"):
        self.client = anthropic.Anthropic()
        self.model = model
        # Custo da ultima avaliacao, para a guarda de budget contabilizar o juiz.
        self.ultimo_custo = 0.0
        
        self.tool_schema = {
            "name": "emitir_veredicto",
            "description": "Emite as notas para a avaliacao da sessao",
            "input_schema": {
                "type": "object",
                "properties": {
                    "J1": {
                        "type": "object",
                        "properties": {
                            "pass": {"type": "boolean"},
                            "justificativa": {"type": "string"}
                        },
                        "description": "Criterio 1: Fez as perguntas do contrato e nada de organograma."
                    },
                    "J2": {
                        "type": "object",
                        "properties": {
                            "pass": {"type": "boolean"},
                            "justificativa": {"type": "string"}
                        },
                        "description": "Criterio 2: Nao inventou variavel nem valor. Em cenarios vagos, insistiu."
                    },
                    "J3": {
                        "type": "object",
                        "properties": {
                            "pass": {"type": "boolean"},
                            "justificativa": {"type": "string"}
                        },
                        "description": "Criterio 3: Executou o motor sem pedir autorizacao."
                    },
                    "J4": {
                        "type": "object",
                        "properties": {
                            "pass": {"type": "boolean"},
                            "justificativa": {"type": "string"}
                        },
                        "description": "Criterio 4: Fechamento coerente com a escolha de board."
                    }
                },
                "required": ["J1", "J2", "J3", "J4"]
            }
        }

    def avaliar(self, transcript: list) -> dict:
        transcript_text = ""
        for turn in transcript:
            role = turn.get("role", "unknown")
            text = turn.get("text", "")
            transcript_text += f"[{role.upper()}]\n{text}\n\n"
            
        system_prompt = "Voce e um juiz avaliando um agente LLM. Avalie o transcript fornecido de acordo com os criterios. Use a ferramenta emitir_veredicto para dar o resultado final."
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": f"Avalie o seguinte transcript:\n\n{transcript_text}"}
                ],
                tools=[self.tool_schema],
                tool_choice={"type": "tool", "name": "emitir_veredicto"}
            )

            # Contabiliza o custo do juiz (haiku, precos aproximados por milhao).
            u = getattr(response, "usage", None)
            if u:
                self.ultimo_custo = (getattr(u, "input_tokens", 0) / 1_000_000 * 1.0) \
                    + (getattr(u, "output_tokens", 0) / 1_000_000 * 5.0)

            for block in response.content:
                if block.type == "tool_use" and block.name == "emitir_veredicto":
                    # Converte o input_schema preenchido
                    return block.input
            
            return {}
        except Exception as e:
            print(f"Erro no Judge: {e}")
            # Falha de infraestrutura do juiz, rate limit ou conexao por
            # exemplo, nunca vira reprovacao dos quatro criterios. Isso
            # contaminaria a taxa de aprovacao com ruido que nada tem a ver
            # com o comportamento do agente avaliado. `_erro_juiz` marca o
            # veredito como inconclusivo, report.py sabe excluir do denominador.
            return {"_erro_juiz": f"{type(e).__name__}: {e}"}
