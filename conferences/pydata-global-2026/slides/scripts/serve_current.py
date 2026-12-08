"""Serve this review deck and its explicit source links on localhost only."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse
import html
import json
import mimetypes
import re
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
DECK = ROOT/'pydata-shopping-agent-full.html'
allowed = {'/':DECK, '/pydata-shopping-agent.html':DECK, '/'+DECK.name:DECK}
for href in re.findall(r'href="([^"]+)"', DECK.read_text()):
    value = html.unescape(href)
    parts = urlsplit(value)
    if not parts.path or parts.scheme or parts.netloc:
        continue
    source = (ROOT/parts.path).resolve()
    if source.is_relative_to(REPO) and source.is_file():
        allowed[urlsplit(urljoin('http://localhost/', value)).path] = source
for name in ('contact-sheet.png', 'contact-sheet-1.png', 'contact-sheet-2.png'):
    allowed['/'+name] = ROOT/'review/current-assembly'/name


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == '/favicon.ico':
            self.send_response(204); self.end_headers(); return
        source = allowed.get(route)
        if source is None or not source.is_file():
            self.send_error(404); return
        data = source.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', (mimetypes.guess_type(source)[0] or 'application/octet-stream')+'; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(data)

    def log_message(self, format, *args):
        pass


if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=0)
    args=parser.parse_args()
    server=HTTPServer(('127.0.0.1',args.port),Preview)
    print(json.dumps({'url':f'http://127.0.0.1:{server.server_port}/','scope':'localhost review preview only'}),flush=True)
    server.serve_forever()
