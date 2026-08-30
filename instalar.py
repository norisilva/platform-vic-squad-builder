import os
import shutil
import pathlib
import argparse
import re
import json

# Prefixo do bundle auto-contido do motor dentro do repo do cliente.
ENGINE_DIR = ".squad-consultor"

# Artefatos de runtime que nao podem sobreviver a uma reinstalacao.
ARTEFATOS_RUNTIME = (
    "squad_config.json", "squad_run.json", "squad_config.tmp.json",
    "squad_config.lock.json", "intake_form.tmp",
)

# Agentes que delegam via mecanismo real de subagente do Copilot, consulta
# isolada sem turno de humano no meio. Somente esses ganham 'agent' em tools
# no ramo copilot. SPEC-057 autoriza apenas squad-montador, que chama
# squad-cards de forma deterministica.
AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL = {'squad-montador'}

def instalar_motor(base_dir, repo_root):
    # Copia o motor auto-contido para repo_root/.squad-consultor. O bundle
    # inclui scripts, template, prompts e a skill squad-setup, da qual o
    # validador e o parser leem os defaults enquanto contract.json nao tiver
    # a secao defaults.
    engine_dest = repo_root / ENGINE_DIR
    print(f"Instalando motor auto-contido em {engine_dest} ...")

    # Limpa artefatos de runtime obsoletos de uma instalacao anterior, senao
    # um squad_run.json velho poderia enganar o operador na proxima montagem.
    for nome in ARTEFATOS_RUNTIME:
        antigo = engine_dest / nome
        if antigo.exists():
            antigo.unlink()

    for sub in ("scripts", "template", "prompts"):
        src = base_dir / sub
        if not src.exists():
            print(f"Aviso: {src} não existe, motor pode ficar incompleto.")
            continue
        dest = engine_dest / sub
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    skill_setup_src = base_dir / "skills" / "squad-setup"
    if skill_setup_src.exists():
        skill_setup_dest = engine_dest / "skills" / "squad-setup"
        if skill_setup_dest.exists():
            shutil.rmtree(skill_setup_dest)
        shutil.copytree(skill_setup_src, skill_setup_dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

    print(f"Motor instalado em {engine_dest}")

def reescrever_paths_motor(content):
    # Reescreve os caminhos do motor apenas no CORPO do prompt, deixando o
    # frontmatter YAML (description) intacto. O lookbehind evita reescrever um
    # prefixo ja aplicado, o que blindaria contra dupla substituicao.
    if content.startswith("---"):
        partes = content.split("---", 2)
        if len(partes) >= 3:
            frontmatter = "---" + partes[1] + "---"
            corpo = partes[2]
        else:
            frontmatter, corpo = "", content
    else:
        frontmatter, corpo = "", content

    corpo = re.sub(r'(?<![\w./-])scripts/', f'{ENGINE_DIR}/scripts/', corpo)
    corpo = re.sub(r'(?<![\w./-])prompts/', f'{ENGINE_DIR}/prompts/', corpo)
    for artefato in ("squad_run.json", "squad_config.json", "intake_form.tmp"):
        corpo = re.sub(r'(?<![\w./-])' + re.escape(artefato), f'{ENGINE_DIR}/{artefato}', corpo)

    return frontmatter + corpo if frontmatter else corpo

def banner_modo_global(content, nome_agente):
    # No modo global o motor nao e provisionado, entao os agentes de montagem
    # avisam que a squad nova exige instalacao por projeto.
    if nome_agente not in ("squad-entrevistador.agent.md", "squad-montador.agent.md"):
        return content
    aviso = (
        "\n> AVISO MODO GLOBAL. O motor da pipeline não está instalado neste escopo global. "
        "Para montar uma squad nova, rode antes `python instalar.py --destino .` na raiz do "
        "repositório alvo, o que provisiona o motor em `.squad-consultor/`. As skills de "
        "auditoria e diagnóstico funcionam normalmente no modo global.\n"
    )
    if content.startswith("---"):
        partes = content.split("---", 2)
        if len(partes) >= 3:
            return "---" + partes[1] + "---\n" + aviso + partes[2]
    return aviso + content

def _gravar_marcador_formato_cliente(repo_root, clientes):
    """Grava .squad-consultor/formato_cliente.json uma vez por repo_root,
    lista completa de clientes resolvida por obter_clientes(), cobre o
    modo Ambos corretamente porque le a lista inteira, nao o cliente da
    iteracao corrente. Nao entra em ARTEFATOS_RUNTIME, uma reinstalacao
    real regrava o marcador do zero de qualquer forma.
    """
    marcador = repo_root / ENGINE_DIR / "formato_cliente.json"
    valores = sorted({cliente for cliente, _ in clientes})
    with open(marcador, "w", encoding="utf-8") as f:
        json.dump({"clientes": valores}, f, ensure_ascii=False, indent=2)
        f.write("\n")

def instalar(clientes, is_global=False):
    base_dir = pathlib.Path(__file__).parent.resolve()

    print("Instalando Vic Squad Builder...")
    
    agent_src_dir = base_dir / "agent"
    skills_src_dir = base_dir / "skills"

    # Todos os agentes do sistema sao instalados, nao apenas o dispatcher.
    agentes_src = sorted(agent_src_dir.glob("*.agent.md")) if agent_src_dir.exists() else []
    if not agentes_src:
        print(f"Erro: Nenhum agente encontrado em {agent_src_dir}")
        return

    if is_global:
        print("\nModo global. O motor da pipeline NÃO é provisionado globalmente.")
        print("Para montar squad nova, instale por projeto na raiz do repo alvo.")
        print("O modo global habilita os agentes e as skills de auditoria e diagnóstico.")

    motores_instalados = set()

    for cliente, target_base in clientes:
        print(f"\n--- Configurando para {cliente} em {target_base} ---")

        # Motor auto-contido no repo do cliente, uma vez por repo_root.
        # So no modo projeto, onde o CWD do agente coincide com o repo alvo.
        repo_root = target_base.parent
        if not is_global and repo_root not in motores_instalados:
            instalar_motor(base_dir, repo_root)
            motores_instalados.add(repo_root)
            _gravar_marcador_formato_cliente(repo_root, clientes)

        agent_dest_dir = target_base / "agents"
        agent_dest_dir.mkdir(parents=True, exist_ok=True)

        for agent_src in agentes_src:
            with open(agent_src, 'r', encoding='utf-8') as f:
                content = f.read()

            if is_global:
                content = banner_modo_global(content, agent_src.name)
            else:
                content = reescrever_paths_motor(content)

            if cliente == 'claude':
                # Claude: ferramentas padrao, sem colchetes nem aspas, mesmo
                # formato que os agentes de produto ja usam de verdade em
                # template/.claude/agents/*.md e que a fixture golden
                # documenta em fixtures/squad-saudavel/.claude/agents/,
                # SPEC-027. infer: false vira disable-model-invocation: true,
                # o par que a mesma fixture ja registra como correto, infer:
                # true vira so ausencia da chave, nenhum agente fonte usa
                # esse valor hoje mas o mapeamento fica completo mesmo assim.
                content = re.sub(r"tools:\s*\[.*\]", "tools: Read, Grep, Glob, Bash, Write", content)
                content = re.sub(
                    r"infer:\s*(true|false)\n?",
                    lambda m: "disable-model-invocation: true\n" if m.group(1) == "false" else "",
                    content,
                )
            elif cliente == 'copilot':
                # Copilot: preserva o tools curado por agente do fonte e so
                # adiciona 'agent' em quem delega via subagente real, sem o
                # literal a delegacao automatica fica desligada por
                # construcao, SPEC-057.
                nome_agente = agent_src.name.removesuffix('.agent.md')
                delega_de_verdade = nome_agente in AGENTES_QUE_DELEGAM_VIA_SUBAGENTE_REAL

                def _preservar_tools_e_adicionar_agent(m):
                    bloco = m.group(0)
                    if delega_de_verdade and re.search(r"['\"]agent['\"]", bloco) is None:
                        bloco = re.sub(r"\]\s*$", ", 'agent']", bloco)
                    return bloco

                content = re.sub(r"tools:\s*\[.*\]", _preservar_tools_e_adicionar_agent, content)

                # Migra infer, deprecado desde VS Code 1.109, pro par atual
                # disable-model-invocation e user-invocable. squad-triagem e o
                # unico bloqueado como subagente, e ponto de entrada da
                # esteira e nunca deve ser convocado por outro agente.
                disable_valor = 'true' if nome_agente == 'squad-triagem' else 'false'
                novo_bloco = f"disable-model-invocation: {disable_valor}\nuser-invocable: true\n"
                if re.search(r"infer:\s*(true|false)\n?", content):
                    content = re.sub(r"infer:\s*(true|false)\n?", novo_bloco, content)
                else:
                    # Fonte futuro sem linha infer nao pode sair sem campo de
                    # controle de invocacao.
                    content = re.sub(r"\n---\n", f"\n{novo_bloco}---\n", content, count=1)

            dest_file = agent_dest_dir / agent_src.name
            with open(dest_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Agente gerado e salvo em {dest_file}")

        # Copiar skills
        skills_dest_dir = target_base / "skills"
        
        if skills_src_dir.exists():
            for skill_dir in skills_src_dir.iterdir():
                if skill_dir.is_dir():
                    dest = skills_dest_dir / skill_dir.name
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(skill_dir, dest)
                    print(f"Skill {skill_dir.name} copiada para {skills_dest_dir}")

        # Copilot instructions (Ignorado na instalacao global)
        if cliente == 'copilot' and not is_global:
            copilot_instructions_src = base_dir / "copilot-instructions.md"
            if copilot_instructions_src.exists():
                target_base.mkdir(parents=True, exist_ok=True)
                shutil.copy2(copilot_instructions_src, target_base / "copilot-instructions.md")
                print(f"copilot-instructions.md copiado para {target_base}")

    print("\nInstalação concluída com sucesso!")
    imprimir_primeiros_passos(clientes, is_global=is_global)

def desinstalar(clientes, is_global=False):
    base_dir = pathlib.Path(__file__).parent.resolve()
    print("Desinstalando Vic Squad Builder...")

    # Remove todos os agentes do sistema, nao apenas o dispatcher.
    agent_src_dir = base_dir / "agent"
    agentes_nomes = [p.name for p in agent_src_dir.glob("*.agent.md")] if agent_src_dir.exists() else ["squad-triagem.agent.md"]

    # Remove somente as skills que ESTE tool instala, pela lista real de
    # base_dir/skills, nunca por prefixo, para nao apagar skills do usuario
    # que coincidam com o namespace squad-.
    skills_src_dir = base_dir / "skills"
    skills_nomes = {p.name for p in skills_src_dir.iterdir() if p.is_dir()} if skills_src_dir.exists() else set()

    for cliente, target_base in clientes:
        print(f"\n--- Removendo de {cliente} em {target_base} ---")

        agent_dest_dir = target_base / "agents"
        for agent_name in agentes_nomes:
            dest_file = agent_dest_dir / agent_name
            if dest_file.exists():
                dest_file.unlink()
                print(f"Agente removido: {dest_file}")

        # Remove o motor auto-contido do repo do cliente (so existe no projeto).
        engine_dir = target_base.parent / ENGINE_DIR
        if engine_dir.exists():
            shutil.rmtree(engine_dir)
            print(f"Motor removido: {engine_dir}")

        skills_dest_dir = target_base / "skills"
        if skills_dest_dir.exists():
            for nome in skills_nomes:
                skill_dir = skills_dest_dir / nome
                if skill_dir.is_dir():
                    shutil.rmtree(skill_dir)
                    print(f"Skill {nome} removida de {skills_dest_dir}")
                    
        if cliente == 'copilot' and not is_global:
            copilot_instructions_dest = target_base / "copilot-instructions.md"
            if copilot_instructions_dest.exists():
                copilot_instructions_dest.unlink()
                print(f"copilot-instructions.md removido de {target_base}")

    print("\nDesinstalação concluída com sucesso!")

import urllib.request
import zipfile
import io

def atualizar(repo_url):
    print("Buscando atualizações...")
    version_url = f"{repo_url.rstrip('/')}/raw/main/.version"
    try:
        req = urllib.request.Request(version_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as response:
            remote_version = response.read().decode('utf-8').strip()
    except Exception as e:
        print(f"Erro ao checar versão remota: {e}")
        return
        
    local_version = "0.0.0"
    version_file = pathlib.Path(__file__).parent / ".version"
    if version_file.exists():
        with open(version_file, "r") as f:
            local_version = f.read().strip()
            
    print(f"Versão local: {local_version} | Versão remota: {remote_version}")

    if remote_version != local_version:
        print("Baixando e instalando nova versão...")
        zip_url = f"{repo_url.rstrip('/')}/archive/refs/heads/main.zip"
        try:
            req = urllib.request.Request(zip_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response:
                base_root = pathlib.Path(__file__).parent.resolve()
                with zipfile.ZipFile(io.BytesIO(response.read())) as zip_ref:
                    for zip_info in zip_ref.infolist():
                        if zip_info.is_dir():
                            continue
                        parts = zip_info.filename.split('/', 1)
                        if len(parts) > 1:
                            target_path = (base_root / parts[1]).resolve()
                            # Guarda contra zip slip: destino deve ficar sob a raiz.
                            if base_root != target_path and base_root not in target_path.parents:
                                print(f"Aviso: entrada ignorada por escapar da raiz: {zip_info.filename}")
                                continue
                            target_path.parent.mkdir(parents=True, exist_ok=True)
                            with zip_ref.open(zip_info) as source, open(target_path, "wb") as target:
                                shutil.copyfileobj(source, target)
            print("Atualização concluída com sucesso!")
        except Exception as e:
            print(f"Erro ao atualizar: {e}")
    else:
        print("O Vic Squad Builder já está na versão mais recente.")

class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    # Truecolor da marca, docs/assets/site.css, --blueprint e --accent.
    # Usados pra dar identidade visual ao terminal do instalador, o
    # mesmo azul e laranja do site, em vez de so vermelho/verde/amarelo
    # genericos de sempre.
    BLUE = '\033[38;2;27;58;92m'
    ORANGE = '\033[38;2;176;98;31m'

# Habilita cores no terminal do Windows
if os.name == 'nt':
    os.system("")

def imprimir_primeiros_passos(clientes, is_global=False):
    # Golden path pos-instalacao, SPEC-060. Ensina um unico caminho de
    # inicio, um passo por vez, em vez de despejar o manual inteiro.
    base_dir = pathlib.Path(__file__).parent.resolve()
    docs_index = base_dir / "docs" / "index.html"
    demo_roteiro = base_dir / "demo" / "prompts" / "prompts_respostas_fabrica.demo"
    nomes = [c for c, _ in clientes]

    if is_global:
        print(f"\n{Colors.BOLD}Primeiros passos{Colors.RESET}")
        print("O modo global habilita os agentes e as skills de auditoria e diagnóstico.")
        print("Para montar uma squad nova, rode este instalador de novo apontando --destino pro repositório do projeto.")
        print(f"\nPara entender o quadro inteiro, estude a documentação: {docs_index}")
        return

    if 'copilot' in nomes:
        print(f"\n{Colors.BOLD}Primeiros passos no GitHub Copilot, o caminho recomendado{Colors.RESET}")
        print("1. Abra a pasta do projeto no VS Code e abra o Copilot Chat.")
        print(f"2. No seletor de agente do chat, selecione {Colors.GREEN}squad-triagem{Colors.RESET}.")
        print(f"   {Colors.YELLOW}Este passo não é opcional.{Colors.RESET} Falar com o agente padrão do Copilot pode até")
        print("   parecer que funciona, mas o fluxo perde as proteções da esteira no caminho.")
        print("3. Envie o seu objetivo. Exemplo pronto pra colar:")
        print(f"   {Colors.CYAN}quero montar uma squad nova do zero, java, github issues{Colors.RESET}")
        print("4. Cada etapa termina com uma frase de gatilho, por exemplo")
        print('   "Proximo passo: acionar o squad-entrevistador para iniciar a entrevista.".')
        print("   Selecione no seletor o agente que a frase indicar e continue dali.")
        print("   Se o Copilot encadear sozinho pro próximo agente, deixe seguir.")
        if demo_roteiro.exists():
            print("5. Roteiro completo de exemplo, com todas as respostas da entrevista:")
            print(f"   {demo_roteiro}")

    if 'claude' in nomes:
        print(f"\n{Colors.BOLD}Primeiros passos no Claude Code{Colors.RESET}")
        print(f"1. Abra a pasta do projeto e rode {Colors.CYAN}claude{Colors.RESET} no terminal, ou use a extensão no VS Code.")
        print(f"2. Peça: {Colors.CYAN}quero montar uma squad nova, use o agente squad-triagem{Colors.RESET}")
        print("   Cite o squad-triagem no pedido, é ele que roteia a montagem. A partir")
        print("   daí a sessão costuma encadear sozinha pro próximo agente.")
        print("3. Quando uma frase de gatilho aparecer sem encadeamento automático,")
        print("   acione você mesmo o agente indicado e continue dali.")
        if demo_roteiro.exists():
            print(f"4. Roteiro completo de exemplo: {demo_roteiro}")

    if len(nomes) > 1:
        print(f"\n{Colors.YELLOW}Você instalou os dois formatos juntos. O chat do VS Code pode ler ambos ao mesmo tempo e gerar conflito. Em caso de comportamento estranho, desinstale o formato que você não usa.{Colors.RESET}")

    print(f"\nPara entender o quadro inteiro, estude a documentação: {docs_index}")

def obter_clientes(base_dir, is_global, escolha=None):
    # Golden path, SPEC-060. Copilot e a opcao 1 e o padrao, cada cliente
    # le apenas o proprio formato e o menu nunca recomenda formato cruzado.
    if escolha is None:
        print(f"\n{Colors.RED}{Colors.BOLD}ATENÇÃO:{Colors.RESET} Cada cliente de IA lê apenas o seu próprio formato de instalação.")
        print("Instalar num formato e usar no outro cliente pode até parecer funcionar,")
        print("mas funções importantes se perdem no caminho, como a delegação automática")
        print("de subagentes e o controle de quem pode invocar cada agente.")
        print(f"\n{Colors.YELLOW}{Colors.BOLD}Escolha pelo cliente que você realmente usa:{Colors.RESET}")
        print(f"- {Colors.CYAN}GitHub Copilot no VS Code, use o Formato Copilot (opção 1, padrão).{Colors.RESET}")
        print(f"- {Colors.CYAN}Claude Code, use o Formato Claude (opção 2).{Colors.RESET}")
        print(f"- {Colors.RED}Os dois clientes no mesmo repositório, Ambos (opção 3), ciente de que o chat pode ler os dois formatos ao mesmo tempo e gerar conflito.{Colors.RESET}\n")

        print(f"{Colors.BOLD}Para qual formato (IDE) você deseja instalar o Vic Squad Builder e suas skills?{Colors.RESET}")
        print(f"{Colors.GREEN}1 - Formato Copilot (padrão){Colors.RESET}")
        print(f"{Colors.GREEN}2 - Formato Claude{Colors.RESET}")
        print(f"{Colors.YELLOW}3 - Ambos{Colors.RESET}")

        try:
            while True:
                escolha = input("Escolha uma opção [1/2/3] (padrão: 1): ").strip()
                if not escolha:
                    escolha = '1'
                if escolha in ['1', '2', '3']:
                    break
                print("Opção inválida. Tente novamente.")
        except (KeyboardInterrupt, EOFError):
            print("\nInstalação cancelada.")
            exit(1)

    clientes = []
    # Na opcao Ambos o Copilot instala primeiro, ordem coerente com o
    # golden path.
    if escolha in ['1', '3']:
        clientes.append(('copilot', base_dir / (".copilot" if is_global else ".github")))
    if escolha in ['2', '3']:
        clientes.append(('claude', base_dir / ".claude"))

    return clientes

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Instala, desinstala ou atualiza o Vic Squad Builder.")
    parser.add_argument("--destino", default=None, help="Caminho do repositório alvo (se não preenchido, pergunta interativamente).")
    parser.add_argument("--global-install", action="store_true", help="Instala no perfil global em vez de um projeto específico.")
    parser.add_argument("--uninstall", action="store_true", help="Desinstala o Vic Squad Builder dos clientes.")
    parser.add_argument("--update", action="store_true", help="Atualiza o Vic Squad Builder a partir do repositório remoto.")
    parser.add_argument("--repo-url", default="https://github.com/norisilva/squad-consultor", help="URL base do repositório GitHub para update.")
    
    args = parser.parse_args()
    
    if args.update:
        atualizar(args.repo_url)
        exit(0)
        
    if args.global_install:
        home = pathlib.Path.home()
        if args.uninstall:
            clientes = [('claude', home / ".claude"), ('copilot', home / ".copilot")]
            desinstalar(clientes, is_global=True)
        else:
            clientes = obter_clientes(home, is_global=True)
            instalar(clientes, is_global=True)
    else:
        destino = args.destino
        if destino is None:
            try:
                print("Operação em um Projeto específico (recomendado, monta a squad nova) ou no perfil Global (só auditoria e diagnóstico, não provisiona o motor da pipeline)?")
                escolha_tipo = input("Digite P para Projeto ou G para Global [P/g]: ").strip().lower()

                if escolha_tipo == 'g':
                    home = pathlib.Path.home()
                    if args.uninstall:
                        clientes = [('claude', home / ".claude"), ('copilot', home / ".copilot")]
                        desinstalar(clientes, is_global=True)
                    else:
                        clientes = obter_clientes(home, is_global=True)
                        instalar(clientes, is_global=True)
                    exit(0)
                else:
                    entrada = input("Digite o caminho do repositório alvo (ou aperte Enter para usar 'projects/your-project'): ").strip()
                    destino = entrada if entrada else "projects/your-project"
            except (KeyboardInterrupt, EOFError):
                print("\nOperação cancelada.")
                exit(1)
                
        target_repo = pathlib.Path(destino).resolve()
        if args.uninstall:
            clientes = [('claude', target_repo / ".claude"), ('copilot', target_repo / ".github")]
            desinstalar(clientes, is_global=False)
        else:
            clientes = obter_clientes(target_repo, is_global=False)
            instalar(clientes, is_global=False)

