import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from leitor_local import extrair
from motor import conferir
from sugestao import preparar_revisao

PASTA = Path(__file__).resolve().parent
PEDIDOS = json.loads((PASTA / 'pedidos.json').read_text(encoding='utf-8-sig'))
class Handler(BaseHTTPRequestHandler):
    def enviar(self, status, dados, tipo='application/json'):
        corpo = dados if isinstance(dados, bytes) else json.dumps(dados).encode()
        self.send_response(status)
        self.send_header('Content-Type', tipo+'; charset=utf-8')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == '/':
            self.enviar(200, (PASTA/'index.html').read_bytes(), 'text/html')
        elif self.path == '/pedidos':
            self.enviar(200, PEDIDOS)
        else:
            self.enviar(404, {})

    def do_POST(self):
        try:
            host = '127.0.0.1:'+str(self.server.server_port)
            if self.headers.get('Host') != host or self.headers.get('Origin') not in (None, 'http://'+host):
                return self.enviar(403, {})
            tamanho = int(self.headers.get('Content-Length', 0))
            if not 0 < tamanho <= 5_000_000:
                raise ValueError('Envie um arquivo de até 5 MB.')
            dados = self.rfile.read(tamanho)
            if self.path == '/extrair' and self.headers.get_content_type() == 'application/pdf':
                self.enviar(200, preparar_revisao(extrair(dados), PEDIDOS))
            elif self.path == '/conferir' and self.headers.get_content_type() == 'application/json':
                self.enviar(200, conferir(json.loads(dados), PEDIDOS))
            else:
                self.enviar(404, {})
        except (TypeError, AttributeError, ValueError) as exc:
            self.enviar(400, dict(erro=str(exc)))


if __name__ == '__main__':
    print('Abra http://127.0.0.1:8765 no navegador. Ctrl+C para sair.')
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
