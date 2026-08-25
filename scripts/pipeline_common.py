"""Nucleo compartilhado entre squad_builder.py, squad_cards_generator.py e
squad_pipeline.py, SPEC-012 e SPEC-025.

Nada aqui e estagio completo, sao os blocos que os tres scripts
precisam da mesma forma, resolucao de diretorio de hooks, execucao de
subprocesso com relatorio, leitura de squad_run.json. Extraido de
squad_pipeline.py sem reescrever a logica, so movendo o codigo de lugar,
para squad_builder.py nao correr risco de reimplementar do zero algo ja
corrigido, ver SPEC-025 para o historico dos dois bugs de hook que essa
extracao protege.
"""

import sys
import os
import re
import json
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from squad_config_constants import BOARDS_VALIDOS  # noqa: E402


def parse_dominios_yaml(target_dir: Path):
    dominios_path = target_dir / ".squad" / "management" / "DOMINIOS.yaml"
    if not dominios_path.exists():
        return None, None

    texto = dominios_path.read_text(encoding="utf-8")
    m_tipo = re.search(r"^\s*tipo_projeto:\s*[\"']?([^\"'\s]+)[\"']?", texto, re.MULTILINE)
    tipo_projeto = m_tipo.group(1).strip() if m_tipo else None

    m_slug = re.search(r"^\s*github_repo_slug:\s*[\"']?([^\"'\s]+)[\"']?", texto, re.MULTILINE)
    github_repo_slug = m_slug.group(1).strip() if m_slug else None

    return tipo_projeto, github_repo_slug


MARCADOR_HOOK = "# Gerado por scripts/squad_pipeline.py, estagio install_hook."

# pre-commit roda antes da mensagem existir, sem argumento, serve pro
# squad_validator.py, que so olha arquivo. commit-msg recebe o caminho
# do arquivo de mensagem em $1, unico jeito de staging_guard.py de fato
# enxergar os marcadores [handoff], [intervencao] e [estrutural] na
# mensagem, ele nunca funciona corretamente se chamado do pre-commit,
# a mensagem ainda nao existe nesse momento do ciclo de vida do commit.
HOOKS = {
    "pre-commit": '#!/bin/sh\n{marcador}\n# Reinstale rodando a pipeline de novo, nao editar a mao.\nset -e\n"{python}" .squad/management/tools/squad_validator.py\n',
    "commit-msg": '#!/bin/sh\n{marcador}\n# Reinstale rodando a pipeline de novo, nao editar a mao.\nset -e\n"{python}" .squad/management/tools/staging_guard.py "$1"\n',
}


def _resolver_hooks_dir_do_alvo(target_dir: Path) -> Path | None:
    """Acha onde o git do alvo de fato vai procurar hook, ou None.

    Usa o proprio git em vez de assumir .git/hooks. Cobre
    core.hooksPath configurado por politica corporativa, comum no
    publico deste produto, e worktree, onde .git e arquivo, nao
    diretorio. Antes disso, confirma que target_dir E a raiz do
    repositorio, --show-toplevel, nao so um diretorio aninhado dentro
    de um repositorio maior sem `.git` proprio. Sem essa checagem,
    instalar via --git-path hooks escreveria no hook do repositorio de
    fora inteiro, afetando projetos vizinhos que nada tem a ver com
    esta squad.
    """
    topo = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=target_dir, capture_output=True, text=True,
    )
    if topo.returncode != 0:
        return None
    try:
        if Path(topo.stdout.strip()).resolve() != target_dir.resolve():
            return None
    except OSError:
        return None

    hooks = subprocess.run(
        ["git", "rev-parse", "--git-path", "hooks"], cwd=target_dir, capture_output=True, text=True,
    )
    if hooks.returncode != 0:
        return None
    bruto = hooks.stdout.strip()
    if not bruto:
        return None
    caminho = Path(bruto)
    return caminho if caminho.is_absolute() else (target_dir / caminho)


