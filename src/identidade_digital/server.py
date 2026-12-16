"""Servidor HTTP local do ARA 289 — só 127.0.0.1:2890."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import ErroIdentidade, analisar, validar_entrada
from .demo import executar_demo
from .web import pagina_html

PORTA_PADRAO = 2890
VERSAO = "1.0.0"
LIMITE_CORPO = 1024 * 1024


def criar_servidor(porta=PORTA_PADRAO):
    demo = executar_demo()

    class Manipulador(BaseHTTPRequestHandler):
        def log_message(self, *args):  # silêncio no terminal
            pass

        def _json(self, status, dados):
            corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(corpo)))
            self.send_header("cache-control", "no-store")
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            caminho = self.path.split("?")[0]
            if caminho == "/":
                corpo = pagina_html(demo).encode("utf-8")
                self.send_response(200)
                self.send_header("content-type", "text/html; charset=utf-8")
                self.send_header("content-length", str(len(corpo)))
                self.send_header("cache-control", "no-store")
                self.end_headers()
                self.wfile.write(corpo)
            elif caminho == "/api/health":
                self._json(200, {"ok": True, "agente": "ara289",
                                 "nome": "Identidade Digital",
                                 "versao": VERSAO, "porta": PORTA_PADRAO})
            elif caminho == "/api/demo":
                self._json(200, {"ok": True, "resultado": demo})
            else:
                self._json(404, {"ok": False,
                                 "erro": f"rota não encontrada: {caminho}"})

        def do_POST(self):
            caminho = self.path.split("?")[0]
            if caminho != "/api/conferir":
                self._json(404, {"ok": False,
                                 "erro": f"rota não encontrada: {caminho}"})
                return
            try:
                tamanho = int(self.headers.get("content-length") or 0)
                if tamanho > LIMITE_CORPO:
                    raise ErroIdentidade("corpo da requisição grande demais")
                bruto = self.rfile.read(tamanho)
                try:
                    dados = json.loads(bruto.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    raise ErroIdentidade("corpo não é JSON válido")
                resultado = analisar(validar_entrada(dados))
                self._json(200, {"ok": True, "resultado": resultado})
            except ErroIdentidade as erro:
                self._json(400, {"ok": False, "erro": str(erro)})

    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 289 · Identidade Digital em http://127.0.0.1:{porta}/")
    print("Cartão roxo de vidro. Ctrl+C para fechar.")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
