"""Servidor local solo para preparar la presentación.

Sirve la carpeta `pagina/` y acepta PUT /guardar/<nombre>.png para guardar en `pagina/assets/`
los recortes que genera la herramienta de segmentación (solo nombres simples .png, solo 127.0.0.1).
"""
import http.server
import os
import re
import sys

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagina")
ASSETS = os.path.join(BASE, "assets")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=BASE, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def guess_type(self, path):
        t = super().guess_type(path)
        return t + "; charset=utf-8" if t.startswith("text/html") else t

    def do_PUT(self):
        m = re.fullmatch(r"/guardar/([a-z0-9-]{1,60}\.png)", self.path)
        if not m:
            self.send_error(400, "nombre no válido")
            return
        n = int(self.headers.get("Content-Length", "0"))
        if n <= 0 or n > 20 * 1024 * 1024:
            self.send_error(413)
            return
        data = self.rfile.read(n)
        if not data.startswith(b"\x89PNG"):
            self.send_error(400, "no es PNG")
            return
        with open(os.path.join(ASSETS, m.group(1)), "wb") as f:
            f.write(data)
        self.send_response(201)
        self.end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3020
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
