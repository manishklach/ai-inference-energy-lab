# Reproduce the public traffic benchmark

These instructions cover [v0.5.0](RELEASE-0.5.0.md) ([package version](../pyproject.toml)). For the previous release see [v0.4.0](RELEASE-0.4.0.md).

Run `python -I tools/demo.py trial` after installation. The [walkthrough](../tools/demo.py) shows frozen arrivals, token format and deadlines. The independent audit checks correctness, service, request accounting, simulation scope and the idle integral. It can confirm a service failure faithfully. See the [physical evidence review](physical-review.md).

Use the repository root on Python 3.10 or later. The fixture requires no model download, vendor library, GPU or network after installation. Choose new paths on every run. The CLI writes the SHA-256 of the workload and then the manifest to stdout.

~~~sh
python -m pip install .
energy-bench freeze bursts plan.json
energy-bench run plan.json run-01
energy-verify run-01 --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I tools/audit_traffic.py run-01
~~~

For an independent check on a second machine, copy the bundle and obtain [audit_traffic.py](../tools/audit_traffic.py) from a trusted checkout. Run the last command with just Python. It checks the published pin, reconstructs qualification and integrates power using rational arithmetic. Try [the archived fixture](../examples/traffic) directly. The general verifier reuses scoring code for all schedules. Save the manifest pin outside the bundle before transfer. Hashes detect mutation relative to that pin. They cannot prove who ran a workload or authenticate a hardware claim.

## What did a joule buy?

**Synthetic CPU replay.** Run from a Python 3.10+ environment with the checkout installed. Use unused paths. The first command also works without `--out` for a read-only demonstration.

~~~sh
python -I tools/useful_work_demo.py --out work.json
python -I tools/audit_useful_work.py work.json
python -I tools/audit_useful_work.py work.json --deadline-ms 550
python -I tools/draw_useful_work.py work.json --check
~~~

The [scheduled harness](../harness.py) offers ID *i* once at second *i* − 1. Each service uses a separate virtual clock starting at zero. The toy task returns the token *i* + 1 then end token 99. First token arrives at 100 ms for every request. Both the 200 ms first-token limit and the 500 ms completion limit are inclusive from **scheduled** arrival. A wrong or late reply fails qualification.

| Synthetic service | Completion from arrival | Gross window | Correct | Qualified | J per qualified answer |
|---|---|---|---|---|---|
| A | IDs 1–12 at 400 ms | 10 W × 12 s = 120 J | 12/12 | 12/12 | 10.00 |
| B | IDs 1–9 at 400 ms, then 550, 650, 750 ms | 8 W × 12 s = 96 J | 12/12 | 9/12 | 10.67 |

Watts describe a rate. Joules count energy. Each gross simulated window includes all gaps, late work and the final tail (600 ms for A, 250 ms for B). No idle baseline is subtracted. This fixture uses the public board record format with scripted power. It measures neither a board nor a whole system. The counter and 100 ms samples describe the same energy and are never added together.

Against A, 96/120 − 1 = −20%. But (96/9)/(120/12) − 1 ≈ **+6.7%**. JQA depends on the workload and contract. It cannot measure intelligence in general or replace the cost of a complete task with retries.

At 550 ms **only B request 10** becomes timely. B costs 96/10 = 9.60 JQA, **4% below A**. The [auditor](../tools/audit_useful_work.py) keeps the original verdict visible. This sensitivity check reuses observed events. A changed deadline cannot rescue a missed deployment requirement or predict how queues, retries or cancellations would change.

### Try to break it

Create a disposable copy with an extra byte. The second command must exit 1 with `REJECTED: fixture digest mismatch`. Keep the original file.

~~~sh
python -c "from pathlib import Path; Path('damaged.json').open('xb').write(Path('work.json').read_bytes()+b' ')"
python -I tools/audit_useful_work.py damaged.json
~~~

The independent standard-library checker pins the exact bytes and reconstructs releases, tokens, deadlines, counts, counter difference, sample integral and JQA. A digest detects byte changes against a trusted checkout. It does not authenticate an instrument. [Mutation tests](../tests/test_useful_work_demo.py) also exercise the arithmetic without the pin. Omit `--check` on the drawing command to regenerate both SVGs.

