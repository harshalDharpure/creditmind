"""Loopback-only synthetic affordability demonstration."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from model import MODEL_PATH, predict
from urllib.parse import parse_qs, urlsplit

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
    debt_ratio = debt / income
    loan_ratio = amount / (income * 12)
    model = json.loads(MODEL_PATH.read_text(encoding='utf-8'))
    probability = predict(model, debt_ratio, loan_ratio)
    return {"synthetic_probability": round(probability, 4), "decision": "Manual review required", "model_version": model['version'], "debt_to_income": round(debt_ratio, 4), "loan_to_annual_income": round(loan_ratio, 4), "contributions_to_log_odds": {"baseline": round(model['weights'][0], 4), "debt_to_income": round(model['weights'][1] * debt_ratio, 4), "loan_to_annual_income": round(model['weights'][2] * loan_ratio, 4)}, "explanation": "This model was trained on invented data. Its output is not a real default probability or lending recommendation."}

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
        url = urlsplit(self.path)
        if url.path == '/api/scenario':
            from demo import run_scenario
            try:
                names = parse_qs(url.query).get('name', [])
                if len(names) != 1:
                    raise ValueError('Choose one predefined synthetic scenario')
                return self.send_content(200, json.dumps(run_scenario(names[0])).encode(), 'application/json')
            except ValueError:
                return self.send_content(400, b'{"error":"Invalid scenario"}', 'application/json')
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
