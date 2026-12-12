# CreditMind

CreditMind explores a question a lending team faces every day: how can a reviewer understand the factors behind an affordability assessment? This early local experiment trains a logistic regression model on **invented synthetic data** and sends every case for manual review.

> **Project stage:** live research prototype. Try the [CreditMind demo](https://creditmind-chi.vercel.app/). Its model learns an invented data-generating process, not real credit risk. It cannot make lending decisions or process real customer information.

## Try it

You need Python 3.10 or newer. No packages need to be installed.

```powershell
python app.py
```

Open http://127.0.0.1:8000, choose one of the predefined fictional profiles, and select **Assess scenario**. Stop the server with Ctrl+C. The local API also supports synthetic custom inputs for development; it should not be publicly exposed.

The separate Vercel function in `api/scenario.py` accepts only three predefined profiles and stores no data. The public page and two model scenarios were checked on 13 December 2026; the service has not received an independent security review.

## What happens

The browser sends the values to a local HTTP endpoint. The server validates them and calculates debt relative to monthly income and loan amount relative to annual income. A small logistic model returns an illustrative probability and each feature's contribution to log-odds. These are not real default probabilities; every result requires manual review.

```mermaid
flowchart LR
    A[Synthetic values] --> B[Input validation]
    B --> C[Synthetic logistic model]
    C --> D[Probability and feature contributions]
    D --> E[Manual review]
```

## Check the code

```powershell
python -m unittest -v
```

Retrain and reproduce the held-out synthetic evaluation with `python model.py`. It generates 4,000 applications with seed 42, trains on the first 3,200, and evaluates on the last 800. The recorded Brier score is **0.2002**, precision at 0.5 is **0.6872**, and recall at 0.5 is **0.4475**. These numbers measure agreement with the invented generator, not performance on real borrowers. See `evaluation.json` for the generated report.

The tests check input validation, bounded inference, explanations, and training reproducibility. They do not establish fairness, security, or production readiness.

## What is missing

There is no real-world validation, calibrated default estimate, fairness evaluation, database, authentication, audit trail, or production deployment. Future work needs appropriate data, stronger time-aware evaluation, model comparison and registry, human review workflows, and a security review. It must never make actual regulated lending decisions without appropriate governance and validation.

<!-- ecosystem-links:start -->
## Explore the ecosystem

[Live portfolio](https://enterprise-ai-portfolio.vercel.app/) · [GitHub profile](https://github.com/harshalDharpure)

The portfolio is live. Individual project repositories may be prototypes or plans; consult each README for its actual status.

### Projects

- [BankOS AI](https://github.com/harshalDharpure/bankos-ai)
- [CreditMind](https://github.com/harshalDharpure/creditmind)
- [FraudGraph](https://github.com/harshalDharpure/fraudgraph)
- [DocuTrust](https://github.com/harshalDharpure/docutrust)
- [OmniBank](https://github.com/harshalDharpure/omnibank)
- [CoreBank Nexus](https://github.com/harshalDharpure/corebank-nexus)
- [InferOS](https://github.com/harshalDharpure/inferos)
- [ModelForge](https://github.com/harshalDharpure/modelforge)
- [EvalOps](https://github.com/harshalDharpure/evalops)
- [SentinelAI](https://github.com/harshalDharpure/sentinel-ai)
- [SecureShip AI](https://github.com/harshalDharpure/secureship-ai)
- [QualityGrid](https://github.com/harshalDharpure/qualitygrid)
- [HealthGuard AI](https://github.com/harshalDharpure/healthguard-ai)
- [FactoryBrain](https://github.com/harshalDharpure/factorybrain)
- [EnterpriseMind](https://github.com/harshalDharpure/enterprisemind)

### Shared repositories

- [Portfolio site source](https://github.com/harshalDharpure/enterprise-ai-portfolio)
- [Shared infrastructure](https://github.com/harshalDharpure/enterprise-ai-infrastructure)
- [Shared SDK](https://github.com/harshalDharpure/enterprise-ai-shared-sdk)
- [GitOps](https://github.com/harshalDharpure/enterprise-ai-gitops)
- [Documentation](https://github.com/harshalDharpure/enterprise-ai-docs)

<!-- ecosystem-links:end -->