## What the fixture demonstrates

Each request asks for one digit. The virtual worker takes 300 ms to deliver it and 100 ms more to finish. Request 5 (zero based) deliberately emits a wrong digit. The simulated board draws a constant 10 W for 18 s. The gross energy numerator includes unsuccessful work and the final idle interval.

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

## Scheduled stepping

Use a clean checkout and Python 3.10+ virtual environment. The following commands use scripted CPU events and simulated energy exclusively. Choose a new output filename.

~~~sh
python -m pip install .
python -I tools/step_demo.py steps.json
python -I tools/audit_step.py steps.json
python -m unittest discover -s tests -p test_schedule.py
python tools/draw_step.py steps.json
python tools/audit_coding.py examples/coding/task.json --svg examples/coding/task.svg
~~~

The standalone reader pins the full generated file and recomputes the scripted arrivals, terminal events, answers and meter arithmetic. Mutation tests challenge both the pin and the decisions. This reader covers this exact script only. Keep the earlier nine-request traffic/1 demo and reader for serial open-loop evidence. Neither constitutes independent physical replication.

![Synthetic scheduled arrivals, actual admission, first token, EOS, completion deadline and idle tail](figures/stepped.svg)

Four synthetic sums of 3 + 4 arrive at 0, 100, 100 and 1,000 ms. The first step blocks submission until 200 ms. The two tied requests enter in input order. One eventually returns the right answer too late. The last request returns 8 on time. Acceptance requires token 7 then EOS 99 under this toy vocabulary, first visible token by 500 ms and completion by 600 ms from **due time**, inclusive.

![Synthetic answer checks and a separate energy screen](figures/step-gates.svg)

At 10 simulated watts, 2 seconds costs 20 J including the 100 ms gap and 700 ms final tail. Divide by four completed answers for 5 J/completion, or two qualified answers for 10 JQA.

