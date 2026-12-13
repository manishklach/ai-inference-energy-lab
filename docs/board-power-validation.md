# BOARD-REF-01 · Can the meter resolve a scheduling decision?

**Proposed and unfunded. No equipment selected.** The [CPU example](traffic.md) verifies arithmetic. This experiment requires a separate physical reference.

Suppose two policies differ by 3% in reported board energy per qualified answer. Passing a 10% internal agreement check cannot establish which policy wins. Keep three verdicts separate.

| Decision | Required evidence | Reason to abstain |
|---|---|---|
| Is the run internally valid? | Frozen inputs, output oracle, deadlines, complete request and meter coverage, device binding and replay | A gate fails or the efficiency denominator is zero |
| How accurate is the reading? | Simultaneous, independently calibrated board input measurements and a documented uncertainty budget | Calibration, alignment or rail coverage is inadequate |
| Can we rank the policies? | Repeated paired comparisons, preserved qualification and uncertainty below the decision margin | The direction or practical size remains unresolved |

## Equipment and access shortlist

Use an exclusive, physically accessible PCIe RTX 3090 host. Confirm the exact card and connector layout. Cover every energized slot rail including 12 V and 3.3 V, plus every auxiliary power feed. A wall meter includes the host. A cable-only meter misses slot draw. Neither alone establishes whole-board energy.

These are vendor specifications and access routes. No purchase, rental or outreach is authorized. First look for a lab that already owns compatible equipment.

| Supplier | Equipment and route | Qualification needed |
|---|---|---|
| **Quarch Technology** | [QTL2312 Power Analysis Module](https://quarch.com/products/power-analysis-module/) and [QTL2983 x16 slot and AUX fixture](https://quarch.com/products/gen5-pcie-x16-pam-fixture-with-aux-power-gpu-ai-analysis/). [Request information](https://quarch.com/contact/) about a demo or loan. | First candidate for simultaneous slot and cable capture. KIT_ATX3 targets triple 8-pin layouts. Confirm rail coverage, trigger support, calibration and sustained [CSV export](https://quarch.com/products/quarch-instrument-server/). |
| **Hardware Busters / Powenetics** | [Powenetics V2 manual](https://hwbusters.com/gpu/powenetics-users-manual/) and [WSN product listing](https://www.wsn.gr/shop/powenetics-powenetics-v2-power-measurements-device/). | Confirm the PCIe expansion card, slot rails, per-channel cadence, timestamps and calibration. Use as a cross-check until qualified. |
| **NVIDIA** | [Power Capture Analysis Tool (PCAT)](https://developer.nvidia.com/nvidia-power-capture-analysis-tool) developer program. Confirm hardware availability separately. | Verify card support, raw external readings and synchronization. Exclude driver-derived fields from the reference and record common vendor provenance. |
| **Yokogawa Test & Measurement** | [WT5000 precision power analyzer](https://tmi.yokogawa.com/solutions/products/power-analyzers/wt5000/) via an equipped measurement lab. | Requires a lab-supplied DC fixture and sufficient simultaneous channels. Include transducers in the calibration scope. |

Obtain the configuration, serials, calibration date, uncertainty by range, burden, skew, trigger latency and trace export rights before selecting a reference. A channel specification cannot establish installed accuracy. Do not extrapolate a PCIe fixture to SXM or OAM boards.

## Controlled comparison

**Question.** Does scheduling change board joules per qualified answer, or does the meter respond differently to idle transitions?

**Predictions.** A real saving should persist in the external integral. Reporting delay can create a temporary power difference and a persistent cumulative gap. A scale error should also appear in steady load. Polling and the fixture itself could perturb performance.

1. Freeze card, software, workload, schedule contrasts, randomization seed, block count, replication unit, accuracy tolerance, smallest useful difference and exclusion rules before scoring. Numerical margins and replication count await instrument characterization. This protocol is not yet authorized for execution.
2. Check offset and gain against traceable steady loads and a known transition. Record native bandwidth and dropped samples. Use common markers before and after each block. Bound clock offset and drift. Recompute energy at both alignment limits without fitting offsets to the scored data.
3. Compare link state and latency before and after fixture insertion. Randomize matched polling-on and polling-off controls with external capture running. Record temperature, clocks, qualification and measurement overhead.
4. Use the [RTX-PUBLIC-02 workload](rtx-public-01.md) with balanced schedule order. Include the entire 18-second window and idle tail. Keep the [four-second diagnostic](rtx-public-03.md) separate. Never extend a scored interval to improve agreement.
5. Integrate simultaneous voltage times current over the same interval for each board input and sum once. Do not add total and component channels. For positive reference energy calculate signed error separately for each estimate as `100 × (E_est − E_ref) / E_ref` percent. Divide gross eligible joules by qualified answers only when at least one qualifies.

## Evidence and stopping rules

Preserve failures, calibration records, raw traces, workload hashes, timestamps and independent replay instructions. Missing rails, clipping, dropped intervals, unbounded skew or missing calibration block accuracy claims. Keep valid service results even if energy is unavailable.

Report bias by operating state, repeatability across blocks and paired differences with uncertainty from calibration, timing and sampling. Account for shared systematic error. Individual samples and requests within one block are not independent repeats.

Require the entire error interval inside the frozen accuracy tolerance for agreement. Only claim energy superiority when the full candidate-minus-baseline interval falls below the negative practical margin with qualification and deadlines preserved. Otherwise abstain. One board supports a placement-specific finding only.

This would let AI labs distinguish quality changes from measurement errors, operators challenge scheduler rankings and accelerator designers characterize telemetry near idle transitions.
