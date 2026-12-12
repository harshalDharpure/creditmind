"""Loopback-only synthetic affordability demonstration."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

def assess(data):
    values = []
    for name in ("income", "debt", "amount"):
        value = data.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100000000 or value != value:
            raise ValueError("Invalid number")
        values.append(value)
    income, debt, amount = values
    if not income or not amount:
        raise ValueError("Income and amount must be positive")
    score = max(0, min(100, round(100 - 60 * debt / income - 15 * amount / (income * 12))))
    return {"score": score, "decision": "Manual review required", "explanation": "Illustrative rule: 100 minus 60 times debt-to-income minus 15 times loan-to-annual-income, capped at 0–100."}

class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        if self.path == '/':
            self.send_content(200, (Path(__file__).parent / 'index.html').read_bytes(), 'text/html; charset=utf-8')
        else:
            self.send_content(404, b'Not found', 'text/plain')

    def do_POST(self):
        if self.path != '/assess':
            return self.send_content(404, b'Not found', 'text/plain')
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 4096:
                raise ValueError('Invalid request size')
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError('Expected object')
            self.send_content(200, json.dumps(assess(data)).encode(), 'application/json')
        except (ValueError, UnicodeDecodeError):
            self.send_content(400, b'{"error":"Invalid input"}', 'application/json')

if __name__ == '__main__':
    print('http://127.0.0.1:8000', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
