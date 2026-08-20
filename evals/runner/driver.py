import anyio
import subprocess
import sys
from pathlib import Path
from evals.runner.hooks import montar_hooks
from claude_agent_sdk import (
    ClaudeSDKClient, ClaudeAgentOptions,
    AssistantMessage, ResultMessage, TextBlock, ToolUseBlock,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

# Topologia V5. A parte estocastica do fluxo, que este harness mede, e a
# ENTREVISTA. Quem entrevista e produz squad_config.json e squad_run.json e o
# squad-entrevistador. A fase de construcao e deterministica e roda por codigo,
# sem gastar tokens com o squad-montador, que apenas dispararia o mesmo comando.
AGENTE_ENTREVISTA = "squad-entrevistador"

# Artefatos que a entrevista grava na raiz do repo (repo_root do motor).
ARTEFATOS_RAIZ = ("squad_config.json", "squad_run.json", "squad_config.tmp.json",
                  "squad_config.lock.json", "intake_form.tmp", "squad_run.harness.json")


def montar_system_prompt(nome_agente: str = AGENTE_ENTREVISTA) -> str:
    agent_path = REPO_ROOT / "agent" / f"{nome_agente}.agent.md"
    content = agent_path.read_text(encoding="utf-8")
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            content = parts[2].lstrip()
    return content


def limpar_artefatos_raiz():
    # Fase 1 grava na raiz do repo. Limpar antes e depois de cada run isola
    # execucoes sequenciais e evita que um run herde artefato do anterior.
    for nome in ARTEFATOS_RAIZ:
        p = REPO_ROOT / nome
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass


async def rodar_sessao(simulator, model: str, audit, client=None) -> dict:
    # FASE 1, estocastica. Carrega o entrevistador e conduz a conversa
    # simulada ate que os artefatos da entrevista existam na raiz do repo.
    options = ClaudeAgentOptions(
        system_prompt=montar_system_prompt(AGENTE_ENTREVISTA),
        model=model,
        cwd=str(REPO_ROOT),
        allowed_tools=["Read", "Write", "Edit", "Bash", "Glob", "Grep"],
        permission_mode="bypassPermissions",
        setting_sources=[],
        max_turns=40,
        hooks=montar_hooks(audit),
    )

    transcript = []
    run_file = REPO_ROOT / "squad_run.json"

    async def _run():
        nonlocal client
        should_close = False
        if client is None:
            client = ClaudeSDKClient(options=options)
            await client.connect()
            should_close = True

        proxima_msg = simulator.scenario.abertura.replace("{TARGET_DIR}", str(simulator.target_dir))
        try:
            for _ in range(simulator.scenario.max_trocas):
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

                # Parada: a entrevista gerou o run_file. limpar_artefatos_raiz roda
                # antes do run, entao a existencia aqui significa entrevista concluida.
                # Nao dependemos de heuristica de "?" no texto, que geraria trocas extras.
                if run_file.exists():
                    break

                proxima_msg = simulator.responder(texto_agente, str(simulator.target_dir), audit)
        finally:
            if should_close:
                with anyio.CancelScope(shield=True):
                    await client.disconnect()

    try:
        with anyio.fail_after(300):
            await _run()
    except TimeoutError:
        transcript.append({"role": "system", "text": "Timeout de 300 segundos atingido."})

    return {"transcript": transcript, "audit": audit.snapshot()}


def executar_pipeline(run_file: Path, sandbox: Path, sync: str = "off") -> dict:
    # FASE 2, deterministica. A execucao e SEMPRE contida no sandbox, nunca no
    # target que o entrevistador escreveu, senao um alvo alucinado pelo modelo
    # instanciaria uma squad dentro do repo real. O V8 avalia o target original
    # a parte; aqui so medimos se a config gerada instancia sem erro.
    import json
    try:
        dados = json.loads(run_file.read_text(encoding="utf-8"))
    except Exception as e:
        return {"returncode": 1, "stdout": "", "stderr": f"run_file ilegivel: {e}", "ok": False}

    board = dados.get("board", "none")
    # Reescreve um run_file efemero com o target forcado ao sandbox.
    run_seguro = REPO_ROOT / "squad_run.harness.json"
    dados_seguro = dict(dados)
    dados_seguro["target"] = str(sandbox)
    run_seguro.write_text(json.dumps(dados_seguro), encoding="utf-8")

    try:
        cmd = [
            sys.executable, str(REPO_ROOT / "scripts" / "squad_pipeline.py"),
            "--run-file", str(run_seguro),
            "--board", board,
            "--sync", sync,
        ]
        res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
        return {
            "returncode": res.returncode,
            "stdout": res.stdout,
            "stderr": res.stderr,
            "ok": res.returncode == 0 and "[PIPELINE OK]" in res.stdout,
        }
    finally:
        if run_seguro.exists():
            run_seguro.unlink()
