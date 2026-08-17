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

def obter_clientes(base_path, is_global, escolha):
    # escolha: "1" = claude, "2" = copilot, "3" = ambos
    clientes = []
    if escolha in ("1", "3"):
        clientes.append(('claude', base_path / ".claude"))
    if escolha in ("2", "3"):
        if is_global:
            clientes.append(('copilot', base_path / ".copilot"))
        else:
            clientes.append(('copilot', base_path / ".github"))
    return clientes

def desinstalar(clientes, is_global):
    for cliente, target_base in clientes:
        agent_dest_dir = target_base / "agents"
        skills_dest_dir = target_base / "skills"
        agent_file = agent_dest_dir / "squad-consultor.agent.md"
        
        if agent_file.exists():
            agent_file.unlink()
            print(f"Agente removido de {agent_file}")
            
        if skills_dest_dir.exists():
            for d in skills_dest_dir.iterdir():
                if d.is_dir() and d.name.startswith("squad-"):
                    shutil.rmtree(d)
                    print(f"Skill {d.name} removida de {skills_dest_dir}")
        
        if cliente == 'copilot' and not is_global:
            copilot_instructions = target_base / "copilot-instructions.md"
            if copilot_instructions.exists():
                copilot_instructions.unlink()
                print(f"copilot-instructions.md removido de {target_base}")
    print("\nDesinstalacao concluida!")

def atualizar(repo_url):
    print("Atualizando squad-consultor do repositorio oficial...")
    base_dir = pathlib.Path(__file__).parent.resolve()
    try:
        subprocess.run(["git", "pull"], cwd=base_dir, check=True)
        print("Atualizado com sucesso!")
    except Exception as e:
        print(f"Erro ao atualizar via git pull: {e}")

class GUIHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        # We must serve from WEB_DIR. If not exists, just serve current dir so it doesn't crash completely.
        directory = str(WEB_DIR) if WEB_DIR.exists() else str(pathlib.Path(__file__).parent)
        super().__init__(*args, directory=directory, **kwargs)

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
                        escolha = str(data.get("agentes", "3")) # 1=Claude, 2=Copilot, 3=Ambos
                        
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
                        
                    else:
                        self.send_error(404, "API not found")
                        return
                
                output = f.getvalue()
                ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
                clean_output = ansi_escape.sub('', output).strip()
                if not clean_output:
                    clean_output = "Operacao realizada com sucesso"
                    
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
        print(f"AVISO: O diretorio frontend {WEB_DIR} nao existe. Rode 'ng build' na pasta installer-ui.")
    
    with socketserver.TCPServer(("", port), GUIHandler) as httpd:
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
    args = parser.parse_args()
    run(port=args.port)
