# AI Inference Power & Energy Lab

**More Intelligence per Watt**

We build open-source tools to measure how models, inference systems and accelerator hardware turn electricity into useful answers.

**How many joules does it take to deliver one correct answer on time?** A faster decoder can change a token. A queue can push an accurate answer past its deadline. In both cases the meter keeps running.

Start with a CPU benchmark you can challenge in minutes. Explore read-only GPU telemetry, failure accounting and kernel timing when you need to explain a change.

[Run the benchmark](#run-the-cpu-benchmark) · [Findings](#research-findings) · [Architecture](docs/platform-architecture.md) · [Tools](#technical-capabilities) · [Board-power experiment and equipment](docs/board-power-validation.md) · [Roadmap](docs/product-roadmap.md) · [Contribute](#contribute)

## Who Is This Research For?

| Audience | Decision | Where to start |
|---|---|---|
| AI labs and model developers | Does a model change preserve quality at the same deadline? | [EnergyEval qualification](docs/traffic.md) · [Human review](docs/product-roadmap.md#human-feedback--learning-promotion-gates) |
| Inference providers and GPU operators | Does batching save energy once idle time, queues and retries count? | [Scheduling](#findings-from-gpu-inference-lab) · [Failure replay](docs/gpu-failure-intelligence.md) |
| Semiconductor and accelerator designers | Can timing distinguish kernel overlap from time waiting for memory? | [Kernel replay](docs/kernel.md) · [Memory evidence](docs/publications/memory-boundaries.md) |

## Run the CPU benchmark

**Python 3.10+ · synthetic workload · no GPU, credentials or model weights.** In an activated virtual environment:

~~~sh
git clone https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -m pip install .
python -I tools/demo.py trial
~~~

Use a new directory each run. The demo freezes three bursts of three requests, verifies the result against a published digest and changes a temporary copy. Both verifiers must reject the edit.

| What to look for | Expected result |
|---|---|
| Task and service | Both **FAIL** by design. Five answers are correct but late. One is wrong and late. |
| Qualified work | 3 of 9 deliver the exact digit and end token within the 500 ms first-token and 1,000 ms completion deadlines. |
| Energy | 180 simulated J ÷ 3 = **60 simulated J per qualified answer**. The 48 J idle tail is already included. |
| Evidence | Independent replay succeeds even though the service fails. The original files remain in `trial/`. |

Inspect `trial/plan.json`, `trace.json` and `report.json`. To replay on a second machine, transfer the directory and run `python -I tools/audit_traffic.py trial` from a trusted checkout. [Individual CLI steps and pinned digest](docs/traffic.md) · [v0.3.0 release notes](docs/RELEASE-0.3.0.md).

![Synthetic request counts. Three qualified, five late only, one incorrect and late.](docs/qualification.svg)

## What Makes This Research Different?

- **Count useful work.** Divide gross eligible window energy by qualified answers. Keep failed work, waiting and any retries inside the boundary. With zero qualifying answers or invalid measurements, withhold the ratio.
- **Check the evidence separately.** The standalone fixture audit reconstructs arrivals, tokens, deadlines and energy arithmetic without importing the engine. A digest checks integrity against a trusted pin. It cannot calibrate a sensor.
- **Explain before optimizing.** Read-only telemetry and timing controls test possible explanations. Cross-device conclusions require matched work and replication. Policy recommendations remain research.

| Goal | Start here |
|---|---|
| Reproduce a result | [Traffic contract](docs/traffic.md) · [Frozen evidence](examples/traffic) · [Offline diagnosis](docs/autonomous-research.md) |
| Define useful work | [Evaluation principles](docs/evaluation-principles.md) · [Grading example](docs/evaluation-methodology.md) · [Choose a method](docs/publications/README.md#evaluation-workflows) |
| Inspect telemetry | [Observatory](tools/gpu-dvfs-observatory/README.md#offline-coverage) · [Counter replay](docs/publications/counter-replay.md) · [Kernel intervals](docs/kernel.md) |
| Investigate performance | [Startup failures](docs/publications/deployment-failure-boundaries.md) · [Memory traffic](docs/publications/memory-boundaries.md) · [Trade-offs](docs/publications/open-model-frontiers.md) |
| Audit evidence | [Dataset guides](docs/research-datasets.md) · [Execution assurance](docs/publications/execution-assurance.md) · [Training eligibility](docs/publications/scientific-training.md) · [Evidence lifecycle](docs/scientific-data-platform.md) |
| Explore the research program | [Platform](docs/platform.md) · [Architecture](docs/platform-architecture.md) · [Capabilities](docs/product-capabilities.md) · [Research roadmap](docs/research-roadmap.md) · [Product roadmap](docs/product-roadmap.md) · [Strategy](docs/product-strategy.md) |

[Prepare the RTX 3090 traffic study](docs/rtx-public-01.md) · Includes a CPU rehearsal and independent verifier. No physical trace bundle is distributed here.

## Can we trust the power reading?

Two signals from one GPU can agree and still leave a scheduling decision unresolved. We ask three separate questions. **Is the run valid? How accurate is the meter? Can it resolve the difference between policies?**

[**Independent board-power validation · experiment and equipment shortlist**](docs/board-power-validation.md) describes a proposed comparison of GPU telemetry against electrical measurements at the slot and all auxiliary inputs. Candidates include Quarch, Powenetics, NVIDIA PCAT and Yokogawa. This work is unfunded. No external calibration result is claimed.

## Research at a Glance

| Evidence | What it covers |
|---|---|
| Historical research | RTX 3090, H200, B300 and MI300X studies of startup, serving, memory and failures. There is no verified lifetime total here. |
| [Audited selection](docs/research-progress.md#counting-the-research-subset) | **6 leases · 3 accelerator types · 2 checkpoints · 7 workload labels**. The inventory separates 70 window records from 100 request records and 72 CPU-only process trials. |
| [Public replay](examples/traffic) | One pinned synthetic burst fixture. Additional [failure](docs/gpu-failure-intelligence.md), [kernel](docs/kernel.md) and [sensor](docs/gpu-dvfs-observatory.md) examples have distinct boundaries. None certifies a physical measurement. |

Of the 70 audited windows, **37 had internally consistent energy observations, 25 were invalid and 8 unavailable**. Consistency alone says nothing about answer quality. The [counting rules](docs/research-progress.md#counting-the-research-subset) separate these statuses from execution verdicts.

<a id="what-weve-discovered"></a>

## Research Findings

We started by measuring electricity per answer. That measure rewards fast wrong answers unless we check the work. It also hides when a scheduler moves costs into a queue or when the meter misses part of a run.

**Historical observations · restricted evidence.** Each row answers a different question. Do not rank devices across these studies. The [evidence guide](docs/research-progress.md#five-research-findings) separates each observation from the public checks you can run.

| Question | Observation and decision |
|---|---|
| When does idle time matter? | [RTX 3090](#findings-from-gpu-inference-lab) spacing raised board energy per completed answer by 9.1% versus back-to-back arrivals. Bursts reduced that cost but followers waited. Compare the whole window and user latency together. |
| Can faster verification change output? | On [two MI300X prompts](#findings-from-gpu-inference-lab), parallel draft verification changed a close token choice. Serial checks restored exact output at a throughput cost. Check token IDs before celebrating speed. |
| What does a decode step cost? | [H200 ENERGY-07](docs/research-progress.md#phase-boundaries) separated full prompt processing from one fixed-depth decode step. Prompt energy exceeded single-step energy on that placement. Neither unit prices a complete answer. |
| Does buffer reuse remove all setup cost? | [Host initialization](docs/research-progress.md#memory-placement) varied with CPU thread count in H200 tests. Time setup and restoration separately before attributing a delay to GPU memory. |
| When should we withhold a comparison? | [H200 ENERGY-06](docs/research-progress.md#an-incomplete-comparison) lost required diagnostic coverage before completing both orders. Successful early windows could not rescue the comparison. |

## Research mission

How much energy does a **useful** answer cost, and what would improve it? A task needs an oracle and a deadline. A joule needs a measurement boundary. To explain a change, we also need to know what happened in the queue, in memory and on the device.

~~~mermaid
flowchart TD
  A["Frozen tasks · oracle · deadlines"] --> B["Inference execution · CPU fixture"]
  B --> C["EnergyEval · quality and latency"]
  C --> D["Gross energy and failed work"]
  D --> E["Evidence bundle and independent replay"]
  O["GPU Observatory · limited hardware validation"] -.-> D
  K["Kernel and memory studies · experimental"] -.-> E
  E --> R["Research Intelligence · offline diagnosis"]
  R -.-> T["Digital Twin · blocked on validation"]
  R -.-> P["EnergyPilot · planned recommendations"]
~~~

Solid arrows show the CPU path, including a separate [diagnosis command](docs/autonomous-research.md). Dotted arrows require additional evidence or future integration. The [architecture guide](docs/platform-architecture.md) explains which data can be combined. The [capability map](docs/product-capabilities.md) lists limits. The 100× ambition is a research target. No autonomous device control runs here.

## Research Applications

| Audience | Potential use | Evidence needed before a decision |
|---|---|---|
| Model developers | Compare two revisions on useful answers per joule | Frozen task families, held-out quality checks and matched service constraints |
| Infrastructure operators | Check a scheduler before rollout | Complete arrivals, failures, retries, idle periods and billing boundaries |
| Accelerator designers | Investigate a memory bottleneck | Phase markers, supported traffic counters and measured profiler overhead |

## Technical capabilities

| Component | What you can do here |
|---|---|
| Inference engine | Run the compact BF16 Qwen3 decoder with continuous batching, packed prefill, reusable KV slots and Triton kernels. |
| Local benchmark harness | Submit one prompt per line as a burst and measure aggregate output tokens/s, median time to first token and the p99 inter-token gap at the caller. |
| Board telemetry | On a supported NVIDIA GPU, enable NVML counter reads around the burst to report GPU-board joules, mean watts and joules per completed answer. |
| Research methods | Use the publications to design matched comparisons and assess output parity, energy attribution and useful-answer criteria. The traffic CLI grades exact answers and service deadlines. The legacy burst CLI reports completion. |


## GPU Hardware Research Tools

[GPU DVFS Observatory](docs/gpu-dvfs-observatory.md) records clocks, power, temperature and operating state through NVIDIA NVML and AMD SMI. Sensor availability depends on the device and driver. Each value carries its native API status, unit and read interval. [CLI and synthetic example](tools/gpu-dvfs-observatory/README.md).

## Contribute

See [installation, test commands and review guidance](CONTRIBUTING.md). Start with the [traffic tests](tests) or [Observatory adapter tests](tools/gpu-dvfs-observatory/README.md). A small synthetic example that exposes a missed deadline or an unavailable sensor makes a useful regression test. Include the expected result and remove identifying data. See the [MIT license](LICENSE).

Memory and HBM manufacturers, GPU clouds, server builders, infrastructure software teams and academic groups can help test which observations transfer across systems.

## Research publications

For a first review, try [the five outcome categories](docs/autonomous-research.md), [overlapping events](docs/kernel.md) or [the limits of learning from human feedback](docs/autonomous-research.md#learning-readiness). The [inference energy series](docs/publications/README.md) covers board telemetry, useful-answer metrics, phase attribution, intermittent traffic, caching, verification, and datasets for accelerator design.

## Findings from GPU Inference Lab

These are historical summaries. The open benchmark demonstrates the arrival patterns with a different workload. Its synthetic results cannot verify the historical measurements.

The figures below come from two studies in the private research program. The second uses a different runtime. Comparing their speeds would mix hardware, models and workloads.

### RTX 3090 · What does idle time cost?

![Median GPU-board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, and 296.4 in bursts.](docs/traffic-energy.png)

A warmed Qwen3-0.6B worker answered the same nine requests in each 18-second window. Every answer reached 128 tokens and matched its control. Sending one request every two seconds used **9.1% more board energy per answer** than sending them back-to-back, with the idle tail included. Grouping three requests every six seconds brought energy close to the back-to-back result, but queued followers waited a median **612 ms** for their first token. Each schedule ran three times on one board.

### MI300X · When does speculative decoding change an answer?

![Code throughput in the instrumented MI300X experiment: target only 222.1 tok/s, GPU drafting 151.7, and GPU drafting with serial verification 97.6.](docs/verification-speed.png)

In a separate llama.cpp experiment, we used a quantized Qwen2.5-7B target and a 0.5B drafter. At code token 205 and prose token 133, two next-token scores were close enough that verifying several draft positions together reversed their ranking. Verifying one position at a time restored the target-only scores. Across CPU and GPU drafting, **all 12 patched answers matched all 512 target-only tokens**. Default verification matched 0 of 12. The graph shows the code prompt with GPU drafting, using medians from three instrumented runs. The exactness result covers these two prompts.

## Research roadmap

The [traffic benchmark](docs/traffic.md) and [independent example audit](tools/audit_traffic.py) are executable. Next steps are [vendor validation](tools/gpu-dvfs-observatory/VALIDATION.md), a rights-cleared physical evidence bundle, and independent replication. See the [roadmap](docs/research-roadmap.md) for open questions.

## Work With the Lab

For an evaluation study, replication or cross-hardware collaboration, [open a research discussion as an issue](https://github.com/manishklach/ai-inference-energy-lab/issues/new). Describe the decision, workload, hardware and what result would change your mind. Use public examples only.

## Private evidence and access requests

The private program includes RTX 3090, H200, B300 and MI300X experiments. Depending on the study, it includes benchmark manifests and controls, evaluation prompts, token IDs and delivery timestamps, sampled power and energy counters, runtime and debug logs, and correctness verifiers. For the MI300X study, for example, the lab retains the full next-token score vectors, the verifier patch, and the checksums needed to audit the result.

To request data, open a public issue describing the hardware, workload, and measurements you are interested in. A short description is enough. Keep proprietary prompts and datasets out of the issue. [Request research data](https://github.com/manishklach/ai-inference-energy-lab/issues/new?title=Research%20data%20request)

## Run on an NVIDIA GPU

Model weights are downloaded from the pinned Qwen checkpoint on first use. Use Linux x86-64, Python 3.12, a CUDA 12.8 compatible driver, and an Ampere or newer GPU with enough memory for the model and KV slots. In a virtual environment run:

```sh
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cu128
python -m pip install transformers==4.57.6 tokenizers==0.22.2
python -m pip install 'https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/flash_attn-2.8.3+cu12torch2.8cxx11abiTRUE-cp312-cp312-linux_x86_64.whl'
python harness.py --model-size 0.6B --capacity 4 --max-tokens 64 --board-energy < /path/to/your/prompts.txt
```

The FlashAttention wheel targets CPython 3.12 and PyTorch 2.8 with the C++11 ABI. The optional 8B checkpoint requires more GPU memory. Reduce capacity or shorten prompts if KV allocation exceeds available memory.

## Read the output

The harness prints aggregate JSON to stdout. Elapsed time starts at burst admission after tokenization and model initialization and ends when the worker returns the last event. First-token and inter-token timings use the local engine caller's clock. EOS ends a request and is excluded from emitted-token counts. The p99 gap uses nearest rank across within-request gaps. Single-token streams contribute no gaps.

With `--board-energy`, NVML measures cumulative GPU-board joules around the burst. The harness reports joules per completed answer and average board watts. Run on an otherwise idle device. Board telemetry excludes CPU and facility power. Redirect stdout outside the checkout to retain your results locally.

The code is MIT licensed. Model weights and third-party packages carry their respective licenses. [How to cite a run](CONTRIBUTING.md#citing-a-result).

[Replay overlapping GPU kernel events on CPU](docs/kernel.md) using a synthetic fixture.
