# GPU Inference Engine

A compact BF16 Qwen3 decoder with continuous batching, packed prefill, reusable KV slots, and Triton kernels. The local harness accepts one plain-text prompt per line and submits them together. Model weights are downloaded from the pinned Qwen checkpoint on first use.

## Research data and access requests

Alongside this public engine and harness, we maintain a private research repository of inference traces, benchmarks, and evaluations from experiments on the RTX 3090, H200, and AMD MI300X. The collection includes per-token timestamps and output IDs, throughput, time to first token, inter-token gaps, and token-level correctness checks. Energy experiments also record GPU-board power in watts and energy in joules, including idle and active energy and joules per completed answer. Available measurements vary by experiment.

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
