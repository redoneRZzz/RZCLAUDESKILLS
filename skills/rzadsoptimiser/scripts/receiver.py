"""Tiny localhost receiver: the browser tab POSTs table data here, we save it to data/raw/.
Run: RZADS_RUN=<run folder> python <skill>/scripts/receiver.py  (listens on 127.0.0.1:8765). Only accepts names [A-Za-z0-9_.-]."""
import http.server, os, re, sys
from urllib.parse import urlparse, parse_qs
RAW = os.path.join(os.path.abspath(os.environ.get('RZADS_RUN', os.getcwd())), 'data', 'raw')
os.makedirs(RAW, exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        q = parse_qs(urlparse(self.path).query); name = q.get('name', [''])[0]
        if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', name):
            self.send_response(400); self._cors(); self.end_headers(); return
        body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if 'x-www-form-urlencoded' in (self.headers.get('Content-Type') or ''):
            from urllib.parse import parse_qs as _pq
            body = _pq(body.decode('utf-8'), keep_blank_values=True).get('d', [''])[0].encode('utf-8')
        with open(os.path.join(RAW, name), 'wb') as f: f.write(body)
        self.send_response(200); self._cors(); self.send_header('Content-Type','text/plain'); self.end_headers(); self.wfile.write(b'SAVED %s %d bytes' % (name.encode(), len(body)))
        print('saved', name, len(body), flush=True)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 8765), H).serve_forever()
