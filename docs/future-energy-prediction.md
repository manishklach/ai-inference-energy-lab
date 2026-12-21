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
```

## Visual research map

The following diagrams show **proposed experiments and evaluation logic**, not observed GPU performance. They intentionally use the reader's GitHub theme rather than imposing a dark or light palette.

### Where energy enters the inference lifecycle

```mermaid
flowchart LR
    A["Arrival and queue"] --> B["Prefill"]
    B --> C["Decode"]
    C --> D["Completion"]
    D --> E["Recovery and idle tail"]
    M["Gross board energy boundary"] -. "includes" .-> A
    M -. "includes" .-> B
    M -. "includes" .-> C
    M -. "includes" .-> D
    M -. "includes" .-> E
    Q["Correctness and deadlines"] --> R{"Qualified answer?"}
    D --> Q
    R --> S["Whole-workload J / qualified answer"]
    M --> S
```

The meter may not resolve each short phase separately. Phase attribution is a research question; gross energy accounting must remain consistent across candidate and control.

### How we would evaluate a learned predictor

```mermaid
flowchart LR
    A["Private physical sessions"] --> B{"Measurement valid?"}
    B -- "No" --> C["Quarantine for diagnostics"]
    B -- "Yes" --> D["Group by session and device"]
    D --> E["Training groups"]
    D --> F["Held-out groups"]
    E --> G["Simple rule or statistical baseline"]
    E --> H["Small learned predictor"]
    G --> I["Compare error, calibration and overhead"]
    H --> I
    F --> I
    I --> J{"Better on unseen conditions?"}
    J -- "No" --> K["Retain simpler baseline"]
    J -- "Yes" --> L["Controlled physical policy test"]
    L --> M{"Quality, deadlines and energy pass?"}
    M -- "No" --> K
    M -- "Yes" --> N["Candidate for further validation"]
```

The grouping is essential: splitting near-identical requests from one physical session between training and evaluation could overstate generalization.

### A hypothetical decision is not a saving

```mermaid
flowchart TD
    A["Candidate predicts lower energy"] --> B{"Prediction uncertainty acceptable?"}
    B -- "No" --> Z["Keep existing policy"]
    B -- "Yes" --> C{"Predicted quality and deadlines safe?"}
    C -- "No" --> Z
    C -- "Yes" --> D["Run matched physical control"]
    D --> E{"Valid meter and complete workload?"}
    E -- "No" --> F["Withhold energy claim"]
    E -- "Yes" --> G{"Measured benefit exceeds control variation?"}
    G -- "No" --> F
    G -- "Yes" --> H["Reproduce independently before deployment"]
```

No numerical improvement is implied by these paths.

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
