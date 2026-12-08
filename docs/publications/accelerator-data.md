# Designing inference datasets that accelerator teams can use

What dataset lets a designer ask whether more KV capacity or a faster memory path would help? A leaderboard row records an outcome. Testing a hardware hypothesis also requires workload shape, measurement scope, software state and a reason to believe the comparison isolates the proposed change.

## Design the unit of observation

Use one row per independently acquired measurement window, with subordinate tables for requests, telemetry and events. Record how those tables join. Preserve clock domain and time units at the column level. An energy value covering a batch belongs to that batch; copying the value to every participating token would multiply measured energy in a downstream aggregation.

| Window-level field group | Example contents | Question it enables |
|---|---|---|
| Work delivered | Input/output length distributions, concurrency, arrivals, finishes | Did useful work change? |
| Platform state | Device family, memory capacity, software revision, clocks, thermal range | Could runtime or operating state explain the difference? |
| Measurement | Energy domain, units, sensor API, first/last readings, coverage flags | Can this label be reproduced and compared? |
| Intervention | Pair ID, control arm, treatment, randomized order | Is a within-block difference meaningful? |
| Provenance | Schema version, immutable source digest, verifier version | Can an updated parser reproduce the original decision? |

For every derived label record its definition and dependencies. A board counter difference is a measured window quantity. Marginal decode energy from two window means is an estimate. “Energy on a hypothetical accelerator” is a prediction requiring a model. Keeping these distinctions in the schema prevents simulated outputs from becoming accidental ground truth.

## Test transfer before using predictions for design

A practical baseline predicts gross window joules from workload dimensions and measured elapsed time. Compare it with a model that uses only features available *before* execution if the intended use is scheduling or architecture exploration. Achieved throughput or post-run average power can leak the target into such a predictor. Keep repeated prompts, paired arms and adjacent samples from one session in the same split. Test held-out sessions, then held-out workload families. A held-out accelerator family is a separate, more demanding evaluation.

When a model attributes a change to memory bandwidth, inspect whether bandwidth varies independently of software version or model size in the training set. If each platform appears with a different model, cross-platform correlation cannot identify a bandwidth effect. A matched intervention or a validated simulator can supply evidence the observational dataset lacks. Datasheets provide a public framework for documenting collection, provenance, use and limits. [Gebru et al., *Datasheets for Datasets*](https://arxiv.org/abs/1803.09010)

**Open question.** Which measurement would most reduce uncertainty on an unseen workload: another repetition, a new arrival pattern, or a matched change in memory pressure? Compare their effect on held-out prediction intervals before expanding collection. [Related: independent verification](verification.md)
