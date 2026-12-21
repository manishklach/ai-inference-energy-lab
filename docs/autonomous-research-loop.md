# Research direction: an evidence-driven autonomous experimentation loop

> **Status: planned and being explored.** This page describes the research workflow we intend to evaluate. It does not claim an autonomous system is deployed, that it learns by updating model weights, or that any energy savings have been demonstrated.

## The idea in one picture

Instead of manually selecting every next experiment, we are exploring a bounded research workflow that can **propose, test, verify, and revise hypotheses** about inference energy. Humans retain control of spending, publication, and consequential decisions.

```mermaid
flowchart TD
    O["Research objective<br/>More correct, on-time work per joule"] --> P["Plan a testable hypothesis"]
    P --> D["Design a controlled experiment"]
    D --> G{"Safety, budget and evidence gates"}
    G -- "Not permitted" --> H["Pause and request review"]
    G -- "Permitted" --> E["Run bounded experiment"]
    E --> M["Record observations and provenance"]
    M --> V{"Independent evidence check"}
    V -- "Incomplete or invalid" --> N["Record negative / uncertain finding"]
    V -- "Qualified" --> L["Update what we know"]
    N --> L
    L --> R["Prioritize next useful question"]
    R --> P
    H --> S["Human decides whether to resume"]
```

This is **an experimental feedback loop**, not reinforcement learning of the agent's underlying model. Its progress comes from durable evidence and better decisions about what to investigate next.

## Why explore this?

GPU energy research involves many interdependent questions: what the meter actually measures, how power states recover, whether instrumentation changes behavior, and how scheduling or runtime changes affect both energy and answer quality. Each result can change which experiment is most informative next.

A persistent loop could help us:

- **Preserve context:** record the purpose, conditions, observations, uncertainty, and next action after every execution, including failures.
- **Improve research continuity:** let a new research session resume from verified records instead of relying on chat history.
- **Spend experiments carefully:** prioritize information gained per authorized GPU-hour, including the option to stop early.
- **Make negative results useful:** retain failed and inconclusive hypotheses instead of silently discarding them.
- **Keep humans in control:** support pause/stop controls, bounded resource use, and explicit review for consequential actions.

## What gets preserved?

```mermaid
flowchart LR
    A["Experiment intent"] --> B["Frozen configuration and provenance"]
    B --> C["Measurements and quality checks"]
    C --> D["Independent verification"]
    D --> E["Finding and uncertainty"]
    E --> F["Next research question"]
    F -. "Restored in a future session" .-> A
```

The intended record spans power and energy observations, latency and correctness, operating conditions, missing data, and execution status **where instrumentation permits**. Missing or invalid observations must remain visible; they must not be inferred or fabricated. Measurements should not perturb the workload they are meant to evaluate.

## Research progress and next expectations

| Stage | Public status | What would demonstrate progress? |
|---|---|---|
| Scientific measurement and replay | Existing research direction | Reliable, independently checkable evidence and explicit rejection of invalid measurements |
| Persistent experiment context | Proposed workflow | A new session reconstructs an interrupted or completed experiment from durable records |
| Autonomous hypothesis selection | Planned evaluation | The workflow selects useful follow-up tests and explains the evidence behind the choice |
| Safe bounded execution | Planned evaluation | Budget, pause/stop, resource cleanup, and approval boundaries are demonstrated |
| Energy optimization | Long-term research goal | A controlled, repeatable reduction in joules per qualified answer without quality or latency harm |

These stages are **goals and evaluation criteria**, not a statement that every capability has already been implemented or validated.

## How we would judge success

Success is not the number of experiments or commits. We would ask whether the workflow preserves scientific context, catches invalid measurements, makes its next-step reasoning auditable, and uses limited experimental resources to reduce meaningful uncertainty.

Ultimately, it should help researchers find reproducible physical energy improvements while preserving correctness, deadlines, and the impact on other requests.

## Research boundaries

The public description intentionally omits private datasets, raw telemetry, internal execution details, exact budget allocations, experimental results, and unpublished optimization techniques. The autonomous workflow does not authorize unrestricted cloud spending or self-modifying verification rules. Human oversight remains essential.

Related: [Research roadmap](research-roadmap.md), [Vision](vision.md), [Measurement qualification](research-progress.md), and [Future energy prediction research](research-roadmap.md#research-vision-learning-to-predict-inference-energy).
