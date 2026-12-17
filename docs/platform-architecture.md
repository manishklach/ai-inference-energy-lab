# Platform architecture

**AI Inference Power & Energy Lab** · [Capability evidence](product-capabilities.md) · [Product roadmap](product-roadmap.md) · [Strategy](product-strategy.md)

[See the four layers](figures/benchmark-energy-stack.svg) and [where they fit in the benchmark lifecycle](../README.md#where-we-fit-in-the-ai-benchmark-ecosystem). The public CPU example uses its own frozen tasks. External benchmark adapters and automated EnergyPilot control remain proposals. For a scheduler comparison, trace one offered request from its scheduled arrival through queueing, the returned tokens and the deadline decision. Then widen the boundary to the entire meter window. A shared interval belongs in the numerator once, even if several requests were active.

| Data path | Working boundary | Missing connection |
|---|---|---|
| Workload → execution → EnergyEval | The CPU fixture produces a task plan, trace and report. The Qwen path needs a compatible NVIDIA environment. | Additional quality oracles require validation against the intended consumer. |
| GPU Observatory → physical context | Read-only native status, clocks, temperature and power where exposed | Establish board identity, clock alignment and overhead before joining an external capture. The metered traffic path uses its own NVML window. |
| Kernel and Memory Intelligence → explanation | Synthetic overlapping intervals and a cache implementation | Require physical counters to distinguish queueing, occupancy, traffic and locality. |
| Failure Intelligence → accounting | Separate synthetic attempt and partial-cost audit | No automatic join with traffic energy. Deduplicate attempts and overlapping boundaries first. |
| Scientific Data Platform → replay | Pinned fixture and trace manifest | A pin cannot establish provenance without a trusted channel. Physical distribution needs rights review. |
| Research Intelligence → optimization | Offline fixture diagnosis | Validate a Digital Twin on independent groups before using predictions. EnergyPilot recommendations require review and a reversible experiment. |

Later workflow diagrams describe proposed integrations, including the Evidence Graph and Research Findings Registry.

| Decision | What must survive review |
|---|---|
| More useful answers per joule | Recompute the [oracle, deadline and full energy denominator](traffic.md) under identical arrivals. Reject unsupported energy even when service passes. |
| Faster, reliable inference | Keep queue time and failure history. [Audit retries](gpu-failure-intelligence.md) before recommending rollout. |
| Better hardware understanding | Inspect [interval overlap](kernel.md), thermal state and actual memory counters. Timing cannot establish cache misses. |
| Evidence-supported optimization | Authorize a controlled intervention separately, preserve negative outcomes and replicate before deployment. |

## Six layers from a request to a decision

~~~mermaid
flowchart TD
  A["1 · Workload and qualification contract"] --> B["2 · Execution and queue events"]
  B --> C["3 · Device, kernel and memory observations"]
  C --> D["4 · Energy window and uncertainty"]
  D --> E["5 · EnergyEval and independent replay"]
  B --> E
  E --> F["6 · Research Intelligence and proposed EnergyPilot advice"]
  G["GPU Observatory"] --> C
  H["Scientific Data · preserved evidence"] --> E
  I["Synthetic cache lab"] -.-> J["Hypotheses for the next controlled test"]
  J -.-> A
  F -.-> J
~~~

Read this as a design map. The public traffic fixture exercises the workload, execution, accounting and replay paths with simulated data. The direct path from execution to evaluation preserves service verdicts when a meter is missing. The Observatory has a separate read-only interface. Hardware event alignment and recommendations still require validation. Dotted lines carry proposed tests only.

The [memory lab](playbook/agents.md#cache-lab) emits `memory-lab/1` with `physical_energy_eligible=false`. Its timing constants and capacity assumptions describe a thought experiment. Keep those records outside physical meter datasets and the traffic verifier. A Digital Twin would additionally require predictive validation against unseen devices and workloads.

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
