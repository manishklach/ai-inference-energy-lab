# AI Inference Power & Energy Lab

**More Intelligence per Watt**

An open-source research platform for measuring how models, inference systems and accelerators turn electricity into **correct answers delivered on time**. A faster run can miss deadlines or change an answer. We count the energy spent on failures and idle time, too.

[Run the benchmark](#run-the-cpu-benchmark) · [Findings](#findings-from-gpu-inference-lab) · [Architecture](docs/platform-architecture.md) · [Tools](#technical-capabilities) · [Roadmap](docs/product-roadmap.md) · [Contribute](#contribute)

## Who Is This Research For?

| Audience | Decision | Where to start |
|---|---|---|
| AI labs and model developers | Does a model change preserve quality at the same deadline? | [EnergyEval qualification](docs/traffic.md) · [Human review](docs/product-roadmap.md#human-feedback--learning-promotion-gates) |
| Inference providers and GPU operators | Does batching save energy once idle time, queues and retries count? | [Scheduling](#findings-from-gpu-inference-lab) · [Failure replay](docs/gpu-failure-intelligence.md) |
| Semiconductor and accelerator designers | Can timing distinguish kernel overlap from time waiting for memory? | [Kernel replay](docs/kernel.md) · [Memory evidence](docs/publications/memory-boundaries.md) |

## Run the CPU benchmark

**No GPU, credentials or model download required.** From the repository root in a fresh Python 3.10+ virtual environment, replay a synthetic burst and check it with a second implementation.

~~~sh
python -m pip install .
energy-bench freeze bursts plan.json
energy-bench run plan.json trial
python -I tools/audit_traffic.py trial
~~~

Expect **3 of 9 qualified** and **60 simulated joules per qualified answer**. This tests the evidence pipeline using invented timings and power. [Release notes and hardware limits](docs/RELEASE-0.2.1.md).

![Synthetic request counts. Three qualified, five late only, one incorrect and late.](docs/qualification.svg)

The full 18-second window includes idle time. Divide 180 simulated joules by the three qualifying answers. The other six still contribute to the energy bill.

| Goal | Start here |
|---|---|
| Reproduce a result | [Traffic contract](docs/traffic.md) · [Frozen evidence](examples/traffic) · [Offline diagnosis](docs/autonomous-research.md) |
| Define useful work | [Evaluation principles](docs/evaluation-principles.md) · [Grading example](docs/evaluation-methodology.md) · [Choose a method](docs/publications/README.md#evaluation-workflows) |
| Inspect telemetry | [Observatory](tools/gpu-dvfs-observatory/README.md#offline-coverage) · [Counter replay](docs/publications/counter-replay.md) · [Kernel intervals](docs/kernel.md) |
| Investigate performance | [Startup failures](docs/publications/deployment-failure-boundaries.md) · [Memory traffic](docs/publications/memory-boundaries.md) · [Trade-offs](docs/publications/open-model-frontiers.md) |
| Audit evidence | [Dataset guides](docs/research-datasets.md) · [Execution assurance](docs/publications/execution-assurance.md) · [Training eligibility](docs/publications/scientific-training.md) · [Evidence lifecycle](docs/scientific-data-platform.md) |
| Explore the research program | [Platform](docs/platform.md) · [Architecture](docs/platform-architecture.md) · [Capabilities](docs/product-capabilities.md) · [Research roadmap](docs/research-roadmap.md) · [Product roadmap](docs/product-roadmap.md) · [Strategy](docs/product-strategy.md) |

## Research at a Glance

An [audited subset](docs/research-progress.md#counting-the-research-subset) covers six GPU leases across three accelerator types. The [historical summaries](#findings-from-gpu-inference-lab) explain how scheduling and numerical correctness changed the result. The CPU example reproduces the accounting method with synthetic data.

## Platform examples and limits

| Question | Evidence or guide | Limit |
|---|---|---|
| Which requests qualified? | [Run the traffic benchmark](#run-the-cpu-benchmark) and [inspect the five outcome categories](docs/autonomous-research.md) | Synthetic timings and power |
| How much time did overlapping GPU events occupy? | [Replay the pinned example](docs/kernel.md) | Interval union only. The v0.2.0 source archive omitted this fixture. |
| How do the components fit together? | [Architecture](docs/platform-architecture.md) and [capability evidence](docs/product-capabilities.md) | Proposed interfaces are labeled separately |
| What would justify learning from feedback? | [Human review gates](docs/product-roadmap.md#human-feedback--learning-promotion-gates) and [learning readiness](docs/autonomous-research.md#learning-readiness) | Rule-based diagnosis does not update a policy |

## Research mission

We study how batching, memory reuse and idle time affect useful work per joule. EnergyEval defines the evaluation problem. EnergyPilot explores how a policy might use that evidence. The [decision exercise](docs/research-release.md) shows why a lower energy reading can still fail a service requirement. The 100× goal is a research ambition. This release makes no autonomous hardware changes.

```mermaid
flowchart LR
  G[GPU Observatory] --> E[EnergyEval]
  K[Kernel intervals] --> E
  E --> S[Scientific Data / replay bundles]
  M[Memory Intelligence] -.-> E
  S -.-> R[Research Intelligence]
  S -.-> D[Digital Twin]
  R -.-> P[EnergyPilot]
  D -.-> P
```

Solid lines show available building blocks. Connectors may require manual export. Dotted lines show research directions. [See implementation status](docs/product-capabilities.md). No autonomous production control ships here.

## Technical capabilities

| Component | What you can do here |
|---|---|
| Inference engine | Run the compact BF16 Qwen3 decoder with continuous batching, packed prefill, reusable KV slots and Triton kernels. |
| Local benchmark harness | Submit one prompt per line as a burst and measure aggregate output tokens/s, median time to first token and the p99 inter-token gap at the caller. |
| Board telemetry | On a supported NVIDIA GPU, enable NVML counter reads around the burst to report GPU-board joules, mean watts and joules per completed answer. |
| Research methods | Use the publications to design matched comparisons and assess output parity, energy attribution and useful-answer criteria. The traffic CLI grades exact answers and service deadlines. The legacy burst CLI reports completion. |


## GPU Hardware Research Tools

[GPU DVFS Observatory](docs/gpu-dvfs-observatory.md) records clocks, power, temperature and operating state through NVIDIA NVML and AMD SMI. Each value carries its native API status, unit and read interval. [CLI and synthetic example](tools/gpu-dvfs-observatory/README.md).

## Contribute

Start with the [traffic tests](tests) or [Observatory adapter tests](tools/gpu-dvfs-observatory/README.md). A small synthetic example that exposes a missed deadline or an unavailable sensor makes a useful regression test. Include the expected result and remove identifying data. See the [MIT license](LICENSE).

Memory and HBM manufacturers, GPU clouds, server builders, infrastructure software teams and academic groups can help test which observations transfer across systems.

## Research publications

The [inference energy series](docs/publications/README.md) covers board telemetry, useful-answer metrics, phase attribution, intermittent traffic, caching, verification, and datasets for accelerator design.

## Findings from GPU Inference Lab

These are historical summaries. The open benchmark demonstrates the arrival patterns with a different workload. Its synthetic results cannot verify the historical measurements.

GPU Inference Lab is the private research project behind this engine. It also studies other inference runtimes. Two experiments illustrate why we measure energy, streaming latency, and output correctness together.

### RTX 3090 · What does idle time cost?

![Median GPU-board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, and 296.4 in bursts.](docs/traffic-energy.png)

A warmed Qwen3-0.6B worker answered the same nine requests in each 18-second window. Every answer reached 128 tokens and matched its control. Sending one request every two seconds used **9.1% more board energy per answer** than sending them back-to-back, with the idle tail included. Grouping three requests every six seconds brought energy close to the back-to-back result, but queued followers waited a median **612 ms** for their first token. Each schedule ran three times on one board.

### MI300X · When does speculative decoding change an answer?

![Code throughput in the instrumented MI300X experiment: target only 222.1 tok/s, GPU drafting 151.7, and GPU drafting with serial verification 97.6.](docs/verification-speed.png)

In a separate llama.cpp experiment, we used a quantized Qwen2.5-7B target and a 0.5B drafter. At code token 205 and prose token 133, two next-token scores were close enough that verifying several draft positions together reversed their ranking. Verifying one position at a time restored the target-only scores. Across CPU and GPU drafting, **all 12 patched answers matched all 512 target-only tokens**; default verification matched 0 of 12. The graph shows the code prompt with GPU drafting, using medians from three instrumented runs. The exactness result covers these two prompts.

## Research roadmap

The [traffic benchmark](docs/traffic.md) and [independent example audit](tools/audit_traffic.py) are executable. Next steps are [vendor validation](tools/gpu-dvfs-observatory/VALIDATION.md), a rights-cleared physical evidence bundle, and independent replication. See the [roadmap](docs/research-roadmap.md) for open questions.

## Private evidence and access requests

The private collection spans RTX 3090, H200, MI300X, and MI350X experiments. Depending on the study, it includes benchmark manifests and controls, evaluation prompts, token IDs and delivery timestamps, sampled power and energy counters, runtime and debug logs, and correctness verifiers. For the MI300X study, for example, the lab retains the full next-token score vectors, the verifier patch, and the checksums needed to audit the result.

To request data, open a public issue describing the hardware, workload, and measurements you are interested in. A short description is enough; keep proprietary prompts and datasets out of the issue. [Request research data](https://github.com/manishklach/ai-inference-energy-lab/issues/new?title=Research%20data%20request)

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

The code is MIT licensed. Model weights and third-party packages carry their respective licenses.

[Replay overlapping GPU kernel events on CPU](docs/kernel.md) using a synthetic fixture.
