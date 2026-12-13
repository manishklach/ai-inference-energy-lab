# Platform architecture

**AI Inference Power & Energy Lab** · [Capability evidence](product-capabilities.md) · [Product roadmap](product-roadmap.md) · [Strategy](product-strategy.md)

Follow a proposed scheduler change. Would it use less energy by keeping the GPU busy, or simply make users wait longer? The first path tests the accounting on a CPU. The second shows what a physical comparison would need. Status labels refer to public capabilities.

```mermaid
flowchart TD
  L["AI Inference Power & Energy Lab"] --> T["Model task + output oracle + deadlines"] --> E["EnergyEval • limited to tested tasks"]
  E --> B["Scientific Data Platform<br/>experimental bundle format"]
  B --> V["Independent replay<br/>verified on CPU fixture"]
  V --> R["Research Intelligence<br/>experimental diagnosis"]
  R -.-> H["Human review of next test"]
  H -.-> D["Digital Twin<br/>blocked on validation"]
  H -.-> P["EnergyPilot<br/>planned shadow comparison"]
  D -.-> P
```

```mermaid
flowchart TD
  G["GPU execution"] --> O["GPU Observatory<br/>limited sensor validation"]
  G -.-> K["Kernel Intelligence<br/>verified interval math only"]
  G -.-> M["Memory Intelligence<br/>experimental"]
  F["Failed attempts"] --> I["Failure Intelligence<br/>verified synthetic audit"]
  O -.-> J["Match clocks, workload and scope"]
  K -.-> J
  M -.-> J
  I -.-> J
  J -.-> Q["Review quality, latency,<br/>energy and reliability together"]
```

Solid arrows identify existing operations, including manual replay. Dotted arrows require new evidence or integration. The failure audit consumes a separate synthetic example. No automatic join combines its costs with traffic energy. The diagrams below describe proposed workflows, including the Evidence Graph and Research Findings Registry.

| Decision | What must survive review |
|---|---|
| More useful answers per joule | Recompute the [oracle, deadline and full energy denominator](traffic.md) under identical arrivals. Reject unsupported energy even when service passes. |
| Faster, reliable inference | Keep queue time and failure history. [Audit retries](gpu-failure-intelligence.md) before recommending rollout. |
| Better hardware understanding | Inspect [interval overlap](kernel.md), thermal state and actual memory counters. Timing cannot establish cache misses. |
| Evidence-supported optimization | Authorize a controlled intervention separately, preserve negative outcomes and replicate before deployment. |

## Human guidance and learning

People define the task, unacceptable errors and scientific objective. Reviewers help establish a reference, independent checks establish which claims the evidence supports, and humans remain responsible for any intervention. This diagram shows the intended progression. Dashed paths need additional validation or implementation. See [readiness and controls](autonomous-research.md#learning-readiness).

```mermaid
flowchart TD
  H[Human expertise] --> O[Task and scientific objective]
  O --> L[Blinded feedback and reference labels]
  L --> C[Evaluator calibration]
  C --> E[EnergyEval and independent verification]
  E --> V[Scoped scientific evidence]
  V --> S[Scientific Data Platform]
  S -.-> D[Digital Twin with abstention]
  V --> R[Research Intelligence]
  V --> P[EnergyPilot]
  D -.-> R
  D -.-> P
  H --> Q[Expert priorities and preferences]
  Q --> R
  Q --> P
  R --> X[Experiment selection]
  P --> Y[Candidate optimization policy]
  X --> A{Human authorization}
  Y --> A
  A -->|Granted| B[Controlled outcomes]
  A -->|Denied| Z[Stop]
  B --> I[Independent verification and human review]
  I --> G{Rights and reward evidence sufficient}
  G -->|No| N[Retain evidence and abstain]
  G -.->|Yes| T[Eligible learning data]
  T -.-> M[Active learning or Bayesian design]
  M -.-> K[Bandits or constrained RL]
  K -.-> U[Candidate policy update]
  U -.-> I
```

A Digital Twin prediction can motivate a test. Only measured outcomes within a declared boundary can support a physical claim. Any learned candidate returns to review and needs new authorization before a controlled intervention.

## Scientific execution

```mermaid
flowchart LR
  T[Task] --> M[Model] --> R[Runtime]
  R --> P[Prefill] --> D[Decode]
  P --> K[Kernel events]
  D --> K
  K -.-> B[Memory movement]
  R --> S[Meter window]
  S --> E[Energy eligibility]
  D --> Q[Output and service quality]
  E --> V[Verification]
  Q --> V
  B -.-> V
  V -.-> F[Scoped finding]
```

A task fixes inputs and deadlines. A request log preserves failures. A device trace may span several requests, and several streams may serve one phase. The [kernel reader](kernel.md) computes elapsed interval unions. It cannot recover phase ownership from names. TTFT includes queueing and dispatch. It cannot substitute for a synchronized prefill boundary. Logical KV size alone cannot identify memory traffic. Measure transfers and cache counters separately where supported.

The [traffic verifier](traffic.md) recomputes qualified counts and eligible window ratios. Calibration, attribution and independent replication require additional evidence. See the [data path](scientific-data-platform.md) and [research loop](autonomous-research.md).

## Optimization boundary

```mermaid
flowchart LR
  W[Workload] --> E[EnergyEval]
  E -.-> T[Digital Twin]
  T --> D{In domain}
  D -->|No| X[Abstain]
  D -->|Yes| P[EnergyPilot]
  P --> C[Policy candidate] --> S[Shadow comparison]
  S --> H{Human authorization}
  H -->|Granted| A[Controlled experiment] --> V[Verify]
  H -->|Denied| X
  V --> R[Recommendation only]
```

An observed comparison can generate a hypothesis without a prediction. Hold task quality and deadlines fixed. Include failed work and setup in the declared boundary. Report accuracy, latency, reliability, cost and eligible energy separately. A recommendation grants no deployment authority.
