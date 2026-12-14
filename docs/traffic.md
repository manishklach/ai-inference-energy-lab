# Reproduce the public traffic benchmark

**After v0.3.0, in review.** The [walkthrough](../tools/demo.py) displays the frozen arrivals, expected token format and both deadlines. Run `python -I tools/demo.py trial` after installation. The independent audit now checks service and correctness verdicts, accounting, simulation scope and the idle integral. Its JSON output and the published pin are unchanged. A passing audit means the record describes the fixture faithfully, even when the service failed. For physical evidence see the [disclosure review](physical-review.md).

Use the repository root on Python 3.10 or later. The fixture requires no model download, vendor library, GPU or network after installation. Choose new paths on every run. The CLI writes the SHA-256 of the workload and then the manifest to stdout.

~~~sh
python -m pip install .
energy-bench freeze bursts plan.json
energy-bench run plan.json run-01
energy-verify run-01 --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I tools/audit_traffic.py run-01
~~~

For an independent check on a second machine, copy the bundle and obtain [audit_traffic.py](../tools/audit_traffic.py) from a trusted checkout. Run the last command with just Python. It checks the published pin, reconstructs qualification and integrates power using rational arithmetic. Try [the archived fixture](../examples/traffic) directly. The general verifier reuses scoring code for all schedules. Save the manifest pin outside the bundle before transfer. Hashes detect mutation relative to that pin. They cannot prove who ran a workload or authenticate a hardware claim.

## What the fixture demonstrates

Each request asks for one digit. The virtual worker takes 300 ms to deliver it and 100 ms more to finish. Request 5 (zero based) deliberately emits a wrong digit. The simulated board draws a constant 10 W for 18 s. The gross denominator includes unsuccessful work and the final idle interval.

|Schedule|Release rule|Qualified / 9|Synthetic J per qualified answer|
|---|---|---:|---:|
|burst|All at zero|1|180|
|even|Every 2 s starting at zero|8|22.5|
|bursts|Three each at 0, 6 and 12 s|3|60|
|back-to-back|After previous completion|8|22.5|

For bursts, TTFTs are 300, 700 and 1100 ms within each group. Only the first qualifies. Three tasks divided by 180 J gives 0.01667 tasks/J. The last 4.8 seconds account for 48 J already included. The synthetic figures test the software. They establish no physical efficiency or hardware ranking.

## Frozen rules

* A serial FIFO consumes independently scheduled open-loop arrivals from a producer thread on hardware. The virtual fixture advances a deterministic clock. Back-to-back is a closed-loop control. All offsets refer to the same host monotonic origin. Queue wait starts at actual enqueue and ends at dispatch to the worker. Arrival lateness is separate. TTFT and completion deadlines include both. Token times mark local step return.
* The one-digit-sum/1 evaluator accepts the exact decimal token for the expected sum followed by a recognized EOS. No spaces, explanations, truncation or string conversions. Qwen token mapping is checked before execution. Qualification also requires first non-EOS token by 500 ms and completion by 1,000 ms, inclusive. All offered IDs remain in the report. This narrow task cannot establish general reasoning quality.
* Finish all queued work even past 18 s. Record overrun and withhold fixed-window ratios. Otherwise observe to 18 s including the idle tail. On worker failure preserve partial tokens, cancel remaining requests, and withhold ratios. Startup failures preserve the plan and failure record without a valid bundle. Interrupted processes may leave incomplete evidence. Never discard a failed run.
* Read counter endpoints once around the window. Integrate timestamped power in mW with linear interpolation at the boundaries. Require matching device, positive counter change, bracketing samples, at least two in-window samples, valid status, increasing time, gaps at most 250 ms, boundary overhead at most 2% of meter duration and agreement within 10% of the counter. The tail integral is diagnostic. Do not add it to the counter. A consistent board observation cannot establish calibration, separate CPU energy or physical phase attribution. No energy means null efficiency. Zero qualified answers give null J/task and zero tasks/J for a valid window.
* Inspect plan.json, trace.json, report.json and manifest.json. Replay validates frozen plan bytes, accounting, ordered tokens and derived decisions. It does not rerun inference or independently retokenize GPU inputs. Use a trusted runtime and review raw inputs before relying on an observation.

## Prospective NVIDIA protocol

[RTX-PUBLIC-01](rtx-public-01.md) automates all nine windows with a separate CPU auditor. The command below runs one window only.

Use the [pinned Linux GPU setup](../README.md#run-on-an-nvidia-gpu) after installing the root package. Choose an exclusive device. Tokenization, load, a greeting and two seconds of rest precede measurement. Run each schedule in a fresh process using the same visible ordinal. The capacity is one, with natural EOS and a maximum of 128 tokens.

~~~sh
energy-bench freeze even even.json
energy-bench run even.json even-01 --backend qwen-metered --device 0
~~~

Use the returned manifest hash with energy-verify. The qwen backend runs without NVML. The device adapter requires a full CUDA UUID. Counter failure leaves service visible. Use three blocks in order back-to-back/even/bursts, even/bursts/back-to-back, bursts/back-to-back/even. Preserve all nine directories, environment, driver, GPU identity and independent pins. Report per-block outcomes, qualified counts, failures and medians. No reruns to replace exclusions. One board is one hardware group. This new public protocol shares arrival patterns with the earlier study. It uses new tasks and service criteria and does not reproduce the published historical numbers.

## Contributor checks

Run `python -m unittest discover -s tests -v`. Set TRAFFIC_WALL=1 for the 54-second real-clock test. Use a new output directory if a prior run exists. A hash failure requires recovering the original evidence, never editing the expected pin to accept a changed report.
