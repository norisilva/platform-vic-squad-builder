"""Motor comum de orquestracao de guardrails, compartilhado por
squad_qa_setup.py e squad_reviewer_setup.py.

Cada chamador mapeia RENDERERS, id de guardrail selecionado para o script
renderer real, o skill_dir onde ele mora na squad ja instanciada e o modo
de CLI que ele espera, monta o contexto tmp e chama executar_guardrails.
Este modulo nunca decide qual guardrail instalar nem escreve guardrail a
mao, so executa o que o chamador ja resolveu e classifica o resultado.
Guardrail sem id mapeado, sem skill instalada no alvo, ou cujo renderer
falhar, vai para guardrails_ignorados com o motivo em erros, nunca aborta
o processamento dos demais guardrails da lista.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Callable


def _montar_cmd(script_path: Path, contexto_tmp_path: Path, squad_root: Path, info: dict) -> list:
    modo = info["modo"]
    if modo == "out_dir":
        return [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--out-dir", str(squad_root / info["out_rel"])]
    if modo == "out_file":
        return [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--out", str(squad_root / info["out_rel"])]
    if modo == "module_root_e_out_dir":
        return [
            sys.executable, str(script_path), "--context", str(contexto_tmp_path),
            "--module-root", str(squad_root), "--out-dir", str(squad_root / info["out_rel"]),
        ]
    if modo == "module_root":
        return [sys.executable, str(script_path), "--context", str(contexto_tmp_path), "--module-root", str(squad_root)]
    raise AssertionError(f"modo desconhecido {modo}")


def executar_guardrails(
    squad_root: Path,
    guardrails_selecionados: list,
    contexto_tmp_path: Path,
    renderers: dict,
    mensagem_nao_mapeado: Callable[[str], str],
) -> dict:
    """Roda o renderer de cada guardrail selecionado.

    Devolve um dict com status, guardrails_instalados, guardrails_ignorados
    e erros. `proximos_passos` nao entra aqui, a mensagem de proximo passo
    e vocabulario especifico de cada orquestrador, cada chamador monta a
    propria depois de receber este resultado.
    """
    guardrails_instalados = []
    guardrails_ignorados = []
    erros = []

    for guardrail_id in guardrails_selecionados:
        info = renderers.get(guardrail_id)
        if info is None:
            guardrails_ignorados.append(guardrail_id)
            erros.append(mensagem_nao_mapeado(guardrail_id))
            continue

        script_path = squad_root / ".claude" / "skills" / info["skill_dir"] / "scripts" / info["script"]
        if not script_path.is_file():
            guardrails_ignorados.append(guardrail_id)
            erros.append(f"{guardrail_id}: renderer nao encontrado em {script_path}, squad instanciada sem essa skill")
            continue

        cmd = _montar_cmd(script_path, contexto_tmp_path, squad_root, info)
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            guardrails_ignorados.append(guardrail_id)
            motivo = (res.stderr.strip() or res.stdout.strip())[:500]
            erros.append(f"{guardrail_id}: renderer falhou, {motivo}")
            continue

        guardrails_instalados.append(guardrail_id)

    # falhou so quando havia pedido de verdade e nenhum guardrail saiu
    # instalado, selecao vazia ou sucesso parcial continuam status ok,
    # guardrail individual ignorado nao derruba o restante do lote.
    status = "falhou" if guardrails_selecionados and not guardrails_instalados else "ok"

    return {
        "status": status,
        "guardrails_instalados": guardrails_instalados,
        "guardrails_ignorados": guardrails_ignorados,
        "erros": erros,
    }