def git_init_se_pedido(report_data: list, target_dir: Path, pedido: bool):
    """Roda `git init` no alvo antes do install_hook, so se `pedido` for True.

    Existe pra tirar a decisao de criar o repositorio git da mao do
    agente de LLM. O agente so pergunta ao humano e repassa a flag
    `--git-init`, quem valida, aceita e executa e este script, mesmo
    principio das outras etapas da pipeline. Nao pedido, ou alvo ja e
    raiz de repositorio git, pula sem barulho. Erro no `git init` nunca
    derruba a pipeline, so fica registrado no proprio estagio, o
    `instalar_hooks_git` que roda em seguida pula de novo normalmente
    se o repositorio continuar nao existindo.
    """
    if not pedido:
        return
    print("\n[>>> ESTAGIO: git_init]")
    if _resolver_hooks_dir_do_alvo(target_dir) is not None:
        resumo = f"Pulado, {target_dir} ja e raiz de repositorio git"
        report_data.append({"stage": "git_init", "status": "ok", "summary": resumo, "stdout": ""})
        print(f"[git_init] {resumo}")
        return

    try:
        res = subprocess.run(["git", "init", str(target_dir)], capture_output=True, text=True)
    except FileNotFoundError as e:
        resumo = f"Falhou, git nao encontrado no PATH, {e}"
        report_data.append({"stage": "git_init", "status": "falha", "summary": resumo, "stdout": ""})
        print(f"[git_init] {resumo}")
        return

    if res.returncode != 0:
        stderr_trunc = res.stderr[:500] + ("..." if len(res.stderr) > 500 else "")
        resumo = f"Falhou, git init retornou {res.returncode}, {stderr_trunc}"
        report_data.append({"stage": "git_init", "status": "falha", "summary": resumo, "stdout": res.stdout[:500]})
        print(f"[git_init] {resumo}")
        return

    resumo = "Repositorio git inicializado"
    report_data.append({"stage": "git_init", "status": "ok", "summary": resumo, "stdout": res.stdout[:500]})
    print(f"[git_init] {resumo}")


def instalar_hooks_git(report_data: list, target_dir: Path):
    """Grava hook de pre-commit e commit-msg no alvo, SPEC-004.

    So git e python sao garantidos, entao os hooks sao scripts nativos
    escritos por esta pipeline, nao dependem do pacote pre-commit. Alvo
    que nao e raiz de repositorio git e pulado sem falhar, squad pode
    ser instanciada antes do git init, ou aninhada dentro de um
    repositorio maior sem `.git` proprio. Hook ja existente que nao foi
    gerado por esta pipeline nunca e sobrescrito, arquivo por arquivo.
    """
    print("\n[>>> ESTAGIO: install_hook]")
    hooks_dir = _resolver_hooks_dir_do_alvo(target_dir)
    if hooks_dir is None:
        resumo = f"Pulado, {target_dir} nao e reconhecido como raiz de repositorio git"
        report_data.append({"stage": "install_hook", "status": "ok", "summary": resumo, "stdout": ""})
        print(f"[install_hook] {resumo}")
        return
    try:
        hooks_dir.mkdir(parents=True, exist_ok=True)
    except OSError as erro:
        resumo = f"Pulado, sem permissao para criar {hooks_dir}, {erro}"
        report_data.append({"stage": "install_hook", "status": "aviso", "summary": resumo, "stdout": ""})
        print(f"[install_hook] {resumo}")
        return

    instalados = []
    pulados = []
    sem_permissao = []
    for nome, template in HOOKS.items():
        hook_path = hooks_dir / nome
        if hook_path.exists():
            existente = hook_path.read_text(encoding="utf-8", errors="ignore")
            if MARCADOR_HOOK not in existente:
                pulados.append(nome)
                continue

        conteudo = template.format(marcador=MARCADOR_HOOK, python=sys.executable)
        try:
            with hook_path.open("w", encoding="utf-8", newline="\n") as f:
                f.write(conteudo)
        except OSError as erro:
            sem_permissao.append(f"{nome} ({erro})")
            continue
        try:
            modo_atual = hook_path.stat().st_mode
            os.chmod(hook_path, modo_atual | 0o111)
        except OSError:
            pass
        instalados.append(nome)

    partes = []
    if instalados:
        partes.append(f"instalados {', '.join(instalados)}")
    if pulados:
        partes.append(f"nao sobrescrito, ja existiam e nao foram gerados por esta pipeline, {', '.join(pulados)}")
    if sem_permissao:
        partes.append(f"sem permissao para escrever, {', '.join(sem_permissao)}")
    resumo = " e ".join(partes) if partes else "nada a fazer"
    status = "aviso" if sem_permissao and not instalados else "ok"
    report_data.append({"stage": "install_hook", "status": status, "summary": resumo, "stdout": ""})
    print(f"[install_hook] {resumo}")


