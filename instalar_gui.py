import http.server
import socketserver
import json
import urllib.parse
import os
import pathlib
import sys
import argparse

# Add current directory to path so we can import instalar
sys.path.append(str(pathlib.Path(__file__).parent.resolve()))
import instalar

PORT = 8000
WEB_DIR = pathlib.Path(__file__).parent / "installer-ui" / "dist" / "installer-ui" / "browser"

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
                        escolha = str(data.get("agentes", "1")) # 1=Claude, 2=Copilot, 3=Ambos
                        
                        if destino == "global":
                            home = pathlib.Path.home()
                            clientes = instalar.obter_clientes(home, is_global=True, escolha=escolha)
                            instalar.instalar(clientes, is_global=True)
                        else:
                            target_repo = pathlib.Path(destino).resolve()
                            clientes = instalar.obter_clientes(target_repo, is_global=False, escolha=escolha)
                            instalar.instalar(clientes, is_global=False)
                            
                    elif self.path == "/api/uninstall":
                        destino = data.get("destino", "global")
                        if destino == "global":
                            home = pathlib.Path.home()
                            clientes = [('claude', home / ".claude"), ('copilot', home / ".copilot")]
                            instalar.desinstalar(clientes, is_global=True)
                        else:
                            target_repo = pathlib.Path(destino).resolve()
                            clientes = [('claude', target_repo / ".claude"), ('copilot', target_repo / ".github")]
                            instalar.desinstalar(clientes, is_global=False)
                            
                    elif self.path == "/api/update":
                        repo_url = data.get("repo_url", "https://github.com/norisilva/squad-consultor")
                        instalar.atualizar(repo_url)
                        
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
