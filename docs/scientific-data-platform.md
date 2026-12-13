# Scientific data platform

[Architecture](platform-architecture.md) · [Dataset guides](research-datasets.md) · [Access](dataset-access.md)

```mermaid
flowchart LR
  P[Protocol and rights] --> R[Raw events and failures]
  R --> M[Immutable manifest] --> V[Replay]
  V --> Q{Evidence adequate}
  Q -->|No| I[Retain with limitation]
  Q -->|Yes| F[Scoped finding]
  F --> C[Coverage and grouped splits]
  C --> T{Rights and task eligibility}
  T -->|Yes| D[Reviewed derived view]
  T -->|No| I
```

Keep immutable source bytes, producer, measurement domain, clock, device and workload identity. Distinguish unsupported sensors, missing samples, invalid windows and true zeros. Check integrity against an external pin and authenticate signatures against trusted keys where available. Replaying the same measurement adds no independent host. Split by allocation, prompt family and time before training. Withhold unknown rights and unsupported labels.

```mermaid
flowchart TD
  A[Public synthetic examples] --> B[Public benchmark and audit]
  C[Restricted original evidence] --> D[Private verification]
  D --> E{Rights and owner review}
  E -->|Approved scope only| F[Reviewed release package]
  E -->|Denied or pending| G[Retain privately]
  F --> B
```

Public examples carry no entitlement to private data. Future research or commercial access needs separate terms. Remove credentials, restrict raw prompts, record permitted purposes and review derived disclosures for reidentification risk. Do not infer hidden reasoning or sensor values.
