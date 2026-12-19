# EnergyEval Measurement and Verification Specification v1.0 — Draft

Public proposal, independent of the package version. The only executable profile here is **ev-open/1**, a synthetic, open-loop, one-answer profile. [Kit and crosswalk](README.md) · [Formal limits](MODEL.md). No certification or hardware validation is implied.

## Normative core

MUST is required for the stated claim. SHOULD is recommended with deviations disclosed. MAY is optional. Requirements apply prospectively. A record can be well formed and still describe failed service.

### EV-ID

Before collecting evidence a producer MUST freeze the ordered roster of logical inputs, task and oracle version, scheduled arrivals, clock and origin rule, deadlines, drain horizon, scope, meter and units. A comparison MUST name the configurations tested. Only configuration and observed execution may differ between arms under this profile. Local zero is the window start. Recording offsets may differ. Compare the full decoded contract including array order. Preserve a trusted copy outside the submitted run. This verifier checks agreement between records and supplied pins. Advance registration requires external evidence.

### EV-CONSERVE

A complete window MUST give exactly one terminal row for every offered ID, no others. Identity is scoped to a window. A partial record MUST retain observed rows, report the difference as unobserved and withhold the aggregate. Missing is neither canceled nor unserved. Attempts MUST remain separate from logical outcomes. A richer task profile would require an attempt ledger and unique verified task IDs. This profile forbids retries, tool calls, partial outputs and post-admission cancellation.

### EV-TIME

Use one monotonic integer millisecond timeline per window. For a returned answer require

~~~text
0 ≤ scheduled due ≤ admit ≤ dispatch ≤ first visible token ≤ end ≤ horizon
TTFT = first − due       completion latency = end − due
~~~

Admission is scheduler acceptance. Dispatch starts service. First is the first answer token available to the caller. End is delivery of the complete answer including termination. The toy oracle assumes a complete single integer was delivered. Unserved means no admission by refusal or expiry. Canceled means explicit withdrawal before admission. Both MUST report a terminal time between due and horizon inclusive. Drain through the fixed horizon, retaining late returns. Never truncate an overrun to fit. Overrun events are unsupported. In a closed loop the previous completion can determine the next due time. A closed-loop record MUST NOT substitute for this open-loop contract.

### EV-QUAL

For a returned row let C be exact integer equality with input + 1, T be TTFT ≤ ttft AND completion latency ≤ deadline. Count qualified Q as the sum of C AND T, with both false for other terminal statuses. Correct but late increments only correct. Wrong but timely increments only timely. Neither qualifies. Service here requires **every offered answer** to pass both conditions. One observed failure gives FAIL, else incomplete gives UNKNOWN, else PASS. There is no percentile exemption. For descriptive percentiles use nearest rank, sorted item ceil(p n) for 0 < p ≤ 1. P50 of [2,8] is 2, midpoint median is 5.

### EV-ENERGY

Use exactly one gross simulation domain. Interval deltas MUST partition [0,horizon) in supplied order, with adjacent boundaries, positive duration and nonnegative integer mJ. The last event may lie at the endpoint. Gross G = sum of all deltas, including failed work and idle tail. Never add nested charges, subtract idle, bridge gaps or prorate unresolved boundaries. A null meter means missing or unresolved and withholds energy while preserving service. Malformed evidence invalidates the submission. Exact simulated zero is allowed. There is no sampling or modeled meter error in this arithmetic.

A physical extension MUST declare scope, synchronization and alignment error, resolution, uncertainty, wrap limit and reset detection, bracketing, interpolation and gap limits before admitting data. Unresolved deltas including apparent sensor zero MUST be withheld. Raw counters, wraps, resets, nested totals and sampled power are outside ev-open/1. See the separate [traffic screen](../docs/traffic.md) and [external reference proposal](../docs/board-power-validation.md).

### EV-POOL

Within a complete, eligible single window, JQA = G / (1000 Q) J per qualified answer when Q > 0. A pool MUST use identical contracts and configuration on a declared common epoch. Each offset places a window at [offset, offset + horizon). Sort for overlap checks only. Touching endpoints are legal. Sum gross and Q separately, including energy of zero-qualified windows. A zero total Q leaves JQA undefined. A partial trace or missing mandatory energy withholds the pool. JQT would use unique verified tasks, including all boundary-covered failures, repairs and retries once. Never mix answer and task units. JQT is outside this profile.

