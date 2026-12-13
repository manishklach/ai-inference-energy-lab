# Bounded research

Research Intelligence selects a question. EnergyPilot proposes a policy. Neither authorizes spend or deployment. The public example performs a single read-only diagnostic. The persistent research workflow is a separate experimental design.

```mermaid
flowchart TD
  O[Objectives] --> R[Review evidence] --> G[Coverage gaps]
  G --> H[Falsifiable hypotheses] --> S[Rank experiments]
  S --> A{Within signed or recorded scope}
  A -->|No| U[Request human decision]
  U -->|Explicit grant| A
  A -->|Yes| X[Bounded execution] --> V[Independent checks]
  V --> F[Finding or unresolved outcome] --> C[Update coverage]
  C --> B{Budget and eligible work remain}
  B -->|Yes| R
  B -->|No| Z[Stop]
```

### Reproduce a diagnostic

From the candidate repository root with Python 3.10+:

```sh
python -m energybench.diagnose examples/traffic --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
```

The [fixture](../examples/traffic) produces three qualified requests, five correct but late, and one both incorrect and late. Subtracting late and incorrect independently would count one miss twice. The displayed 60 J per qualified task is simulated. Use the [independent audit](traffic.md) before trusting a bundle. A digest must come from a trusted channel.

The next question is whether queue delay accounts for the five late-only outcomes. Freeze arrivals, model, oracle, inputs and deadlines. Compare two concurrency policies in balanced blocks. Report queue and service times separately. If queue time stays fixed while service time grows, the queue-only explanation fails. A changed output or missing trace invalidates a simple speed comparison.

### Authority and learning

0 recommends. 1 permits scoped local replay. 2 adds reviewed development in isolated branches. 3 needs a separate equipment and spending grant. 4 needs controlled intervention and restoration approval. 5 would allow production changes and remains unavailable. An interrupted action with unknown completion is quarantined.

Rank information value, importance, customer relevance, independent coverage, replication, measurement feasibility, cost and risk on disclosed ordinal scales. Bayesian selection needs calibrated uncertainty on held-out groups. Bandits need logged context, supported actions and reliable outcomes. Sequential RL additionally needs transitions, constraints, validated rewards, off-policy support and safety review. An updated queue alone demonstrates none of those properties.
