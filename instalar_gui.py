import http.server
import socketserver
import json
import urllib.parse
import os
import pathlib
import sys
import argparse
import subprocess
import shutil

# Add current directory to path so we can import instalar
sys.path.append(str(pathlib.Path(__file__).parent.resolve()))
import instalar

PORT = 8000
WEB_DIR = pathlib.Path(__file__).parent / "installer-ui" / "dist" / "installer-ui" / "browser"

# Python mais antigo do que isso quebra em import time em varios modulos
# do proprio projeto, que usam "X | None" sem "from __future__ import
# annotations". Nao e um numero arbitrario, e o piso real que o codigo
# ja exige hoje.
VERSAO_PYTHON_MINIMA = (3, 10)

def obter_clientes(base_path, is_global, escolha):
    # escolha: "1" = copilot, "2" = claude, "3" = ambos. Golden path,
    # SPEC-060, mesma semantica do instalar.py e dos radios da UI.
    clientes = []
    if escolha in ("1", "3"):
        if is_global:
            clientes.append(('copilot', base_path / ".copilot"))
        else:
            clientes.append(('copilot', base_path / ".github"))
    if escolha in ("2", "3"):
        clientes.append(('claude', base_path / ".claude"))
    return clientes

def desinstalar(clientes, is_global):
    # Reusa a logica compartilhada do modulo instalar para remover TODOS os
    # agentes, o motor .squad-consultor e apenas as skills conhecidas, evitando
    # a divergencia de uma copia local defasada.
    instalar.desinstalar(clientes, is_global=is_global)

def verificar_autenticacao_gh():
    # Roda o mesmo comando que board_sync.py usa antes de sincronizar,
    # 'gh auth status', pra garantir funcionamento de verdade, nao so
    # checar se uma variavel de ambiente com um nome especifico existe.
    # Cobre tanto quem logou via 'gh auth login' quanto quem exportou
    # GH_TOKEN ou GITHUB_TOKEN, os dois unicos nomes que o gh reconhece,
    # GITHUB_PAT ou qualquer outro nome nao autentica nada sozinho.
    if shutil.which("gh") is None:
        return False
    try:
        resultado = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
        return resultado.returncode == 0
    except Exception:
        return False

def verificar_versao_python():
    return sys.version_info >= VERSAO_PYTHON_MINIMA

def verificar_dependencias_projeto(caminho_requirements=None):
    # Le template/requirements.txt de verdade em vez de manter uma lista
    # de imports duplicada a mao no instalador. Antes existia so aqui e
    # so cobria "yaml, pytest" hardcoded, que ficava defasado assim que
    # o arquivo ganhasse uma dependencia nova. importlib.metadata sabe
    # resolver nome de distribuicao (ex., pyyaml) sem precisar saber o
    # nome do modulo importado (ex., yaml).
    import importlib.metadata as metadata
    import re

    caminho = caminho_requirements or (pathlib.Path(__file__).parent / "template" / "requirements.txt")
    if not caminho.exists():
        return False
    try:
        linhas = caminho.read_text(encoding="utf-8").splitlines()
    except Exception:
        return False
    for linha in linhas:
        nome = linha.split("#", 1)[0].strip()
        if not nome:
            continue
        nome = re.split(r"[<>=!~\[; ]", nome, maxsplit=1)[0].strip()
        if not nome:
            continue
        try:
            metadata.distribution(nome)
        except Exception:
            return False
    return True

def checar_ambiente():
    # SPEC-066. Leitura pura do estado do ambiente que a instalacao de
    # squads depende, Python, pip, dependencias do projeto, GitHub CLI
    # e autenticacao real do gh, sem instalar nem gravar nada. O card
    # de ambiente da UI consulta essa rota assim que a instalacao
    # termina, pra avisar o que ainda falta. iniciar_gui.bat chama
    # "python instalar_gui.py --diagnostico", que usa esta mesma
    # funcao, pra nao manter duas listas de checagem divergentes.
    pip_ok = False
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=True, capture_output=True,
        )
        pip_ok = True
    except Exception:
        pip_ok = False
    return {
        "python": verificar_versao_python(),
        "pip": pip_ok,
        "dependencias": verificar_dependencias_projeto(),
        "gh": shutil.which("gh") is not None,
        "github_auth": verificar_autenticacao_gh(),
    }

