# Toward Predictive Inference Intelligence

**AI Inference Power & Energy Lab · Technical publication draft**
**Status:** Publication candidate — pending independent review.

## Abstract

Could an inference service anticipate its own energy, latency and deadline exposure before spending tokens? This draft frames predictive inference intelligence as a research direction: observe history, predict outcome, decide route (rule, model or review, or abstain), then verify by independent replay. It is a hypothesis, not a capability. No predictive accuracy, autonomous optimization, or savings is claimed.

## 1. The research question

Before serving a request, can we estimate how long it will take, how much energy it will use, and whose deadline is exposed? After serving, can we measure which tasks improved, which regressed and which neighbors paid for the change? The goal is more correct, timely work per joule, not a higher training score.

The loop is:

```
observe history → predict outcome → decide route → verify independently → new evidence
```

Each stage is offline and bounded; production intervention requires separate authorization and evidence gates.

## 2. Why prediction is hard

Historical observations do not generalize to unfamiliar inputs. Repeated runs on the same tasks test consistency, not breadth. Temperature varies across runs, board readings can disagree, and service ratios exclude host energy and recovery. A learned policy must be compared against fixed decisions on equivalent arrivals, quality requirements and resource budgets, including failed and late work.

Bounds that keep learning safe:

- the learner does not change its independent evaluator, ground truth, final holdouts, permissions or spending controls;
- training and evaluation costs are counted separately from serving costs;
- repeated tuning against a holdout invalidates its independence.

## 3. Public basis

The public summaries that motivate this direction — selective model use improving timely correctness under load on A100 and H100, cache payback depending on hit rate and residency, deadline cliffs moving qualification from 9/9 to 0/9 — are all scoped summaries or synthetic illustrations. None establishes that prediction works, and none measures predictive accuracy.

## 4. Visual

![Predict before you serve](visuals/infographic-predictive-intelligence.svg)

![Bounded learning loop](visuals/flowchart-bounded-learning.svg)

## 5. What we do not claim

- No predictive accuracy result.
- No autonomous optimization or learned controller in production.
- No energy savings or commercial benefit.
- No generalization beyond the studied workloads.

## References (public, in this repository)

- [Learning from inference outcomes](docs/vision.md#learning-from-inference-outcomes).
- [Prediction boundaries](docs/publications/prediction-boundaries.md).
- [Reinforcement learning and inference energy](docs/publications/rl-inference-energy.md).
- [Public claim ledger](docs/research-progress.md#public-claim-ledger).
- [Research roadmap](docs/research-roadmap.md).

---

*This draft is a publication candidate and expresses no claim beyond the public evidence cited.*