def write_report(target_dir: Path, report_data: list):
    try:
        report_dir = target_dir / ".squad" / "management"
        os.makedirs(report_dir, exist_ok=True)
        report_path = report_dir / "pipeline_report.json"
        report_path.write_text(json.dumps(report_data, indent=2), encoding="utf-8")
    except Exception as e:
        print(f"Aviso: Nao foi possivel escrever report no alvo. Erro: {e}")


def run_stage(report_data, target_dir, stage_name, cmd, cwd, exit_code_on_fail):
    print(f"\n[>>> ESTAGIO: {stage_name}]")
    print(f"Comando: {' '.join(cmd)}")

    try:
        res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    except FileNotFoundError as e:
        report_data.append({
            "stage": stage_name,
            "status": "falha",
            "summary": f"Comando nao encontrado: {e}",
            "stdout": ""
        })
        write_report(target_dir, report_data)
        print(f"[{stage_name}] FALHOU")
        sys.exit(exit_code_on_fail)

    stdout_trunc = res.stdout[:500] + ("..." if len(res.stdout) > 500 else "")

    if res.returncode != 0:
        stderr_trunc = res.stderr[:500] + ("..." if len(res.stderr) > 500 else "")
        report_data.append({
            "stage": stage_name,
            "status": "falha",
            "summary": f"Processo retornou {res.returncode}",
            "stdout": stdout_trunc,
            "stderr": stderr_trunc
        })
        write_report(target_dir, report_data)
        print(f"[{stage_name}] FALHOU")
        print("STDOUT:", res.stdout)
        print("STDERR:", res.stderr, file=sys.stderr)
        sys.exit(exit_code_on_fail)

    report_data.append({
        "stage": stage_name,
        "status": "ok",
        "summary": "Sucesso",
        "stdout": stdout_trunc
    })
    print(res.stdout)
    return res


def get_cards_from_json(path: Path):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []


def carregar_run_file(path: Path, exigir_board: bool = True):
    """Le squad_run.json e devolve (config_path, target_dir, board).

    `exigir_board` existe porque squad_builder.py e squad_cards_generator.py
    nunca usam o campo board, so squad_pipeline.py usa de verdade, mas o
    run_file que squad-entrevistador produz sempre grava os tres campos
    juntos, entao a validacao de presenca continua exigindo os tres por
    padrao para pegar run_file corrompido cedo, e so relaxa a checagem
    de valor permitido do board quando o chamador nao precisa dele.
    """
    if not path.exists():
        print(f"[ERRO] Run file nao encontrado: {path}", file=sys.stderr)
        sys.exit(2)
    data = json.loads(path.read_text(encoding="utf-8"))
    faltando = [c for c in ("config", "target", "board") if c not in data]
    if faltando:
        print(f"[ERRO] Run file sem os campos: {faltando}", file=sys.stderr)
        sys.exit(2)
    if exigir_board and data["board"] not in BOARDS_VALIDOS:
        print(f"[ERRO] Board invalido no run file: {data['board']}", file=sys.stderr)
        sys.exit(2)
    target = Path(data["target"])
    if not target.is_absolute():
        print("[ERRO] O campo target do run file deve ser caminho absoluto.", file=sys.stderr)
        sys.exit(2)
    config = Path(data["config"])
    if not config.is_absolute():
        config = path.parent / config
    return config.resolve(), target.resolve(), data["board"]