Both ratios use **one screened counter difference**. The power integral checks agreement and adds no extra joules. If the [meter summary conflicts with the counter](../tests/test_schedule.py), the verifier keeps the raw observation and answer scores but withholds eligible energy and JQA. [See when to withhold a comparison](research-progress.md#when-to-withhold-a-comparison).

For comparable disjoint windows use `energybench.traffic.aggregate_jqa` on the entire prespecified group. Sum eligible joules and divide by total qualifications. A zero total count, missing quality, or an ineligible member makes this group result undefined. Never silently drop failed windows.

Each input needs a common `domain`, finite nonnegative `eligible_j` and nonnegative integer `qualified`. Either numeric field may be null to withhold the result. An optional integer `offered` bounds qualifications. Invalid fields or energy overflow raise `ValueError` even in an incomplete group. A valid zero-qualified window still contributes its energy. Callers must establish compatible tasks, scopes, deadlines and nonoverlapping windows and check population limits when offered counts are absent.

![Synthetic idle and unsuccessful work in the numerator](figures/step-tail.svg)

The [coding example](../examples/coding) measures **joules per verified task (JQT)** across a separate synthetic boundary including tools, a failed test and repair. One verified task costs 8 JQT, including its nested 5 board J once. A device reading alone cannot establish that whole-task cost. Neither control reveals hidden reasoning.

### When the queue spends the deadline

The [scheduled replay](#scheduled-stepping) contains two requests due at the same instant. Run the demo and auditor above, then follow the second and third requests through the saved trace. All times below are **synthetic milliseconds**. The first four columns after the request number are timestamps measured from the start of the window.

| Request | Due | Admitted | First token | Complete | Time to first token | Completion latency |
|---|---:|---:|---:|---:|---:|---:|
| Second | 100 | 200 | 500 | 600 | 400 | 500 |
| Third | 100 | 200 | 800 | 900 | 700 | 800 |

Both answers are correct. Only the second qualifies. The third spends 100 ms waiting for admission and another 600 ms waiting for its first token. Its 700 ms time to first token (TTFT) exceeds the 500 ms limit. Starting the clock at admission would hide the first 100 ms. The time after admission can include waiting behind other requests.

To investigate a real burst, record scheduled arrival, queue admission, dispatch, first visible token and completion on a common clock. A long wait before dispatch might mean the previous batch was still running. Establishing an operating-system scheduling delay requires separate evidence about when the thread became runnable and when it ran. A queue timestamp alone cannot identify a GPU stall.

#### Why report both p95 and misses?

Consider a separate **synthetic** example. Of 20 correct replies, 19 deliver a first token in 300 ms and one takes 520 ms. All complete on time. Nearest-rank p95 selects the 19th sorted value, so p95 is 300 ms. A 500 ms p95 target passes while a requirement that every first token arrive within 500 ms fails. Report the maximum, the missed request count and the population alongside the percentile.

#### What survives an interrupted run?

| Evidence available | What a reviewer can conclude |
|---|---|
| Correct output and timestamps for one late request | That request missed the deadline. Keep the miss in the record. |
| The worker stopped before later arrivals | Separate planned, due, started and returned counts. Label percentiles computed on returned requests only. |
| An opening energy counter with no closing reading or valid alternative | Gross energy and JQA are unavailable. A missing endpoint cannot be treated as zero joules. |
| Only one scheduling policy ran | Its trace may explain a failure. The effect of changing policy remains unknown. |

For a new policy comparison, freeze arrivals, deadlines, output checks and the full energy window including idle time. Balance policy order and report isolated requests separately from bursts. Keep each service miss visible even if a separately designed diagnostic run continues to observe the other policy. [See how we classify the evidence](research-progress.md#burst-traffic-and-first-token-deadlines).

### Migration and physical limits

- Existing qwen-burst and harness.measure calls default to a burst, even if an offset was stored. Opt in with scheduled=True. Request.arrival_time is a nonnegative offset in seconds on one host monotonic clock. In the CLI use --arrivals-ms 0,100,100,1000 for four prompts or --spacing-ms 100 for fixed spacing. Adding --seed 42 generates inclusive uniform integer gaps from zero to twice that spacing. Freeze the realized offsets before comparisons.
- The batched adapter checks the due queue between steps. It submits every due request before the next step and sleeps only when idle. It preserves ties, while the engine owns waiting, slot capacity and batching. Unlike the serial threaded producer it cannot inject requests during a blocking step.
- The additive stepping/1 result keeps board_joules_per_answer as gross counter joules per completed answer, a descriptive field only. Per-request times are absolute integer monotonic ns, durations relative ns. enqueue_ns marks submission entry, admission_ns its successful return into the engine queue. execution_start_ns and internal queue_ns remain unknown. lateness_ns counts submission delay. Token timestamps mark step return. first_ns and gaps_ns exclude EOS. terminal_ns records completion or failure detection. Use --capture-outputs to retain token IDs.
- Pass an independent oracle(request, token_tuple), ttft_ms and deadline_ms together for qualification, with the expected device_uuid for a measured window. Free text has no implicit grader. Without a contract correct, timely and qualified remain null. Reported sensor consistency uses the serial screen above. No calibration or per-kernel attribution follows.
- Use --window-ms 2000 or window_ms=2000 to observe from before release through two seconds, including initial idle and tail. Omit for drain-only observation. Overrun drains but invalidates fixed-window energy. Empty input is rejected. Service misses do not cancel work. With report_errors=True (scheduled CLI default), exceptions retain completed answers, record engine failures or timeouts, cancel future submissions and invalidate JQA. No automatic retries. Discard the failed engine. Interrupts propagate after meter finalization. External process death or a hung step requires separate supervision and cannot supply a verified result.
- Follow [hardware prerequisites](gpu-quickstart.md). Freeze task, device, drain, clock, poll cadence and equivalent budgets first. Preserve all failures. This adapter has CPU coverage only. Validate overhead, sensor resolution and independent [electrical reference](board-power-validation.md) before interpreting a physical difference.

![Synthetic layers and proposed learning research](figures/step-platform.svg)

Task trajectories could connect qualified outcomes to energy evidence. Controlled alternatives, rights checks, independent holdouts and training eligibility would be needed before learning policies. No training, deployment or external benchmark integration is provided.
