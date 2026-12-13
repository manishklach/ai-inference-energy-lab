# AI Inference Energy Lab

We are building a scientific platform for measuring and improving useful intelligence per joule. This candidate verifies synthetic traffic, qualification and kernel interval accounting on CPU. Physical phase attribution and adaptive control remain research questions.

[Architecture](docs/platform-architecture.md) · [Capabilities](docs/product-capabilities.md) · [Product roadmap](docs/product-roadmap.md) · [Strategy](docs/product-strategy.md) · [Diagnose the fixture](docs/autonomous-research.md) · [Evidence lifecycle](docs/scientific-data-platform.md)

**[Run the public benchmark and independently verify its evidence](docs/traffic.md)** | [Inspect the CPU fixture](examples/traffic)

## How We Evaluate Useful Intelligence

Define success for the application, validate the evaluator against independent human judgments and keep uncertainty visible. Report task quality and service separately from energy. Each comparison should be reproducible from its contract and evidence.

[Scientific principles](docs/evaluation-principles.md) | [Methodology and synthetic example](docs/evaluation-methodology.md)

[Which inference traces belong in a training set?](docs/publications/scientific-training.md)

[Execution assurance and synthetic CPU controls](docs/publications/execution-assurance.md)

[Research release candidate and CPU walkthrough](docs/research-release.md)

[Platform guide and CPU example](docs/platform.md) | [Memory traffic](docs/publications/memory-boundaries.md) | [When predictions should abstain](docs/publications/prediction-boundaries.md)

[Choose an evaluation method](docs/publications/README.md#evaluation-workflows) · [Check a synthetic capture on CPU](tools/gpu-dvfs-observatory/README.md#offline-coverage)

How many GPU-board joules does it take to deliver an answer that meets a quality and latency target? This public research program studies that question through real-GPU inference benchmarks, power measurement, independent verification, and hardware-aware optimization.

[Research progress](docs/research-progress.md) | [Methods by question](docs/publications/README.md#methods-by-research-question) | [Dataset guides](docs/research-datasets.md) | [Research questions](docs/research-roadmap.md)

To assess a deployment, [define qualified work](docs/publications/intelligence-per-watt.md), [check the meter](docs/publications/counter-replay.md) and [compare the eligible trade-offs](docs/publications/open-model-frontiers.md). These articles use illustrative examples. The runnable harness and the methods have different evidence requirements.

### How to interpret an incomplete benchmark

[Identify the last verified execution stage](docs/publications/deployment-failure-boundaries.md) before comparing models or hardware. A worked example shows how deployment reliability, answer accuracy and on-time completion use different denominators. It also shows when missing startup energy prevents a whole-run comparison.

## Research mission

An efficiency claim should identify the work delivered, the energy boundary, and the conditions under which the comparison holds. We study how batching, cache reuse and idle time affect those quantities. The public engine provides a runnable starting point. The research publications explain how to design controls, check outputs and interpret measurements across workloads.

## Run the CPU benchmark

With Python 3.10+ in a clean virtual environment, run these commands once from the repository root.

~~~sh
python -m pip install .
energy-bench freeze bursts plan.json
energy-bench run plan.json trial
python -I tools/audit_traffic.py trial
~~~

Expect **3 of 9 qualified** and **60 simulated joules per qualified answer**. This tests the evidence pipeline using invented timings and power. [Release candidate and hardware limits](docs/RELEASE-0.2.0rc1.md).

## Technical capabilities

| Component | What you can do here |
|---|---|
| Inference engine | Run the compact BF16 Qwen3 decoder with continuous batching, packed prefill, reusable KV slots and Triton kernels. |
| Local benchmark harness | Submit one prompt per line as a burst and measure aggregate output tokens/s, median time to first token and the p99 inter-token gap at the caller. |
| Board telemetry | On a supported NVIDIA GPU, enable NVML counter reads around the burst to report GPU-board joules, mean watts and joules per completed answer. |
| Research methods | Use the publications to design matched comparisons and assess output parity, energy attribution and useful-answer criteria. The traffic CLI grades exact answers and service deadlines. The legacy burst CLI reports completion. |


## GPU Hardware Research Tools

[GPU DVFS Observatory](docs/gpu-dvfs-observatory.md) records clocks, power, temperature and operating state through NVIDIA NVML and AMD SMI. Each value carries its native API status, unit and read interval. [CLI and synthetic example](tools/gpu-dvfs-observatory/README.md).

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
