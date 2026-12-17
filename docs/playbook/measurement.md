# 5 · Scientific measurement and verification

[Playbook](README.md) / Scientific review · [Evidence and definitions](evidence.md)

**Would the claimed improvement survive an independent reader, a different measurement method and a realistic task contract?** Treat those as separate decisions. A valid replay can faithfully reconstruct a failed experiment.

## Specify what can win

Write a contract before opening results. Name the target population, baseline, intervention, primary outcome, quality floor, deadlines from scheduled arrival, allowed retries, missing-data rules, minimum useful effect, uncertainty procedure and stop conditions. Freeze the trial count. Do not tune thresholds on the holdout.

Count an offered task once. It qualifies only when all required outcome, action and service checks pass. Include failed work, retries, waiting and the specified idle tail in gross energy. Reconcile offered IDs against terminal records. Distinguish a documented timeout from a missing trace. If missing outcomes could alter the denominator, abstain.

Test solvability and information sufficiency with people using the same inputs. Include hard negatives, plausible wrong answers, omitted actions and examples exactly at deadlines. Blind independent reviewers to the candidate. Report agreement, false accepts and uncertainty by difficulty on held-out families. Preserve unresolved disagreements. A judge that rewards style, leaked answers or retry volume invites reward hacking. See [evaluation principles](../evaluation-principles.md).

## Draw the boundary first

[Match the claim to the evidence](../research-progress.md#reading-a-measurement). If the only observation is a board counter, leave CPU, network and individual kernel energy unknown.

| Claim | Include | Typical omission |
|---|---|---|
| GPU board | Defined board inputs or a documented board sensor | Host work and remote tools |
| Host system | Defined whole-host input, including installed accelerators | External storage or networking |
| Storage and network | Named external devices and paths with justified attribution | Shared background traffic |
| Facility | Defined upstream supply and relevant infrastructure overhead | Time-varying cooling and shared services |

Do not add a component to a meter that already includes it. For overlapping requests use the gross window once. For disjoint eligible windows report sum of joules divided by sum of qualified outcomes. Preserve zero-success windows in that sum. A zero total denominator is undefined. If a required window is invalid, follow the frozen missing-data rule and withhold the primary claim when coverage is insufficient. Never select only successful intervals.

## Reconstruct two readings

Record units, device identity, native API status, sensor scope, requested cadence, entry and exit timestamps and raw values. Map device, host and external clocks with anchors on both sides. Bound drift and call uncertainty. A read midpoint is an acquisition convention, not necessarily the time the sensor sampled.

For a frozen interval [a, b], use compatible cumulative endpoints converted to joules. Reject unknown resets or wrap. Correct a rollover only with a documented modulus and defensible wrap count. A repeated value may reflect update cadence. It does not prove zero consumption.

For a second estimate, use watts and actual timestamps in seconds. Require increasing times, bracketing samples, declared maximum gaps and valid readings. If linear interpolation is appropriate, interpolate at a and b, include interior points and integrate adjacent intervals only.

- **Counter joules** = (end count − start count) × joules per count, after any valid rollover correction.
- **Sampled joules** = sum of each interval’s duration in seconds multiplied by the mean of its two endpoint powers in watts.
- **Signed discrepancy** = (sampled joules − counter joules) / counter joules. Multiply by 100 for percent. Withhold this ratio when counter joules are zero or invalid.

Averaged power may represent a preceding interval. Test justified timing offsets and integration conventions as sensitivity analyses. Faster polling need not increase sensor bandwidth. Never shift timestamps until agreement improves. Keep post-window guard energy separate. See [board energy](../publications/board-energy.md) and the [scheduled protocol](../rtx-public-01.md).

## Test what can reverse the decision

1. **Observer effects.** Include uninstrumented or endpoint-only controls and repeat unchanged controls. Randomize which arm goes first. Measure latency and energy overhead. Preserve thermal state, actual clocks, competing load and recovery history.
2. **Repeatability.** Match inputs within blocks and rotate order. Compute candidate minus baseline with a declared sign. For a pooled ratio, resample whole independent paired blocks and recompute both ratios together. Report individual pairs and ranges if too few independent blocks justify an interval. Tokens and sensor samples do not create replicates.
3. **Resolution.** Compare the signed change under both methods. Small within-arm discrepancies can still reverse a small between-arm difference. Evaluate clock alignment, integration, tails and instrument uncertainty separately from sampling variation. A shared source of bias can survive perfect agreement.
4. **Decision.** Require quality and service floors first. For a claimed saving, require the supported range of candidate minus baseline to lie below the negative minimum useful effect under the declared decision rule. If energy estimators disagree on the winner, calibration is insufficient for the claim, or an admissible uncertainty range crosses the threshold, report **scientific abstention**. A supported service regression remains a failure.

## External reference

[BOARD-REF-01](../board-power-validation.md) proposes simultaneous voltage and current acquisition on every board supply path, including slot and auxiliary inputs. Integrate the sum of instantaneous rail powers on an aligned clock. Characterize gain, offset, bandwidth, burden, skew, dropped samples and correlated uncertainty. A wall meter cannot isolate a board by itself.

**Independent physical calibration remains prospective.** The [synthetic demo](../../README.md#board-ref-01-synthetic-board-power-demo) exercises disagreement and uncertainty using generated inputs. Its reference is simulated. No equipment accuracy follows from passing that test.

## Review checklist

- Preserve immutable inputs, source and runtime versions, device identity, raw failures, measurement boundary and evaluator version.
- Check file membership and hashes against a trusted manifest. If signed, verify the signature against an independently trusted key. A hash bundled with editable data cannot establish origin.
- In a clean environment, reconstruct request accounting, qualification, timestamps, energy and the decision. Reject altered and missing evidence. Run the [CPU demonstration](../../README.md#run-the-cpu-benchmark) for a working example.
- Report the result of replay separately from physical replication, external calibration and transfer to another host. Record which evidence is unavailable to the reviewer.

**Open question.** What is the smallest effect this setup can resolve across operating states? Use repeated unchanged controls and a characterized reference before claiming a smaller improvement.

[Return to the evidence index](evidence.md)
