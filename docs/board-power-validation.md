# BOARD-REF-01 · Independent Physical Validation of AI Inference Energy

**Proposed, unfunded and uncalibrated.** Can an external instrument resolve a scheduling improvement that two onboard signals cannot reliably distinguish? A sponsor would fund a traceable measurement chain, an auditable comparison and a publishable method even if no configuration wins.

[Run the demonstration](#synthetic-demonstration) · [Apparatus](#measurement-architecture) · [Decision rule](#decision-rule) · [Funding options](#funding-options)

## Three separate questions

| Question | Evidence | Why withhold a claim? |
|---|---|---|
| Is the record internally valid? | Frozen work, correct outputs, service deadlines, continuous metering, device binding and replay | Missing attempts, failed coverage, zero denominator or failed meter gate |
| How accurate is each signal? | Simultaneous, traceable external measurements at every board input and uncertainty on each difference | Unknown rails, poor alignment or excessive error |
| Can the signal support a decision? | Repeated, balanced comparisons and a practical benefit larger than uncertainty | Even two internally consistent estimates can disagree about which policy wins |

A real saving should survive external integration. A gain error should appear under steady load. A delayed sensor should show state-dependent residuals around transitions. An intrusive fixture or poller may change the workload itself. The experiment tests these alternatives separately. The [public evidence ledger](research-progress.md#public-claim-ledger) sets the disclosure boundary.

## Check the four-second example

This pencil check uses [guide page 10](GPU-Board-Power-Measurement-Guide-Revised.pdf#page=10). It is separate from the 18-second software demonstration below. All values are synthetic.

![Five power readings form four trapezoids of 180, 310, 300 and 170 joules.](figures/board-integral.svg)

Sum the two slot rails and both auxiliary feeds at each timestamp. For point samples with linear interpolation, multiply each adjacent pair's mean power by its elapsed time. The first interval contributes (60 + 300) / 2 W × 1 s = 180 J.

The sum is **960 J**, or **240 W** on average. The device counter moves from 2,000,000 to 2,912,000 mJ, a gain of 912 J. Relative to the rail integral, the discrepancy is (912 − 960) / 960 = **−5%**. The guide supplies 936 J as a separate illustrative sampled-power integral. That estimate is 2.5% below the rail integral. It cannot be derived from the five external readings.

For a real comparison, use actual timestamps, document the voltage sense points and distinguish interval averages from point samples. Preserve gaps and rejected windows. A counter and a sampled field may share a sensor. With no external measurements on the same rig, report device telemetry and leave the external comparison open.

## Count the whole lifecycle

![Two hypothetical settings. A spends 1,260 J on 18 qualified answers. B uses 120 J less for service, but spends 1,340 J overall on 17 qualified answers.](figures/board-lifecycle.svg)

In [the guide’s second example](GPU-Board-Power-Measurement-Guide-Revised.pdf#page=13), B spends 180 J on preparation and 20 J more on idle and recovery. Its service saving of 120 J leaves an **80 J increase** over the complete run. One fewer answer qualifies, so the cost per qualified answer rises from 70.00 to 78.82 J. Keep the same workload, scoring rule and nonoverlapping phase boundaries for both settings.

Replay both examples offline from the repository root with a C11 compiler. The [standalone program](../examples/board_guide.c) uses only the guide's synthetic inputs, including the supplied qualification counts.

~~~sh
cc -std=c11 -Wall -Wextra -pedantic examples/board_guide.c -o board_guide
./board_guide
~~~

Use the [wiring card](RTX-3090-Wiring-Field-Card.pdf) to identify the inputs and the [blank bench record](RTX-3090-Bench-Record.pdf) to document each window. Store completed forms outside the checkout. Review identifiers and trace references before sharing.

## Synthetic demonstration

**Synthetic demonstration — not a completed physical calibration.** From the repository root with Python 3.10+ in a virtual environment, use a new export filename.

~~~sh
python -m pip install .
python -I tools/board_reference.py --export synthetic-board.json
python -m unittest discover -s tests -p test_board_reference.py
~~~

The [generator and analysis](../tools/board_reference.py) model nine qualified answers per 18 s window, with even (A) and burst (B) labels. The counts are supplied controls. No model runs. Inspect the JSON for five simultaneous voltage/current pairs at each tick, alignment markers, meter endpoints in mJ, sampled mW, matched windows and signed errors. It contains no vendor data. The example runs at a deliberately coarse 100 ms cadence, with 1 ms marker residual tolerance. It accepts only generated fixtures through its CLI and assumes qualification. The [tests](../tests/test_board_reference.py) check analytical integrals, both directions of disagreement, a large improvement and invalid records.

The simulated device clock advances 101 ticks per 100 ms. Outer markers 5000 and 23180 map to 0 and 18 s. The midpoint checks alignment. A triangular ripple has zero signed area over the window. In the first pair A averages 100 W, giving 1,800 J or 200 J per qualified answer. B averages 97 W externally, 94 W by counter and 101 W by sampled power. The onboard difference is 7/94 or 7.45%, within the 10% internal gate.

Across the twelve constructed pairs, median changes are **−1.90% external, −4.74% counter and +1.90% sampled**. The example bounds each external integral by 1% plus 0.30 J for two 1 ms edges at 150 W. The widened interval is approximately [−4.78%, +1.08%]. **IMPROVEMENT_NOT_ESTABLISHED**. These chosen bounds illustrate the calculation only. Synthetic pairs cannot validate the statistical assumptions or characterize hardware. The [existing meter checker](../energybench/verify.py) handles the two GPU paths. Real acquisition also needs the physical gates below.

## Instrument comparison

Manufacturer material reviewed 14 December 2026. **Start by qualifying NVIDIA PCAT in a shared lab** because its riser targets graphics cards directly. If any rail, export or timing requirement cannot be documented, use a lab-qualified multi-channel system such as WT5000, or stop. No instrument is selected for procurement.

| Requirement | NVIDIA PCAT · worked example | Yokogawa WT5000 · laboratory alternative |
|---|---|---|
| Principle and boundary | NVIDIA describes a PCIe riser, measurement module and analyzer for direct board power. Require separate proof of slot and every auxiliary channel. Exclude driver-derived fields. | Modular power analyzer with up to seven power elements. Requires a separately qualified slot and auxiliary fixture, with a simultaneous voltage/current pair per path. |
| Electrical ranges | Public overview does not establish per-channel DC ranges, peak ratings or burden. Request revision-specific limits. | 760901 selectable direct input ranges span 1.5–1000 V and 0.5–30 A. These are ranges, not minimum detectable levels or a safe fixture rating. Check DC accuracy restrictions above 20 A, peak headroom and low-current resolution. |
| Sampling and integration | Require native cadence, averaging, simultaneous V/I or validated power products, channel skew, timebase and gap flags. Confirm before admitting integrated joules. | 18-bit, 10 MS/s internal conversion. Optional /DS waveform streaming up to 2 MS/s. Verify sustained rate with all channels and filters active. Cross-check instrument energy against exported products. |
| Accuracy and calibration | Marketing resolution or accuracy language cannot bound the installed chain. Require traceable per-range gain, offset, skew and drift data or independently characterize them. | Brochure headline DC power accuracy is 0.02% of reading plus 0.05% of range. Apply the exact element, range, temperature and frequency conditions. Include external sensor and fixture errors. |
| Software and export | Developer page lists Windows 10 and driver 457.30. Confirm current software, separate acquisition PC support with a Linux workload host, module interface, raw rail timestamps, export format and reuse rights. | USB/Ethernet PC communication and optional waveform export. Confirm workstation OS, firmware, licenses, sustained recording and loss detection. Test event capture in streaming mode. |
| Clock and trigger | Hardware trigger, latency and timestamp semantics unresolved. Require observable common events. | External clock and waveform trigger facilities exist. A display trigger alone does not prove exported time alignment. Measure latency and skew. |
| Access and safety | Program application and license, hardware supply unconfirmed. Require approved riser, module and rated auxiliary accessories for the exact card. | Request equipped lab time or a configured rental quote including input modules, transducers if needed, isolation, protective fixtures and calibration. Neither system is a plug-in guarantee for the chosen board. |

Manufacturer references include [NVIDIA reviewer toolkit](https://www.nvidia.com/en-us/geforce/news/nvidia-reviewer-toolkit/), [PCAT program](https://developer.nvidia.com/nvidia-power-capture-analysis-tool), [WT5000 product](https://tmi.yokogawa.com/solutions/products/power-analyzers/wt5000/), [manufacturer bulletin, pp. 4, 6, 10 and accuracy tables](https://web-material3.yokogawa.com/BUWT5000-01EN.pdf), [instrument connections](https://cdn.tmi.yokogawa.com/1/7115/files/IMWT5000-03EN.pdf) and [/DS acquisition example](https://cdn.tmi.yokogawa.com/1/7245/files/wt_sample_E_02.pdf).

### Equipment and access shortlist

Retain [Quarch QTL2312](https://quarch.com/products/power-analysis-module/) with its [slot and AUX fixture](https://quarch.com/products/gen5-pcie-x16-pam-fixture-with-aux-power-gpu-ai-analysis/) and [Powenetics V2](https://hwbusters.com/gpu/powenetics-users-manual/) as alternatives subject to the same acceptance tests. See also the [Quarch capture software](https://quarch.com/products/quarch-instrument-server/), [Quarch access route](https://quarch.com/contact/) and [Powenetics listing](https://www.wsn.gr/shop/powenetics-powenetics-v2-power-measurements-device/). No price, stock, loan or compatibility is assumed. Future HBM systems need a new power-tree map. SXM/OAM baseboards may share supplies with other accelerators. Require OEM-approved access and isolation or report only the larger measured domain.

## Measurement architecture

Target the **GeForce RTX 3090 Founders Edition**, subject to inspection of the actual board revision. [NVIDIA's specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3090-3090ti/) identify two 8-pin feeds via a 12-pin adapter. Other cards may differ. The figure defines functional channels, not physical installation instructions.

~~~mermaid
flowchart LR
  PSU[Power supply] --> MB[Host motherboard]
  MB --> Slot[PCIe slot]
  Slot --> S["Slot fixture: 12 V, 3.3 V, standby if energized"]
  PSU --> X["Auxiliary A sensor"]
  PSU --> Y["Auxiliary B sensor"]
  X --> D[Approved adapter]
  Y --> D
  D --> GPU[RTX 3090 board]
  S --> GPU
  S -. data .-> M[External instrument]
  X -. data .-> M
  Y -. data .-> M
  M --> PC[Acquisition computer]
  R[Inference runtime] --> GPU
  R --> T[Monotonic events and sync markers]
  T -. common markers .-> PC
  GPU --> N[GPU counter and sampled power]
  N --> H[Timestamped host log]
  T --> H
  H --> V[Independent verifier]
  PC --> V
  R --> V
~~~

**Any energized path missing or counted twice makes the board result incomplete.** Verify standby status rather than assigning zero. Target the card-side input plane. Upstream measurements can include adapter and fixture dissipation. Require card-side sensing or separately validated loss corrections with bounds. Otherwise report only upstream input and abstain on board accuracy. A wall meter includes the host. Cable-only sensing misses the slot. Qualified laboratory personnel must approve the apparatus, electrical ratings, isolation, cooling and mechanical support and use manufacturer-approved procedures. Stop for overload, link faults, unsafe conditions or unapproved accessories.

## Controlled comparison

**Proposed design v1 for review.** This is a separate study borrowing the task contract, not a revision of any historical verdict. Freeze the signed protocol, software, fixture, randomization, tolerances and analysis before collecting scored data. Do not proceed past a failed stage.

### A · Characterize the installation

Record calibration certificates, correction factors, uncertainty, dates, sensor serials, selected ranges, filters, firmware and software privately. Require traceable calibration covering the installed ranges. Verify polarity, zero and repeatability before and after warmup using approved laboratory standards. Compare low, mid and high steady inputs and timed transitions against characterized loads. Measure noise floor, saturation, lost frames, DC offset drift, channel skew and range switching. Confirm the raw export can be read independently. Predeclare maximum gaps and effective bandwidth from the validated configuration before scoring.

### B · Separate the measurement effects

Use five held-out engineering controls, each repeated in three randomized blocks at 2, 18 and 60 s. Record the exact workload binaries, sizes, seeds and actual boundaries. Include idle, fixed matrix multiplication, streaming device copies, short periodic compute bursts and host-device transfers. These change activity without isolating component power.

Compare link width, generation, errors, thermals and timings before and after fixture insertion. With external capture running, pair telemetry on/off with balanced order. Block the comparison if output changes, the link degrades or median runtime or external energy shifts by more than 5% under polling. Use separate transition tests to characterize counter update lag and sample averaging. Preserve raw residuals by state. Freeze any correction on controls only. Report the uncorrected comparison first.

### Alignment and integration

1. Capture workload release, start, last completion and cutoff on the host monotonic clock. Bracket each GPU API call by host timestamps. Store device timestamps and clock domains when available. Log update cadence separately from polling cadence.
2. Record a common hardware marker on the instrument and a host timestamping input before and after each block, with intermediate markers reserved for validation. Fit host time = offset + scale × instrument ticks using outer markers only. If no trigger is available, use a separate characterized marker channel or bound acquisition events by documented send/receive times. A GUI timestamp alone is insufficient.
3. Include held-out residuals, drift, channel skew, marker latency, API half-widths and sensor update delays. Require total boundary uncertainty ≤1 ms per edge for the proposed accuracy test. A slower instrument can still yield descriptive traces. Reintegrate over the full feasible edge range and bound residual edge energy by peak power times the sum of edge errors. Never tune shifts to improve agreement.
4. Use the same meter start and end for all three estimates around the fixed workload interval. Preserve the [meter enclosure and sample rules](rtx-public-01.md). Path A sums simultaneous voltage × current per input, then integrates total watts by trapezoids with clipped edges. Never multiply separately averaged voltage and current. Path B uses the cumulative mJ difference divided by 1,000. Path C integrates sampled GPU watts with actual timestamps and interpolated edges. Reject resets, clipping, unexplained gaps and unsupported timing. Keep delayed [guard readings](rtx-public-03.md) outside the numerator.

### C · Inference

Use the [conditional digit completion](rtx-public-01.md) with Qwen/Qwen3-0.6B BF16 and tokenizer revision `c1899de289a04d12100db370d81485cdf75e47ca`, greedy, thinking off, one worker. Freeze runtime, driver, board, cooling and power settings. Keep the greeting and two-second rest. Log start temperature, performance state, clocks, queue, first token, completion and token IDs. Track position and thermal drift. Do not match after looking at results.

- Primary comparison uses twelve separately started paired blocks on one board. A releases one request every two seconds. B releases three together at 0, 6 and 12 seconds. Use the balanced order in [ORDER](../tools/board_reference.py), six of each orientation, fixed before analysis. Nine identical ordered tasks per arm. Include idle and failed work in each 18 s workload window. No replacements.
- Require digit plus EOS, first token within 500 ms and completion within 1,000 ms of due time. All nine must qualify in each arm for a policy decision. Record the failure even when an internal gate fails. Withhold a ratio at zero qualified work. Preserve the 10% counter-relative disagreement gate and maximum 250 ms gap on the GPU path. Do not exclude a valid independent diagnostic solely because GPU telemetry fails.
- In separate descriptive blocks test back-to-back arrivals and prefill-heavy, decode-heavy and mixed workloads. Freeze new prompt manifests, token budgets and quality controls separately before these extensions. Do not infer phase energy from first-token time or mix these observations into the primary contrast.

### D · Uncertainty budget

For each positive reference E, report signed and absolute joule errors and `100 × (estimate − E) / E` for B and C. Report mean signed bias, spread, repeatability and paired rank reversals by workload, schedule and duration. Agreement for a tested condition requires each expanded relative error interval inside ±3% for that method. A difference outside tolerance does not identify the faulty sensor by itself.

| Contribution | Estimate and propagate | Dependence |
|---|---|---|
| Analyzer and calibration | Apply certificate corrections. Convert expanded uncertainty by the stated coverage factor. Include only residual specification terms for range and drift. | Shared gain can persist across blocks |
| Voltage, current, sensors and fixtures | Propagate current × voltage error and voltage × current error with covariance. Include transducer gain, zero, adapter loss, burden and sensor-plane mismatch. | Shared rails and zeros can be correlated |
| Timing and resolution | Sweep valid boundaries, include skew, timestamp quantization, counter increments, reporting lag and sample aperture. | Filter delay can be schedule-specific |
| Sampling and integration | Validate against known pulses and higher-rate controls, vary decimation and phase. Bound aliasing and interpolation separately. | Missing bandwidth can create bias |
| Thermal state and observer | Use pre/post zeros, temperature coefficients, link and polling controls. | Retain order effects and thermal drift |
| Repeatability | Report block contrasts, range, median, dispersion and chronological plot. | Samples within a block are dependent |

For calibrated terms use `u² = gᵀΣg` with sensitivities g of integrated energy to each input and the measured covariance matrix Σ. Use a rectangular half-width divided by √3 only where justified. State the coverage factor and distribution for expanded uncertainty. Carry unknown-sign bounded effects conservatively by addition. Avoid counting a source twice. For comparisons preserve shared errors or use adverse bounds if covariance is unknown. Bound both numerator and denominator. Unknown material error blocks the accuracy test. Repetition cannot remove bias.

### Decision rule

For each pair compute gross joules divided by qualified count, then `100 × (B/A − 1)` separately for each path. Negative favors bursts. Choose **3%** as the proposed smallest operational benefit, independently of the accuracy tolerance. Freeze with the customer before execution. Apply the same comparison to all three signals and report whether their decisions differ. The external result governs the physical claim.

For 12 independent exchangeable blocks, the third and tenth ordered changes bound the population median with nominal 96.14% coverage under continuous sampling (two-sided sign interval, `1 − 2 × (1+12+66)/4096`). Widen using the third ordered lower bound and tenth ordered upper bound. For each pair use B low/A high and B high/A low with positive bounds. Nominal coverage concerns sampling alone. Uncertain calibration coverage needs separate reporting. Do not assume a single board guarantees independence. Inspect order, carryover and time trends, abstain if the design cannot support exchangeability and retain descriptive intervals only.

- **IMPROVEMENT_SUPPORTED** requires all gates and an external upper bound strictly below −3%.
- **IMPROVEMENT_NOT_ESTABLISHED** covers any other valid interval, including ties and reversals.
- **INSUFFICIENT_OR_INVALID** covers incomplete pairs, failed qualification, invalid meters, unresolved systematic error, failed independence or failed replay. Preserve separate path diagnostics.

### E · Evidence and stopping rules

Stop on safety problems, identity changes, invalid coverage or missing export. Preserve partial records and the original decisions. Archive untouched instrument exports, channel inventory, calibration and timing records, telemetry, controller logs, workload and token traces, host configuration, software versions and scripts. Hash files and sign a manifest. An independent reviewer with a separately trusted key must verify the roster and hashes, reconstruct alignment and rail sums, replay qualification and reproduce each decision from raw files. Test missing channels, swapped windows and corrupted timestamps. A mismatch blocks release. Replication on another board is a separate experiment.

## Funding options

**Grant objective.** Give AI labs a defensible denominator, operators a way to challenge scheduling recommendations and accelerator designers evidence of telemetry behavior near transitions. Fund a method capable of finding disagreement, including a publishable null result. No vendor quotes, purchases, rentals or access agreements are in place.

| Tier | What funding covers | Cost basis and milestone |
|---|---|---|
| 1 · Shared lab, preferred | Qualified metrologist and integration engineer, existing instrument, rated fixtures, calibration checks, RTX host time, acquisition PC and analysis | Request lab hourly rate × booked setup and capture hours plus fixture fees, staff hours, data rights and storage. Deliver Stage A and a go/no-go report before reserving further time. |
| 2 · Dedicated rig | Compare PCAT access with a configured WT5000 purchase or rental. Include modules, transducers, synchronization, software, cooling, host, safety review and independent replay. | Quote purchase versus rental weeks plus delivery and integration. Add recurring recalibration, licenses, maintenance, electricity, storage and reviewer time. Deliver the matched study and uncertainty record. |
| 3 · Multiple accelerator families | OEM and lab access, platform-specific fixtures, HBM power mapping, independent hosts, cross-vendor engineering and repeat measurements | Quote each platform separately, including recurring access, calibration and GPU hours. Require a new boundary audit and qualified workload before comparing devices. |

**Before committing funds**, obtain written confirmation of revisions, all energized paths, continuous and transient ratings, accuracy conditions, burden, supported workstation, export formats, trigger behavior, calibration intervals, lead times, training and redistribution terms. Request itemized prices with currency, validity and exclusions. No defensible dollar estimate exists yet. A shared facility is the first choice because timing or compatibility could rule out an instrument before inference begins.

**Deliverables** include a documented apparatus, reproducible method, calibration and uncertainty budget, matched traces, comparison report, verifier and a rights-cleared dataset candidate. Keep originals restricted. Require separate owner approval for spending, physical execution and release of any reviewed dataset. No favorable outcome or cross-hardware transfer is guaranteed.