def imprimir_diagnostico_ambiente():
    # Usado por --diagnostico. Mesmo texto e mesma ordem que
    # iniciar_gui.bat sempre mostrou, so que lendo de uma unica fonte
    # de verdade, checar_ambiente(), em vez de reimplementar as 5
    # checagens em batch. Devolve True só quando os 5 itens estao OK.
    # Cor sempre envolvendo a linha inteira, nunca cortando "FALTA" do
    # rotulo no meio, pra nao quebrar as strings-ancora que os testes
    # em tests/test_instalar_ambiente.py procuram.
    C = instalar.Colors
    estado = checar_ambiente()
    rotulos = [
        ("python", "Python"),
        ("pip", "pip"),
        ("dependencias", "Dependencias do projeto"),
        ("gh", "GitHub CLI"),
        ("github_auth", "Autenticacao do GitHub"),
    ]
    print(f"{C.BOLD}{C.BLUE}Lendo as estrelas...{C.RESET} isso e o que encontrei agora neste computador,")
    for chave, rotulo in rotulos:
        ok = estado.get(chave)
        marcador = "OK   " if ok else "FALTA"
        glifo = "✓" if ok else "~"
        cor = C.GREEN if ok else C.ORANGE
        print(f"  {cor}{glifo} {marcador} {rotulo}{C.RESET}")
    tudo_ok = all(estado.get(chave) for chave, _ in rotulos)
    if tudo_ok:
        print(f"{C.GREEN}{C.BOLD}Rota livre, o casco esta pronto para zarpar.{C.RESET}")
    return tudo_ok

def imprimir_banner_porto_seguro():
    # Beat de chegada, chamado quando o servidor da GUI sobe de
    # verdade. Traco fino "blueprint", nordico/nautico, ecoando a
    # frase de venda do docs/index.html, sem exagerar no texto.
    C = instalar.Colors
    print(f"""{C.BLUE}
                 |
                /|\\
               / | \\
              /__|__\\
      {C.RESET}{C.CYAN}~~~~~~~~~~~~~~~~~~~~{C.RESET}
{C.GREEN}{C.BOLD}Porto seguro. Abrindo a interface visual...{C.RESET}
""")

def instalar_requirements(dev=False):
    # template/requirements.txt e o que o usuario normal precisa pra
    # USAR a squad instanciada. evals/requirements.txt e o harness de
    # avaliacao end-to-end de quem desenvolve ou testa a propria
    # Fabrica, testes de hardening, nao e coisa de usuario normal, so
    # entra com dev=True. Sempre --user, mesmo default recomendado do
    # golden path, nunca exige elevar o processo da GUI. Segue o
    # contrato dos outros comandos de do_POST, print em sucesso, raise
    # em falha.
    nome_arquivo = "evals/requirements.txt" if dev else "template/requirements.txt"
    requirements_path = pathlib.Path(__file__).parent / nome_arquivo
    if not requirements_path.exists():
        raise RuntimeError(f"Nao encontrei {requirements_path}")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--user", "-r", str(requirements_path)],
            check=True, capture_output=True, text=True,
        )
    except subprocess.CalledProcessError as e:
        detalhe = (e.stderr or e.stdout or str(e)).strip()
        raise RuntimeError(f"Falha ao instalar dependencias, {detalhe[-800:]}")
    print("Dependencias do projeto instaladas com sucesso")

