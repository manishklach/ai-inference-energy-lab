# Optional NVIDIA burst harness

After installation run `python -I tools/step_demo.py steps.json` followed by `python -I tools/audit_step.py steps.json`. See [scheduled stepping](traffic.md#scheduled-stepping) for optional timing controls. The scheduled GPU path awaits hardware validation. The following example uses default burst mode.

Run from the [repository root](../README.md) after installing the package. Model weights are downloaded from the pinned Qwen checkpoint on first use. Use Linux x86-64, Python 3.12, a CUDA 12.8 compatible driver, and an Ampere or newer GPU with enough memory for the model and KV slots. In a virtual environment run:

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

The code is MIT licensed. Model weights and third-party packages carry their respective licenses. [How to cite a run](../CONTRIBUTING.md#citing-a-result).

[Replay overlapping GPU kernel events on CPU](kernel.md) using a synthetic fixture.
