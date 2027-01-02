# AI Inference Power & Energy Lab

EnergyEval measures **joules per qualified answer (JQA)**. A reply qualifies when it passes the task verifier and meets the agreed deadlines. Energy spent on wrong, late and missing replies stays in the total.

[Verify a score](#verify-the-score) · [Implement a reader](verification/README.md#implement-a-compatible-reader) · [Check the meter](#can-you-trust-the-board-joules) · [Browse the claim ledger](docs/research-progress.md#public-claim-ledger)

## What happens when a whole window fails?

[![Three simulated windows use 30, 20 and 10 joules. Three, one and zero replies qualify. All 60 joules count, so each of the four qualified answers costs 15 joules on average.](docs/figures/pooled-answers.svg)](verification/README.md#pencil-check-for-pooling)

**60 J ÷ 4 qualified answers = 15 JQA.** The last window adds 10 J and zero successes. Dropping it would report 12.5 JQA. This example uses synthetic records.

Pool complete, nonoverlapping windows under the same contract and configuration. Divide their gross energy by their combined qualified count. A zero denominator leaves JQA undefined. Withhold the score if energy or required evidence is missing.

## How an evaluation becomes a benchmark

| Step | Question | Try it locally |
|---|---|---|
| Evaluation | Did the answer use the right evidence, even when the number looks correct? | [Inspect a stream](verification/README.md#inspect-a-stream) |
| Verifier | Can a second implementation reproduce which replies qualified? | [Implement a compatible reader](verification/README.md#implement-a-compatible-reader) |
| Safety | Which unsafe replies did the check prevent, and which valid answers did it block? | [Score six transit replies in C](verification/README.md#when-a-safety-check-blocks-a-correct-reply) |
| Benchmark | Did both policies face the same arrivals, deadlines and accounting window? | [Replay a release decision](verification/README.md#trace-to-decision) |
| Recovery | Did a retry deliver the original request on time, and did every attempt count toward cost? | [Follow a lost acknowledgement](verification/README.md#when-one-answer-takes-several-attempts) |

A valid quality score can survive a missing power sample. An energy comparison needs its own evidence. [Check which metrics survive](verification/README.md#which-metrics-survive-missing-evidence).

## Verify the score

From a checkout with Python 3.10+, run the commands below. They need no installation, network, model or GPU.

~~~sh
python -I verification/reference.py verification/cases/keep-zero.json --pin 3fcbf7f55872d8d3f6a8e0443d98eb0dd727015804943b39354ca9b47fbf82c2
python -I verification/conformance.py
~~~

Expect `POOLED`, 60,000 mJ, 4 qualified answers and `"jqa": [15, 1]`. The audit succeeds even though two windows fail the requirement that every reply qualify. The second command checks all 21 synthetic cases.

| Inspect | Start here |
|---|---|
| Same accuracy, different risk | [Change four routing decisions offline](verification/decision-pairs.html) · [Replay all 16 combinations](tests/decision-pairs.cjs) |
| What counts | [Correctness and deadlines](verification/SPEC.md#ev-qual) · [Gross energy](verification/SPEC.md#ev-energy) · [Pooling](verification/SPEC.md#ev-pool) |
| How a timely reply can lose its energy score | [First-token timing and a missing recovery sample](verification/README.md#when-can-a-correct-reply-lose-its-energy-score) |
| How to reproduce it | [Input schema](verification/input.schema.json) · [Output schema](verification/output.schema.json) · [Python verifier](verification/reference.py) · [C++ reader](verification/cpp/README.md) |
| What the evidence supports | [Claim ledger](docs/research-progress.md#public-claim-ledger) · [Recount the checks](verification/README.md#check-the-evidence-coverage) · [Physical review](docs/physical-review.md) |

**8 of 56 claims have runnable checks across 7 distinct commands.** They cover simulations and synthetic records. The public hardware summaries do not include raw captures for independent physical replay.

## Inspect an answer

[![Synthetic comparison. Service B finishes sooner and uses 10 J instead of 12 J. Returning a matching count for the wrong depot raises its energy per qualified answer from the reference’s 4 J to 5 J.](docs/figures/qualified-stream.svg)](verification/README.md#inspect-a-stream)

| Question | Open locally from a checkout |
|---|---|
| How does an entire failed window affect JQA? | [Pool inspector](verification/pool.html) |
| Did the right number come from the right depot? | [Stream inspector](verification/stream.html) · [Reproduce the decisions in C](verification/README.md#inspect-a-stream) |
| How many restarts repay preparation? | [Restart comparison](verification/restarts.html) |

All three inspect synthetic inputs. In the stream example, both depots have 28 parcels. Checking the number alone credits the wrong depot and reverses the ranking.

## How does Fireworks fit into answer review?

[Explore 96 synthetic training examples and 256 evaluation prompts](verification/README.md#from-labels-to-source-citations) across routing, revisions, archive search and inventory reconciliation.

[![Fireworks design. Labeled examples lead to a selected checkpoint and a proposed answer. An independent local verifier checks the original evidence before release.](docs/figures/fireworks-review.svg)](verification/fireworks.html)

Open [the offline walkthrough](verification/fireworks.html) from a local checkout. Two bins each contain 17 parcels. The proposal cites the wrong bin, so a number check accepts three of four answers while local review releases only two. Change the citation to A, then change the checkpoint or move the reply one millisecond past the deadline.

In this design, **supervised fine-tuning (SFT)** teaches the response format using labeled examples. For evaluation, select a saved snapshot and record which checkpoint the sampler actually used. Keep held-out inventory records and timing evidence with the local verifier. A model can propose an answer or abstain. Only the verifier decides whether to release the answer.

The examples are invented. The page makes no API calls and measures no service performance or energy. Run `node tests/fireworks.cjs` for all 36 combinations. See the [Fireworks Training API overview](https://docs.fireworks.ai/fine-tuning/training-api/introduction) for snapshot sampling and the [historical pilot](docs/research-progress.md#what-did-the-fireworks-pilot-learn) for the limits of scoring supplied answers.

## Can you trust the board joules?

[![Four synthetic seconds of board power. The rail integral is 960 J, the sampled device estimate is 936 J and the device counter reports 912 J.](docs/figures/board-window.svg)](docs/board-power-validation.md#check-the-four-second-example)

**Why does the counter read 5% lower?** In this worked example, the gap is 48 J. Before attributing it to the device, check whether both clocks cover the same interval, every powered input is measured and the gap exceeds the uncertainty. The example uses invented readings. No board has been calibrated by this exercise.

| RTX 3090 bench kit | What to do with it |
|---|---|
| [Measurement guide · 14 pages](docs/GPU-Board-Power-Measurement-Guide-Revised.pdf) | Choose instruments, align rail samples with NVML and calculate uncertainty. |
| [Wiring field card · 2 pages](docs/RTX-3090-Wiring-Field-Card.pdf) | Match the exact board layout to the slot and auxiliary inputs before setup. |
| [Fillable bench record · 1 page](docs/RTX-3090-Bench-Record.pdf) | Download the blank PDF, record one window locally and keep completed copies out of Git. |

[Check the arithmetic by hand](docs/board-power-validation.md#check-the-four-second-example) · [See why a service saving can disappear](docs/board-power-validation.md#count-the-whole-lifecycle) · [Replay the synthetic benchmark](docs/board-power-validation.md#synthetic-demonstration)

[Compare the Python and C++ meter checks](verification/BOARD.md#what-can-happen-between-samples) · [Plan a physical review](docs/physical-review.md)

## Run the CPU benchmark

Run three **synthetic controls** in [v0.5.0](docs/RELEASE-0.5.0.md). Each tests a different workload and energy boundary. Their scores cannot rank hardware.

| Runnable example | Verified outcome | Simulated energy |
|---|---|---|
| [Serial traffic](docs/traffic.md) | 3/9 qualified | 180 J ÷ 3 = **60 JQA** |
| [Scheduled stepping](docs/traffic.md#scheduled-stepping) | 2/4 qualified | 20 J ÷ 2 = **10 JQA** |
| [Coding task](examples/coding) | 1 verified task after repair | **8 JQT** including 5 board J counted once |

**Python 3.10+ · synthetic workload · no GPU, credentials or model weights.** In an activated virtual environment:

~~~sh
git clone https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -m pip install .
python -I tools/demo.py trial
python -I tools/step_demo.py steps.json
python -I tools/audit_step.py steps.json
python -I tools/audit_coding.py examples/coding/task.json
~~~

Use fresh output paths each run. The serial demo freezes three bursts of three requests, verifies the result against a published digest and changes a temporary copy. Both verifiers must reject the edit.

| What to look for | Expected result |
|---|---|
| Task and service | Both **FAIL** by design. Five answers are correct but late. One is wrong and late. |
| Qualified work | 3 of 9 deliver the exact digit and end token within the 500 ms first-token and 1,000 ms completion deadlines. |
| Energy | 180 simulated J ÷ 3 = **60 simulated J per qualified answer**. The 48 J idle tail is already included. |
| Evidence | Independent replay succeeds even though the service fails. The original files remain in `trial/`. |

## Run on an NVIDIA GPU

The [Qwen burst quickstart](docs/gpu-quickstart.md) covers installation and timing boundaries. The released command ships a model wrapper, fused kernels and optional prefix caching. [Check their roles and dependencies](docs/gpu-quickstart.md#compatibility-and-disclosure). These components run separately from the verification kit.

### RTX execution profiling

[Inspect overlapping kernel events](docs/kernel.md) using a synthetic fixture. [GPU Observatory](docs/gpu-dvfs-observatory.md) covers read-only diagnostics.

### Memory Intelligence

**Can saving energy make a service less efficient?** In this synthetic example an agent waits for a tool. Keeping its key/value (KV) cache avoids recomputation but ties up one of three slots. A peer misses its deadline.

~~~sh
python -m energybench.memory --sweep --export memory-run
~~~

After installation, choose a fresh output directory for each run and open `memory-run/index.html` offline. The explorer uses invented timings and energy costs. It needs no GPU or model.

## BOARD-REF-01 synthetic board-power demo

### Run the board simulation

From the repository root with Python 3.10+ in a virtual environment, choose a fresh export filename.

~~~sh
python -m pip install .
python -I tools/board_reference.py --export synthetic-board.json
python -m unittest discover -s tests -p test_board_reference.py
~~~

The [demo](tools/board_reference.py) prints the first pair and the overall decision. Open `synthetic-board.json` to inspect all 24 windows, including rail voltages and currents, clock markers, counter readings and power samples.

## Where We Fit in the AI Benchmark Ecosystem

EnergyEval connects task grading, serving deadlines and gross energy. See the [architecture](docs/platform-architecture.md), [measurement playbook](docs/playbook/measurement.md) and [release notes](docs/RELEASE-0.5.0.md).

## Findings from GPU Inference Lab

The [ledger](docs/research-progress.md#public-claim-ledger) distinguishes physical summaries from replayable simulations. Use the [gallery](docs/findings-gallery.md) for published charts and the [technical archive](docs/research-progress.md) for scope and limitations.

<details>
<summary><strong>RTX 3090 and MI300X · View charts, sample sizes and limitations</strong></summary>

### RTX 3090 · What does idle time cost?

![Median GPU-board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, and 296.4 in bursts.](docs/traffic-energy.png)

A warmed Qwen3-0.6B worker answered the same nine requests in each 18-second window. Every answer reached 128 tokens and matched its control. Sending one request every two seconds used **9.1% more board energy per answer** than sending them back-to-back, with the idle tail included. Grouping three requests every six seconds brought energy close to the back-to-back result, but queued followers waited a median **612 ms** for their first token. Each schedule ran three times on one board.

### MI300X · When does speculative decoding change an answer?

![Code throughput in the instrumented MI300X experiment: target only 222.1 tok/s, GPU drafting 151.7, and GPU drafting with serial verification 97.6.](docs/verification-speed.png)

In a separate llama.cpp experiment, we used a quantized Qwen2.5-7B target and a 0.5B drafter. At code token 205 and prose token 133, two next-token scores were close enough that verifying several draft positions together reversed their ranking. Verifying one position at a time restored the target-only scores. Across CPU and GPU drafting, **all 12 patched answers matched all 512 target-only tokens**. Default verification matched 0 of 12. The graph shows the code prompt with GPU drafting, using medians from three instrumented runs. The exactness result covers these two prompts.

</details>

<details>
<summary><strong>CPU timing · Admission, first token and waiting</strong></summary>

**Graviton4** · [Who gained a place in the queue?](docs/research-progress.md#who-gained-a-place-in-the-queue) A scheduling change admitted 43 more requests overall, while 471 previously admitted requests lost their place in a synthetic workload.

## Who waited longer for the first token?

**At 8,192 input tokens, 69 of 96 requests waited longer.** Serving requests with less estimated work first cut the overall median wait from 166.94 to 99.58 ms. The longest prompts made up 3.1% of the test.

![First token received by a local coordinator. Of 3,072 matched requests, 2,095 improved. Most requests at each length from 2,048 tokens up took longer. At 8,192 tokens the 95th percentile rose from 1,310.58 to 1,765.87 ms.](docs/figures/first-token-receipt.svg)

Six CPU workers ran a tiny policy model on synthetic requests. We would check waiting times by prompt length before changing the queue.

**What if the cache no longer fits in memory?** In a separate test with 12 MiB of extra address space, two of six runs finished in RAM and all six finished with a file. At 128K input tokens, the median time to the final token was 1,654 ms with the file and 237 ms in RAM without the added limit. The file preserved all six incorrect decisions.

[See the matched requests](docs/research-progress.md#who-waited-longer-for-the-first-token) · [What did a larger cache save?](docs/research-progress.md#what-did-a-larger-cache-save) · [The 128K test](docs/research-progress.md#what-happens-when-the-cache-outgrows-memory) · [Next tests on edge devices](docs/research-roadmap.md#a-year-of-edge-inference-tests)

## Should idle agents keep checking for work?

**Waiting for a message used about 39% less CPU time in both runs.** The deadline result changed direction. Waiting cut late replies from 100 to 21 in the first run. In a smaller repeat, 19 replies were late with waiting and 15 with polling.

![Six agents on synthetic workloads. Waiting used 39.36% and 38.65% less CPU time than polling. Late replies fell by 79 in the first run and rose by four in the repeat.](docs/figures/agent-wait.svg)

We measured six local agents and their coordinator on a shared CPU system. A small classifier handled synthetic requests. No generative model ran, and no meter recorded electricity use. [See the matched comparisons and what happened during silence](docs/research-progress.md#should-idle-agents-keep-checking-for-work).

</details>

### Private evidence and access requests

Keep prompts, logs, traces, customer data and attachments out of public issues. Read the [access policy](docs/dataset-access.md) and [contribution guide](CONTRIBUTING.md).
