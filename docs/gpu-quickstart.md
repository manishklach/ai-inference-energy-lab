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

## Compatibility and disclosure

The released [command](../harness.py) and the installed `qwen-burst` entry point both use `harness.main`. They read one nonempty prompt per line. The [package manifest](../pyproject.toml) ships all three modules below. The [synthetic verification kit](../verification/README.md) runs without them.

| Published module | Role in the command above | What a reader can check |
|---|---|---|
| [qwen_compact.py](../qwen_compact.py) | The harness builds `CompactQwen` for the selected checkpoint. | Inspect how the engine returns token events. Model weights are a separate download. |
| [qwen_kernels.py](../qwen_kernels.py) | The harness selects the fused path, which imports these Triton kernels. | Inspect the source. CPU replay cannot establish numerical parity, throughput or energy on a GPU. |
| [prefix_cache.py](../prefix_cache.py) | Caching is off by default. A positive `--prefix-length` opts in and `--prefix-capacity` sets the entry limit. | The [CPU tests](../tests/test_traffic.py) exercise cache behavior. A hit count alone cannot establish a board energy saving. |

Run `python harness.py --help` from the checkout or `qwen-burst --help` after installation to inspect the interface without loading weights. The public command exposes timing and optional telemetry. It supplies neither the original prompts nor physical captures for the historical studies.

## Read the output

The harness prints aggregate JSON to stdout. Elapsed time starts at burst admission after tokenization and model initialization and ends when the worker returns the last event. First-token and inter-token timings use the local engine caller's clock. EOS ends a request and is excluded from emitted-token counts. The p99 gap uses nearest rank across within-request gaps. Single-token streams contribute no gaps.

With `--board-energy`, the harness checks the device UUID, cumulative NVML counter and sampled power integral over the counter interval. A valid delta supplies gross board joules. Average watts divide that delta by the actual counter interval in seconds. The stepped adapter must supply positive, finite joule and watt summaries within **0.0000005 J or W** of those values for six-decimal display rounding. This allowance has no bearing on sensor accuracy or the separate 10% integral check.

A conflicting summary, missing identity, counter reset or invalid sampling withholds board totals, average watts and efficiency ratios. Inspect `board_observation` and `measurement` for the raw return and verdict. Completed answers and their timing remain available.

**Per completion** divides observed board joules by all completed answers. **Per qualified answer** divides eligible window joules by correct, timely answers only. The generic burst CLI has no task oracle, so it cannot establish JQA. For `aggregate_jqa`, supply comparable, disjoint windows. A rejected window withholds the group result. The [coding example](../examples/coding) counts nested board energy once within the whole task.

Run on an otherwise idle device. Board telemetry excludes CPU and facility power. Redirect stdout outside the checkout to retain your results locally.

The code is MIT licensed. Model weights and third-party packages carry their respective licenses. [How to cite a run](../CONTRIBUTING.md#citing-a-result).

[Replay overlapping GPU kernel events on CPU](kernel.md) using a synthetic fixture.