def criar_estrutura(destino, pastas):
    # SPEC-067. Materializa no disco a arvore ilustrativa da etapa
    # Calado do Navio, a raiz mais as pastas filhas com os nomes que o
    # operador editou. instalar() ja cria seus proprios diretorios via
    # mkdir(parents=True), esse botao e so conveniencia de scaffolding
    # do projeto do operador, nunca escreve fora de destino.
    if not destino:
        raise RuntimeError("Escolha o Caminho da Fabrica antes de criar a estrutura")
    raiz = pathlib.Path(destino).resolve()
    raiz.mkdir(parents=True, exist_ok=True)

    criadas = []
    for nome in pastas or []:
        nome = (nome or "").strip().strip("/\\")
        if not nome:
            continue
        if ".." in pathlib.Path(nome).parts or pathlib.Path(nome).is_absolute():
            raise RuntimeError(f"Nome de pasta invalido, {nome!r}")
        pasta = (raiz / nome).resolve()
        if raiz not in pasta.parents and pasta != raiz:
            raise RuntimeError(f"Nome de pasta invalido, {nome!r}")
        pasta.mkdir(parents=True, exist_ok=True)
        criadas.append(nome)

    print(f"Estrutura criada em {raiz}, pastas, {', '.join(criadas) if criadas else 'nenhuma alem da raiz'}")

def salvar_github_token(token):
    # Grava via setx, pra valer em terminais futuros, e atualiza o
    # processo atual, pra checar_ambiente refletir na hora sem precisar
    # reabrir a GUI. Nunca grava o valor em arquivo nem em log.
    token = (token or "").strip()
    if not token:
        raise RuntimeError("Token vazio, nada foi salvo")
    try:
        subprocess.run(["setx", "GITHUB_TOKEN", token], check=True, capture_output=True, text=True)
    except Exception as e:
        raise RuntimeError(f"Falha ao salvar GITHUB_TOKEN, {e}")
    os.environ["GITHUB_TOKEN"] = token
    if verificar_autenticacao_gh():
        print("GITHUB_TOKEN salvo e gh auth status confirmou a autenticacao. Feche e abra um novo terminal para outros programas enxergarem o valor.")
    else:
        print("GITHUB_TOKEN salvo, mas gh auth status ainda nao reconhece o token. Confira se o token tem o escopo repo, se nao expirou, e se o GitHub CLI esta instalado.")

def atualizar(repo_url):
    print("Atualizando Vic Squad Builder do repositório oficial...")
    base_dir = pathlib.Path(__file__).parent.resolve()
    try:
        subprocess.run(["git", "pull"], cwd=base_dir, check=True)
        print("Atualizado com sucesso!")
    except Exception as e:
        print(f"Erro ao atualizar via git pull: {e}")

def selecionar_pasta():
    # Abre o seletor de pastas nativo do SO via tkinter. O TCPServer do
    # servidor e single-threaded, entao essa chamada roda na mesma thread
    # que atende a requisicao e nunca disputa com outra instancia de Tk,
    # o que evita travar a janela ou o servidor.
    import tkinter
    from tkinter import filedialog
    root = tkinter.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    try:
        caminho = filedialog.askdirectory(title="Selecione a pasta raiz da fábrica")
    finally:
        root.destroy()
    return caminho or ""

def abrir_no_editor(destino):
    # So tenta abrir o VS Code no caminho do projeto instalado, nunca
    # bloqueia nem derruba o servidor se o comando 'code' nao existir
    # no PATH do usuario, so avisa e deixa a abertura manual pra ele.
    caminho = pathlib.Path(destino).resolve() if destino else pathlib.Path(__file__).parent.resolve()
    code_bin = shutil.which("code")
    if not code_bin:
        print(f"Comando 'code' não encontrado no PATH. Abra manualmente em {caminho}.")
        return
    try:
        subprocess.Popen([code_bin, str(caminho)])
        print(f"Abrindo {caminho} no VS Code...")
    except Exception as e:
        print(f"Não consegui abrir o VS Code automaticamente, {e}. Abra manualmente em {caminho}.")

class GUIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # We must serve from WEB_DIR. If not exists, just serve current dir so it doesn't crash completely.
        directory = str(WEB_DIR) if WEB_DIR.exists() else str(pathlib.Path(__file__).parent)
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        if self.path.startswith("/api/select-folder"):
            try:
                caminho = selecionar_pasta()
                response = {"path": caminho}
            except Exception as e:
                response = {"path": "", "error": str(e)}
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        elif self.path.startswith("/api/env-status"):
            try:
                response = checar_ambiente()
            except Exception as e:
                response = {"error": str(e)}
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/"):
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length) if content_length > 0 else b""
            try:
                data = json.loads(post_data.decode('utf-8'))
            except Exception:
                data = {}

            import io
            import contextlib
            import re
            
            try:
                f = io.StringIO()
                with contextlib.redirect_stdout(f):
                    if self.path == "/api/install":
                        destino = data.get("destino", "global")
                        escolha = str(data.get("agentes", "3")) # 1=Copilot, 2=Claude, 3=Ambos
                        
                        if destino == "global":
                            home = pathlib.Path.home()
                            clientes = obter_clientes(home, is_global=True, escolha=escolha)
                            instalar.instalar(clientes, is_global=True)
                        else:
                            target_repo = pathlib.Path(destino).resolve()
                            clientes = obter_clientes(target_repo, is_global=False, escolha=escolha)
                            instalar.instalar(clientes, is_global=False)
                            
                    elif self.path == "/api/uninstall":
                        destino = data.get("destino", "global")
                        escolha = str(data.get("agentes", "3"))
                        if destino == "global":
                            home = pathlib.Path.home()
                            clientes = obter_clientes(home, is_global=True, escolha=escolha)
                            desinstalar(clientes, is_global=True)
                        else:
                            target_repo = pathlib.Path(destino).resolve()
                            clientes = obter_clientes(target_repo, is_global=False, escolha=escolha)
                            desinstalar(clientes, is_global=False)
                            
                    elif self.path == "/api/update":
                        repo_url = data.get("repo_url", "https://github.com/norisilva/squad-consultor")
                        atualizar(repo_url)

                    elif self.path == "/api/open-editor":
                        destino = data.get("destino", "")
                        abrir_no_editor(destino)

                    elif self.path == "/api/create-structure":
                        criar_estrutura(data.get("destino", ""), data.get("pastas", []))

                    elif self.path == "/api/install-requirements":
                        instalar_requirements()

                    elif self.path == "/api/set-github-token":
                        salvar_github_token(data.get("token", ""))

                    else:
                        self.send_error(404, "API not found")
                        return
                
                output = f.getvalue()
                ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
                clean_output = ansi_escape.sub('', output).strip()
                if not clean_output:
                    clean_output = "Operação realizada com sucesso"
                    
                response = {"status": "success", "message": clean_output}
            except Exception as e:
                response = {"status": "error", "message": str(e)}

            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            super().do_POST()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

def run(port=PORT):
    import webbrowser
    if not WEB_DIR.exists():
        print(f"AVISO: O diretório frontend {WEB_DIR} não existe. Rode 'ng build' na pasta installer-ui.")
    
    with socketserver.TCPServer(("", port), GUIHandler) as httpd:
        imprimir_banner_porto_seguro()
        print(f"Servidor GUI rodando em http://localhost:{port}")
        # Abre o navegador automaticamente
        webbrowser.open(f"http://localhost:{port}")
        print("Aperte Ctrl+C para encerrar o servidor e fechar esta janela.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor finalizado.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument(
        "--diagnostico", action="store_true",
        help="So verifica o ambiente e sai, sem abrir a GUI. Usado pelo iniciar_gui.bat.",
    )
    args = parser.parse_args()
    if args.diagnostico:
        sys.exit(0 if imprimir_diagnostico_ambiente() else 1)
    run(port=args.port)
