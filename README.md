# GPU Inference Engine

A compact BF16 Qwen3 decoder with continuous batching, packed prefill, reusable KV slots, and Triton kernels. The local harness accepts one plain-text prompt per line and submits them together. Model weights are downloaded from the pinned Qwen checkpoint on first use.

## Research publications

The [inference energy series](docs/publications/README.md) covers board telemetry, useful-answer metrics, phase attribution, intermittent traffic, caching, verification, and datasets for accelerator design.

## Findings from GPU Inference Lab

GPU Inference Lab is the private research project behind this engine. It also studies other inference runtimes. Two experiments illustrate why we measure energy, streaming latency, and output correctness together.

### RTX 3090 · What does idle time cost?

![Median GPU-board joules per completed answer: 291.9 back-to-back, 318.4 evenly spaced, and 296.4 in bursts.](docs/traffic-energy.png)

A warmed Qwen3-0.6B worker answered the same nine requests in each 18-second window. Every answer reached 128 tokens and matched its control. Sending one request every two seconds used **9.1% more board energy per answer** than sending them back-to-back, with the idle tail included. Grouping three requests every six seconds brought energy close to the back-to-back result, but queued followers waited a median **612 ms** for their first token. Each schedule ran three times on one board.

### MI300X · When does speculative decoding change an answer?

![Code throughput in the instrumented MI300X experiment: target only 222.1 tok/s, GPU drafting 151.7, and GPU drafting with serial verification 97.6.](docs/verification-speed.png)

In a separate llama.cpp experiment, we used a quantized Qwen2.5-7B target and a 0.5B drafter. At code token 205 and prose token 133, two next-token scores were close enough that verifying several draft positions together reversed their ranking. Verifying one position at a time restored the target-only scores. Across CPU and GPU drafting, **all 12 patched answers matched all 512 target-only tokens**; default verification matched 0 of 12. The graph shows the code prompt with GPU drafting, using medians from three instrumented runs. The exactness result covers these two prompts.

## Private evidence and access requests

The private collection spans RTX 3090, H200, MI300X, and MI350X experiments. Depending on the study, it includes benchmark manifests and controls, evaluation prompts, token IDs and delivery timestamps, sampled power and energy counters, runtime and debug logs, and correctness verifiers. For the MI300X study, for example, the lab retains the full next-token score vectors, the verifier patch, and the checksums needed to audit the result.

To request data, open a public issue describing the hardware, workload, and measurements you are interested in. A short description is enough; keep proprietary prompts and datasets out of the issue. [Request research data](https://github.com/manishklach/gpu-inference-engine/issues/new?title=Research%20data%20request)

## Run on an NVIDIA GPU

Use Linux x86-64, Python 3.12, a CUDA 12.8 compatible driver, and an Ampere or newer GPU with enough memory for the model and KV slots. In a virtual environment run:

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
