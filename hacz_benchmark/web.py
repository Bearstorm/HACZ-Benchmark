"""Read-only ingress status for development; execution remains explicit CLI."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import html
import pathlib

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        body = """<!doctype html><html lang="sk"><meta charset="utf-8"><title>HACZ Benchmark</title>
        <h1>HACZ Benchmark 0.1.0</h1><p>Vývojová verzia – offline test.</p>
        <p>Spúšťanie cez web zatiaľ nie je povolené. Vyžaduje overený súbor pravidiel a bezpečnostné testy.</p></html>"""
        data=body.encode()
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(data)

if __name__=="__main__":
    ThreadingHTTPServer(("0.0.0.0",8099),Handler).serve_forever()
