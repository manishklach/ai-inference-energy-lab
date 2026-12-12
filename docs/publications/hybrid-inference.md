# Evaluating Hybrid AI Models for Energy-Efficient Inference

Does a hybrid decoder deliver more acceptable answers for the same energy
budget when the context grows? A model diagram alone cannot answer that
question. The benchmark needs to expose where time and energy are spent
and whether the answer is useful.

## Three distinct kinds of state

Consider [NVIDIA's Nano 4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16)
and [Nano 30B-A3B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16).
Their published configurations illustrate why a model name is an incomplete
description of serving cost.

- A conventional full attention layer retains keys and values. For a
  single sequence, uncompressed cache storage is approximately twice
  the product of cached positions, KV heads, head width and bytes per element
  per layer. Sliding windows, quantization and shared prefixes can change it.
- A recurrent state-space layer carries a state forward during incremental
  decoding. Fixed state size for that recurrence does not imply that the
  whole model has constant memory or that prompt processing is free.
- In a mixture of experts, routing determines which experts participate.
  A small active subset can coexist with a large resident weight set.
  Kernel grouping, routing imbalance and offload can dominate service time.

See the [Mamba-2 paper](https://arxiv.org/abs/2405.21060) for the
state-space formulation. Vendor model descriptions specify architecture.
They do not establish how a particular deployment performs.

## Design an experiment that could disprove the hypothesis

Freeze a prompt corpus and a task-level grader. For a record lookup,
require a valid typed answer and the correct record. Reject a truncated
answer even when its prefix looks plausible. Different tokenizers can
encode equivalent answers differently. Report realized input and output
lengths and preserve rendered prompts separately from source tasks.

| Intervention | Hold fixed | Diagnostic |
|---|---|---|
| Append distractors before the relevant record | Output schema and target | First response time, accuracy, allocation |
| Extend a required sequence | Input and decoding settings | Decode gaps and completion |
| Increase simultaneous arrivals | Prompt mix and cache state | Queue wait, tail latency, energy per qualified answer |
| Change runtime | Weights, hardware and traffic | Kernel availability, offload, fallback events |

Measure arrival, dispatch, first visible output and terminal completion
on the same clock. Separate client queuing from model execution. One
streaming update can hold multiple tokens. Preserve its boundary instead
of inventing individual timestamps. For phase-level claims, require
independent phase boundaries and a meter with adequate temporal resolution.

## An illustrative crossover

All values below are synthetic. Assume two configurations process the
same 40 tasks in each row, including all failed work in the measured window.

| Context | Configuration | Board energy | Qualified | Board J / qualified |
|---|---|---:|---:|---:|
| Short | A | 400 J | 40 | 10 |
| Short | B | 360 J | 30 | 12 |
| Long | A | 900 J | 36 | 25 |
| Long | B | 760 J | 38 | 20 |

At short context B consumes fewer total joules but costs more per
acceptable result. At long context B has the lower ratio. Even the second
row pair does not identify an architectural cause. Measure resident memory,
cache state, kernel traces and transfer volume before attributing the
change. Allocation size alone does not measure bandwidth.

## Evidence required before recommending a change

1. Confirm the actual device, successful GPU computation and runtime
   placement. A driver listing cannot establish successful inference.
2. Collect raw energy endpoints and sampled power with timestamps,
   units, scope and native errors. Count each overlapping service window
   once. Withhold ratios when coverage is inadequate or no task qualifies.
3. Repeat matched windows in balanced order. Estimate uncertainty from
   independent windows, preserving failed attempts. Keep cold starts
   separate from warmed operation.
4. Pin model, tokenizer, runtime image, settings, workload and grader.
   Verify the signed evidence and regenerate metrics on a separate host.
   Reproduction of an arithmetic result cannot establish sensor calibration.

A useful next question is whether an apparent long-context advantage
persists when both systems meet the same latency and quality contract.
See [measurement windows](board-energy.md), [phase attribution](phase-energy.md)
and [independent verification](verification.md).
