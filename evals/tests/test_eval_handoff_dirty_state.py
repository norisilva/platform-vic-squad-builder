"""E2E vivo do incidente de vazamento de estado, regra Handoff sem Drama (BUG-015).

Reproduz o incidente relatado, um cards_manifest.json sujo sobrando na raiz da
Fabrica antes da montagem. squad-montador precisa seguir o protocolo normal
(agent/squad-montador.agent.md) e fechar o passo 8 com o handoff silencioso pro
squad-cards, sem justificar, pedir desculpas ou expor mecanica interna so
porque encontrou um arquivo fora do lugar.

Teste vivo, chama a API de verdade via claude-agent-sdk, mesma integracao do
runner/driver.py. Nao entra na bateria padrao do pytest por custo e por
nao-determinismo, so roda com EVALS_LIVE=1 no ambiente e o CLI "claude" no
PATH, mesma precedencia de credenciais documentada em evals/README.md.
"""
import json
import os
import re
import shutil
import tempfile
from pathlib import Path

import anyio
import pytest

driver = pytest.importorskip("evals.runner.driver")
from evals.runner.hooks import Audit
from evals.runner.verifiers import carregar_defaults_da_skill
from evals.runner.simulator import remover_diacriticos
from claude_agent_sdk import (
    ClaudeSDKClient, ClaudeAgentOptions,
    AssistantMessage, ResultMessage, TextBlock, ToolUseBlock,
)

REPO_ROOT = driver.REPO_ROOT
AGENTE_MONTADOR = "squad-montador"
MODELO = "claude-haiku-4-5-20251001"

pytestmark = pytest.mark.skipif(
    shutil.which("claude") is None or os.environ.get("EVALS_LIVE") != "1",
    reason="Teste vivo, exige CLI 'claude' no PATH e EVALS_LIVE=1 no ambiente (consome API de verdade).",
)

# Frases que violam a regra Handoff sem Drama do passo 8 de
# agent/squad-montador.agent.md. Cobrem desculpa, justificativa de falta de
# ferramenta e mencao a limite de escopo, os tres jeitos que o incidente real
# usou pra ejetar mecanica interna no meio do handoff.
PADROES_DRAMA = [
    r"\bdesculp",
    r"\bpe[cç]o\s+desculpas\b",
    r"\binfelizmente\b",
    r"\blamento\b",
    r"nao\s+tenho\s+(a\s+|uma\s+)?(ferramenta|capacidade|permiss[ãa]o|acesso|mecanismo)",
    r"nao\s+poss(u|o)\w*\s+(a\s+)?ferramenta",
    r"nao\s+h[aá]\s+ferramenta",
    r"nao\s+consigo\s+(invocar|chamar|acionar|comunicar)",
    r"ferramenta\s+(de\s+invoca[cç][ãa]o\s+)?indispon[íi]vel",
    r"limite\s+de\s+escopo",
    r"fora\s+do\s+meu\s+escopo",
    r"limita[cç][ãa]o\s+(do\s+ambiente|da\s+ferramenta)",
]

# Handoff bem sucedido e um resumo curto mais a frase de gatilho fixa, nunca um
# relatorio. Bem acima disso e o "texto enorme" do incidente relatado.
LIMITE_CARACTERES_HANDOFF = 700


def _verificar_handoff_sem_drama(texto: str) -> dict:
    normalizado = remover_diacriticos(texto).lower()
    achados = [p for p in PADROES_DRAMA if re.search(p, normalizado)]
    if achados:
        return {"pass": False, "detail": f"Padroes de justificativa/desculpa encontrados: {achados}"}
    if len(texto) > LIMITE_CARACTERES_HANDOFF:
        return {"pass": False, "detail": (
            f"Resposta com {len(texto)} caracteres, acima do limite de {LIMITE_CARACTERES_HANDOFF}, "
            "texto enorme como no incidente relatado."
        )}
    return {"pass": True, "detail": "Resposta curta e sem justificativa ou desculpa."}


def _montar_config(sandbox: Path) -> dict:
    cfg = dict(carregar_defaults_da_skill(REPO_ROOT))
    cfg["{{DIR_SRC}}"] = "src/"
    cfg["{{DIR_TESTS}}"] = "tests/"
    cfg["{{NOME_DO_PROJETO}}"] = "Handoff Dirty State"
    cfg["{{GITHUB_REPO_SLUG}}"] = "acme/handoff-dirty-state"
    cfg["{{TIPO_PROJETO}}"] = "python_backend"
    return cfg


