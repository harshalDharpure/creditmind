"""Reproducible synthetic-data experiment. Not suitable for real credit decisions."""
import json
import math
import random
from pathlib import Path

MODEL_PATH = Path(__file__).with_name('model.json')
FEATURES = ('debt_to_income', 'loan_to_annual_income')

def sigmoid(value):
    return 1 / (1 + math.exp(-max(-30, min(30, value))))

def synthetic_data(count=4000, seed=42):
    """Simulate sequential applications; labels reflect an invented process, not real defaults."""
    rng = random.Random(seed)
    rows = []
    for index in range(count):
        income = rng.uniform(20000, 250000)
        debt_ratio = rng.uniform(0, 0.85)
        loan_ratio = rng.uniform(0.05, 2.5)
        logit = -3.2 + 3.1 * debt_ratio + 0.9 * loan_ratio + (0.2 if index >= count * .8 else 0)
        rows.append((income, debt_ratio, loan_ratio, int(rng.random() < sigmoid(logit))))
    return rows

def train(rows, epochs=800, learning_rate=0.8):
    weights = [0.0, 0.0, 0.0]
    for _ in range(epochs):
        gradient = [0.0, 0.0, 0.0]
        for _, debt_ratio, loan_ratio, outcome in rows:
            features = (1.0, debt_ratio, loan_ratio)
            error = sigmoid(sum(w * x for w, x in zip(weights, features))) - outcome
            for i in range(3):
                gradient[i] += error * features[i]
        for i in range(3):
            weights[i] -= learning_rate * gradient[i] / len(rows)
    return {'version': 'synthetic-logistic-v1', 'features': list(FEATURES), 'weights': weights, 'dataset_seed': 42, 'training_rows': len(rows), 'warning': 'Synthetic research only; not a real default probability.'}

def predict(model, debt_ratio, loan_ratio):
    weights = model['weights']
    return sigmoid(weights[0] + weights[1] * debt_ratio + weights[2] * loan_ratio)

def evaluate(model, rows):
    predictions = [(predict(model, debt, loan), label) for _, debt, loan, label in rows]
    brier = sum((p - y) ** 2 for p, y in predictions) / len(predictions)
    tp = sum(p >= .5 and y == 1 for p, y in predictions)
    fp = sum(p >= .5 and y == 0 for p, y in predictions)
    fn = sum(p < .5 and y == 1 for p, y in predictions)
    return {'samples': len(rows), 'brier_score': round(brier, 4), 'precision_at_0_5': round(tp / (tp + fp), 4) if tp + fp else 0.0, 'recall_at_0_5': round(tp / (tp + fn), 4) if tp + fn else 0.0, 'positive_rate': round(sum(y for _, y in predictions) / len(rows), 4)}

def main():
    rows = synthetic_data()
    split = int(len(rows) * .8)
    model = train(rows[:split])
    report = {'method': 'Chronological 80/20 split of generated applications; seed 42', 'test': evaluate(model, rows[split:]), 'limitations': 'Synthetic outcomes encode the generator assumptions; this is not an external validation or fairness assessment.'}
    MODEL_PATH.write_text(json.dumps(model, indent=2) + '\n', encoding='utf-8')
    Path(__file__).with_name('evaluation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
