# Platform architecture

[Capability evidence](product-capabilities.md) · [Product roadmap](product-roadmap.md) · [Strategy](product-strategy.md)

The public release candidate contains a benchmark, read-only tools and offline verifiers. The following is a logical architecture. Dotted arrows indicate research interfaces or proposed products. No hosted platform or production controller ships here.

```mermaid
flowchart TD
  L[AI Inference Energy Lab] --> E[EnergyEval]
  L -.-> R[Research Intelligence]
  L -.-> P[EnergyPilot]
  E --> A[Execution and measurement]
  A --> H[GPU and CPU]
  A --> M[Memory and IO]
  A --> T[Models and tasks]
  H --> B[Evidence bundle]
  M --> B
  T --> B
  B --> V[Independent replay]
  V -.-> G[Evidence Graph]
  G -.-> F[Research Findings Registry]
  F -.-> D[Scientific Data Platform]
  D -.-> W[Digital Twin]
  W -.-> P
  F -.-> R
  R -.-> E
```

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
