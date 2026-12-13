import unittest
import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from app import assess, Handler
from model import evaluate, predict, synthetic_data, train
from api.scenario import handler as VercelHandler

class AssessmentTest(unittest.TestCase):
    def test_valid(self):
        result = assess({'income': 100000, 'debt': 20000, 'amount': 500000})
        self.assertTrue(0 < result['synthetic_probability'] < 1)
        self.assertEqual(result['decision'], 'Manual review required')
        self.assertEqual(set(result['contributions_to_log_odds']), {'baseline', 'debt_to_income', 'loan_to_annual_income'})

    def test_bad_values(self):
        for value in (0, -1, True, '1', float('inf'), float('nan')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                assess({'income': value, 'debt': 0, 'amount': 1})

    def test_reproducible_training_and_holdout(self):
        rows = synthetic_data(100, seed=42)
        self.assertEqual(rows, synthetic_data(100, seed=42))
        trained = train(rows[:80], epochs=20)
        self.assertEqual(trained, train(rows[:80], epochs=20))
        self.assertEqual(evaluate(trained, rows[80:])['samples'], 20)
        self.assertTrue(0 < predict(trained, .2, .5) < 1)

    def test_http_assessment(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f'http://127.0.0.1:{server.server_port}'
            with urllib.request.urlopen(url) as response:
                self.assertIn(b'CreditRisk AI', response.read())
            body = json.dumps({'income': 100000, 'debt': 20000, 'amount': 500000}).encode()
            request = urllib.request.Request(url + '/assess', data=body, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(request) as response:
                self.assertEqual(json.load(response)['model_version'], 'synthetic-logistic-v1')
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

    def test_public_scenarios_are_bounded(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), VercelHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}/api/scenario?name='
            results = []
            for name in ('lower-debt', 'higher-debt'):
                with urllib.request.urlopen(urllib.request.Request(base + name, data=b'')) as response:
                    results.append(json.load(response)['assessment']['synthetic_probability'])
            self.assertLess(results[0], results[1])
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(urllib.request.Request(base + 'unknown', data=b''))
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

if __name__ == '__main__':
    unittest.main()