### EV-COMPARE

Single audits MUST leave comparison unassessed. For a pair require identical contracts, complete evidence, eligible energy and both service targets passing before considering a comparative claim. Report both arm scores even when the pair fails these gates. An arithmetic ranking can diagnose a service failure. MATCHED is a structural screen only. A relative saving additionally requires a positive baseline and appropriate controls, replication and uncertainty. Internal consistency cannot establish physical accuracy.

### EV-PROVENANCE

A verifier MUST consume an external expected lowercase SHA-256 over exact bytes, report observed and expected values, verifier and supported profile on success, and reject mismatches before semantic scoring. A pin is only as trustworthy as its separate source. It establishes byte agreement, never authorship, collection truth, physical execution or calibration. Preserve rejected inputs with access controls appropriate to their source. Consumers SHOULD retain the verifier revision, rule version, limitations and original verdict with each report.

## Normative wire dictionary

[Input schema](input.schema.json) · [Output schema](output.schema.json) · [Canonical boundary](cases/boundary.json) · [Case IDs and exact decisions](expected.json). Schema describes structure. Semantic and lexical rules also apply.

UTF-8 JSON without BOM, at most 1,048,576 bytes, unique keys at all depths, closed objects. Numbers MUST be unsigned decimal integers 0 through 1,000,000,000 without exponents, fractions or signs. Boolean is never numeric. IDs and configuration names use 1–32 ASCII letters, digits, underscore or hyphen, case sensitive. Object order and whitespace have no semantic significance but affect the pin. No URL, code or file reference is interpreted.

| Object | Required members and limits |
|---|---|
| Envelope | profile = ev-open/1, op = single / compare / pool, windows array of 1 / 2 / 2–32 respectively |
| Window | config, offset in ms, contract, rows (0 through roster length in any order), energy. Optional summary only |
| Contract | clock = origin-ms, task = plus-one/1, scope = simulation, meter = interval-mJ/1, ttft ≤ deadline ≤ horizon in ms, horizon positive, roster of 1–1024 |
| Roster item | id, due in ms strictly before horizon, input below 1,000,000,000 |
| Terminal | id, status and end in ms. Only returned MUST also supply admit, dispatch, first in ms and answer. Other statuses are unserved and canceled |
| Energy | null or 1–1024 intervals with start, stop in ms and mj. Per-window sum ≤ 1,000,000,000 |
| Summary | qualified and gross_mj, both required integers matching recomputation. Omit if meter unavailable |

No other input admits null. On success the windows array follows input order. Offered is roster size. In this restricted profile admitted and dispatched both equal returned. Report correct, timely, qualified, unserved, canceled, unobserved, trace COMPLETE or PARTIAL, service, energy ELIGIBLE or MISSING, gross_mj (null if missing) and jqa. JQA is a reduced [numerator, denominator] in J per answer, with zero [0,1]. Null reasons in precedence order are PARTIAL, MISSING, ZERO (no qualified answers). Otherwise reason is OK. Pool sums may reach 32 billion mJ. Use wide intermediates.

Single decision is UNASSESSED. For multiple windows check MISMATCH first (different contracts), then pool configuration and overlap errors, then INCOMPLETE for missing coverage or trace. Compare returns MATCHED or SERVICE per EV-COMPARE. Only POOLED includes a non-null pool with summed counts, energy, ratio and reason. All decisions are audit outcomes, never deployment approvals.

Reject the first detected violation. PIN alone gives integrity FAIL. A matching digest gives MATCH even on semantic rejection. KEY means duplicate member, PROFILE unsupported version, CONTRACT frozen constants or pool configuration, ROSTER invalid identity or too many rows, TIME invalid chronology or time bounds, COVERAGE invalid interval partition or sum, OVERLAP repeated pool time, SUMMARY false claim, FORMAT other lexical/type/shape failures. SIZE exceeds reader bound. The CLI refuses oversized files before hashing. For multiple simultaneous semantic defects diagnostic order may vary outside the kit. Never issue ratios for rejected evidence.
