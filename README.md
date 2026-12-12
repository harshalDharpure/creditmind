# CreditMind

CreditMind explores a question a lending team faces every day: how can a reviewer understand the factors behind an affordability assessment? This repository currently contains an early local demonstration that calculates a transparent score from **synthetic numbers** and sends every case for manual review.

> **Project stage:** local prototype. This is a simple rule, not a trained credit model or a lending decision. Do not use it with real customer information or expose it to the public.

## Try it

You need Python 3.10 or newer. No packages need to be installed.

```powershell
python app.py
```

Open http://127.0.0.1:8000, enter fictional monthly income, monthly debt payments, and a requested loan amount, then select **Assess**. Stop the server with Ctrl+C.

## What happens

The browser sends the values to a local HTTP endpoint. The server validates them and calculates an illustrative score from debt relative to monthly income and loan amount relative to annual income. It returns the score and the rule used to calculate it. A higher score in this demonstration is not evidence of creditworthiness; every result says that manual review is required.

```mermaid
flowchart LR
    A[Synthetic values] --> B[Input validation]
    B --> C[Illustrative affordability rule]
    C --> D[Score and explanation]
    D --> E[Manual review]
```

## Check the code

```powershell
python -m unittest -v
```

The current tests check an example calculation and reject invalid numeric inputs. They do not establish model quality, fairness, security, or production readiness.

## What is missing

There is no trained model, probability-of-default estimate, model calibration, fairness evaluation, database, authentication, audit trail, or live deployment. Future work needs synthetic data generation, leakage-resistant evaluation, a model registry, human review workflows, and a security review before this can become a useful portfolio demonstration. It must never make actual regulated lending decisions without appropriate governance and validation.
