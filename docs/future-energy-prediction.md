# Research vision: learning to predict inference energy

**Proposed future experiment — not an implemented or validated model.**

## Research concept at a glance

The diagram is **conceptual**. It does not represent a trained model, deployed controller, or validated energy savings.

```mermaid
flowchart TD
    A["Private inference measurements<br/>qualified evidence only"] --> B["Evidence and quality gates"]
    B --> C["Compact predictive model<br/>future research"]
    C --> D["Energy forecast"]
    C --> E["Latency and throughput forecast"]
    C --> F["Power and workload behavior"]
    D --> G["Candidate policy evaluation"]
    E --> G
    F --> G
    G --> H{"Quality, deadlines,<br/>uncertainty acceptable?"}
    H -- "No" --> I["Abstain: retain baseline policy"]
    H -- "Yes" --> J["Controlled physical comparison"]
    J --> K{"Independently verified<br/>J per qualified answer?"}
    K -- "No" --> I
    K -- "Yes" --> L["Candidate for future deployment review"]
    classDef evidence fill:#142b3b,stroke:#38bdf8,color:#e0f2fe
    classDef model fill:#292247,stroke:#a78bfa,color:#f5f3ff
    classDef gate fill:#3b2b18,stroke:#fbbf24,color:#fff7ed
    classDef safe fill:#17362d,stroke:#34d399,color:#ecfdf5
    class A,B evidence
    class C,D,E,F,G model
    class H,K gate
    class I,J,L safe
```

## Why this matters

Today's AI serving systems make decisions about workload placement, batching, runtime settings and hardware operation under latency, throughput and power constraints. Our long-term research question is whether a **small, specialized predictive model** can help estimate the energy and performance consequences of those decisions *before* they are made.

The aim is **more correct, timely AI work per joule**, not simply fewer watts or faster tokens. A recommendation that saves board energy but makes requests miss deadlines, reduces answer quality, or shifts cost to neighboring requests is not a demonstrated improvement.

## Proposed research direction

We plan to explore training a compact model on **privately collected and scientifically qualified inference measurements**. The underlying datasets, raw traces, data collection details, training configuration, model architecture and parameter count are not being published here.

At a high level, the study would ask whether workload and hardware observations can help forecast:

- **Energy:** gross joules per inference request or workload, and ultimately per qualified answer.
- **Performance:** service duration, throughput and latency under different operating conditions.
- **Power behavior:** broad changes in GPU power and utilization across inference phases.
- **Operational risk:** when a proposed policy might miss deadlines, harm concurrent requests or behave outside its observed domain.

A later phase could investigate separate prefill, decode and idle/transition behavior **if measurement resolution supports that distinction**. We do not assume that coarse board telemetry can precisely label every short phase.

## A staged experiment, not a product claim

1. **Qualify evidence first.** Separate trustworthy physical energy labels from incomplete, inconsistent or synthetic observations. Synthetic records can test software but do not establish real-world energy savings.
2. **Establish simple baselines.** Compare straightforward rules and statistical predictors against a small learned model; a complex model must justify its added cost.
3. **Evaluate on unseen conditions.** Hold out independent sessions, workloads and, when available, hardware configurations. Do not split near-duplicate requests from the same run across training and evaluation.
4. **Measure prediction overhead.** Account for the model's own compute, energy, latency and integration cost.
5. **Test decisions, not just predictions.** Compare candidate operating policies against unchanged controls under the same quality, deadline and whole-workload energy rules.
6. **Abstain when uncertain.** Preserve a safe baseline policy when input conditions are unfamiliar or evidence is insufficient.

Potential future applications include recommending measurement-informed scheduling, batching, and supported power-management configurations. Such use would require separate physical validation and reversible controls. This project **does not currently claim an autonomous learned GPU controller**.

## What would count as progress?

A useful result would show predictive improvement over simple baselines on genuinely held-out data, calibrated uncertainty, and a physically validated reduction in **joules per qualified answer** without unacceptable quality or latency regressions. A failed or inconclusive experiment is informative too.

The project is currently prioritizing measurement reliability and controlled physical optimization research. **Model training is a future investigation, not a current EP18 dependency or announced release.**

## Public and private boundary

We will share the research questions, evaluation principles, and verified public findings when ready. Proprietary measurement datasets, raw device records, private workloads, exact training recipes and unpublished optimization methods remain private. No training dataset size, parameter count, expected savings percentage, deployment date or cross-device performance ranking is asserted here.

Related work: [Vision and phased roadmap](vision.md), [Research roadmap](research-roadmap.md), [Measurement qualification](measurement-qualification-and-cross-vendor.md), and [Public claim ledger](research-progress.md#public-claim-ledger).