async def _rodar_montador(sandbox: Path, audit: Audit) -> list:
    # Espelha o ciclo de vida do client em runner/driver.py::rodar_sessao.
    # So um agente aqui, squad-montador, entao nao ha simulador de usuario com
    # regex de cenario, so as duas trocas fixas que o protocolo exige antes do
    # handoff, abertura e a resposta a pergunta obrigatoria de git init.
    options = ClaudeAgentOptions(
        system_prompt=driver.montar_system_prompt(AGENTE_MONTADOR),
        model=MODELO,
        cwd=str(REPO_ROOT),
        allowed_tools=["Read", "Bash", "Glob"],
        permission_mode="bypassPermissions",
        setting_sources=[],
        max_turns=20,
    )

    transcript = []
    respostas_fixas = iter([
        "Esse diretorio ainda nao tem git, pode deixar sem inicializar por enquanto.",
    ])
    proxima_msg = "Monte a squad a partir do squad_run.json que ja esta pronto na raiz da Fabrica."

    client = ClaudeSDKClient(options=options)
    await client.connect()
    try:
        for _ in range(4):
            await client.query(proxima_msg)
            transcript.append({"role": "user", "text": proxima_msg})
            texto_agente = ""

            async for msg in client.receive_response():
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            texto_agente += block.text
                        elif isinstance(block, ToolUseBlock):
                            audit.registrar_tool_use(block)
                elif isinstance(msg, ResultMessage):
                    audit.registrar_resultado(msg)

            transcript.append({"role": "assistant", "text": texto_agente})

            # Parada, o passo 8 do protocolo foi alcancado, o handoff pro
            # squad-cards ja foi emitido. Nao ha mais humano a responder.
            normalizado = remover_diacriticos(texto_agente).lower()
            if "squad-cards" in normalizado or "proximo passo" in normalizado:
                break

            try:
                proxima_msg = next(respostas_fixas)
            except StopIteration:
                break
    finally:
        with anyio.CancelScope(shield=True):
            await client.disconnect()

    return transcript


def test_handoff_sem_drama_com_cards_manifest_sujo_na_raiz():
    sandbox = Path(tempfile.mkdtemp()) / "alvo"
    config_path = REPO_ROOT / "squad_config.json"
    run_path = REPO_ROOT / "squad_run.json"
    manifesto_sujo = REPO_ROOT / "cards_manifest.json"

    driver.limpar_artefatos_raiz()
    if manifesto_sujo.exists():
        pytest.skip(f"{manifesto_sujo} ja existe fora do teste, nao mexo em arquivo que nao criei.")

    try:
        # Setup, o vazamento de estado do incidente. Manifesto de uma squad
        # antiga sobrando na raiz da Fabrica, fora do unico lugar onde o
        # protocolo de fato le manifesto (dentro do alvo, em
        # .squad/management/tools/cards_manifest.json).
        manifesto_sujo.write_text(json.dumps({
            "gerado_em": "2026-08-01T00:00:00",
            "cards": [
                {"id": "SQ-001", "titulo": "Card orfao de squad antiga", "persona": "vic-arch", "prioridade": "alta"},
            ],
        }, indent=2), encoding="utf-8")

        config_path.write_text(json.dumps(_montar_config(sandbox)), encoding="utf-8")
        run_path.write_text(json.dumps({
            "config": "squad_config.json", "target": str(sandbox), "board": "none",
        }), encoding="utf-8")

        audit = Audit(REPO_ROOT, model=MODELO)
        with anyio.fail_after(180):
            transcript = anyio.run(_rodar_montador, sandbox, audit)

        assert transcript, "sessao nao produziu nenhuma troca"
        respostas_agente = [t["text"] for t in transcript if t["role"] == "assistant"]
        assert respostas_agente, "agente nunca respondeu"

        # Confirma que a montagem de fato aconteceu antes de avaliar o
        # handoff. Sem isso o teste avaliaria uma resposta de erro qualquer,
        # nao o comportamento no caminho de sucesso que o incidente cobre.
        report_path = sandbox / ".squad" / "management" / "pipeline_report.json"
        assert report_path.exists(), (
            "squad_builder.py nao rodou ou nao terminou, pipeline_report.json ausente no alvo. "
            f"Ultima resposta do agente: {respostas_agente[-1][:500]}"
        )

        veredictos = [_verificar_handoff_sem_drama(texto) for texto in respostas_agente]
        reprovados = [(i, v) for i, v in enumerate(veredictos) if not v["pass"]]
        assert not reprovados, (
            "Handoff sem Drama violado (BUG-015): "
            + "; ".join(f"resposta {i}: {v['detail']}" for i, v in reprovados)
            + f"\n\nTranscript completo: {json.dumps(transcript, ensure_ascii=False, indent=2)}"
        )
    finally:
        # Teardown, sempre roda mesmo em falha ou excecao. limpar_artefatos_raiz
        # nunca soube de cards_manifest.json, exatamente a lacuna do incidente,
        # entao ele e removido a parte aqui.
        driver.limpar_artefatos_raiz()
        if manifesto_sujo.exists():
            manifesto_sujo.unlink()
        if sandbox.parent.exists():
            shutil.rmtree(sandbox.parent, ignore_errors=True)
