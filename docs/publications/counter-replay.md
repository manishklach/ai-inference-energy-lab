# From native GPU counters to an auditable energy result

Can a reviewer recover the energy estimate and decide what it measures? This worked example uses synthetic readings. Its purpose is to find errors that survive a superficially reasonable watts-times-seconds calculation. For experimental window selection, see the [meter characterization article](board-energy.md).

## Replay one synthetic window

A board reports cumulative energy of 10,000 mJ at time 0 and 10,380 mJ at time 0.004 s. Assume these reads bracket the declared workload and share the power sampler clock. Suppose observations of board power are 60 W at 0 s, 120 W at 0.001 s, and 80 W at 0.004 s. The directly observed counter difference is 0.380 J. The trapezoidal integral is 0.001 × (60 + 120)/2 + 0.003 × (120 + 80)/2 = 0.390 J. The difference relative to counter energy is +2.63%. An unweighted mean times elapsed time gives about 0.347 J because it gives unequal time segments equal weight.

```mermaid
flowchart LR
    A[Raw timestamps and native units] --> B[Validate clock and endpoints]
    B --> C[Counter difference]
    B --> D[Time weighted integral]
    C --> E[Compare within declared domain]
    D --> E
    E --> F[Apply eligibility and uncertainty rules]
```

## What changes the verdict?

| Change to the synthetic fixture | Consequence |
|---|---|
| Last sample ends before the counter window | End coverage is incomplete. A prorated estimate needs an explicit model. |
| Counter resets during the window | End minus start loses its physical interpretation without a validated reset record. |
| Both sources use a shared filtered sensor | Agreement can coexist with common bias. |
| The endpoint delivers zero qualified answers | Energy per qualified answer is undefined. Preserve the energy and failed work separately. |

For an actual device, record native units, electrical domain, device UUID, call-entry and exit times, and the support or error status for every query. Repeated identical values may reflect update cadence. Treating them as independent measurements understates uncertainty. NVML documents device-specific power-query semantics. [NVIDIA device queries](https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html)

## Separate reproducibility from calibration

Freeze the disagreement denominator and rules for missing endpoints before analysis. Repeat independent workload windows, randomize their order and compute uncertainty across those windows. Test acquisition overhead with sparse and dense polling. For a physical-accuracy claim, obtain an independently calibrated reference with a compatible electrical boundary, time base and uncertainty budget. Whole-server AC energy also includes losses and components beyond the GPU. A software reviewer who reproduces the 0.390 J integral has verified arithmetic.

**Open question.** Does extending the window reduce boundary error for bursty workloads as well as for steady work? Compare both on held-out repeated windows and publish the unresolved cases alongside the eligible ones. [Defining useful work](useful-answer.md) · [Verification](verification.md)

