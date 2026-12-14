# RTX-PUBLIC-03 · Does the meter catch up?

**Public protocol and CPU controls.** Physical evidence is unavailable for [public verification](physical-review.md). The guard tests reporting delay. It cannot calibrate the meter. Can delayed reporting explain a difference between integrated board power and counter deltas after requests stop? Operators need to know when a schedule ranking is below meter resolution.

## Freeze before allocation

Use [RTX-PUBLIC-02](rtx-public-01.md) unchanged, including its checkpoint, task oracle, 500/1000 ms deadlines, 10% agreement gate, 250 ms maximum gap, nine rotated 18-second windows and private evidence requirements. One exclusive Secure RTX 3090, no concurrent work or hardware changes. Record clean source commit, installed versions, identity, timebase, worker logs and controller receipts. Stop on any original failure or invalid diagnostic. Never replace a window.

After each primary meter close keep the worker resident without new requests. Sample NVML power at 20 ms absolute deadlines for four seconds. Read the counter before samples at +500, +1000, +2000 and +4000 ms. Require increasing counters, continuous identity, successful samples and calls within 50 ms of each target. This additional idle period can affect subsequent windows. Compare within this experiment only. The primary report never includes guard joules.

## Prespecified diagnostic

At the original endpoint and each offset compute R = trapezoidal power integral from meter start minus counter delta, in joules, clipping to actual timestamps. Primary diagnostic per window is |R(0)| minus |R(4s)|. Report all signed residuals, three reductions per schedule and their median. Positive values mean improved cumulative agreement. Compare the back-to-back reduction with both peers within each block. If all three back-to-back reductions are positive and larger than both peers in each block, flag schedule-specific convergence for replication. Otherwise report mixed or absent evidence. Earlier offsets show shape only. No lag fitting or retrospective rescue. Continuing idle draw, averaging, counter interference and drift could also produce convergence. No physical ranking or causal attribution.

## Private execution after separate authorization

Install the pinned GPU environment and package from the same clean checkout. Use an empty external path. The private inventory pin printed on stderr covers guard data omitted from the primary manifest. Retain that pin independently. Preserve partial exports, failures and cleanup receipts. Never publish a raw guard file.

~~~sh
python -I tools/capture_rtx3090.py /private/study --protocol RTX-PUBLIC-02 --guard
python -I tools/replay_guard.py /private/study "$INVENTORY_PIN"
~~~

The standalone audit checks the original score. Guard replay recomputes the extension with the producer's analysis code. Neither authenticates hardware. Before renting, rehearse the controller, incremental private export, watchdog and deletion readback with this new payload. Require fresh price, sufficient balance and separate spending approval. No paid retries.
