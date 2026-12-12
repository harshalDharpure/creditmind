"""Stateless Vercel endpoint, limited to predefined fictional profiles."""
import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlsplit
from demo import run_scenario

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            names = parse_qs(urlsplit(self.path).query).get('name', [])
            if len(names) != 1:
                raise ValueError('Choose one predefined synthetic scenario')
            body = json.dumps(run_scenario(names[0])).encode()
            status = 200
        except ValueError as error:
            body = json.dumps({'error': str(error)}).encode()
            status = 400
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)
