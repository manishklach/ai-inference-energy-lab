# RTX-PUBLIC-01 · What does request spacing cost?

**Public protocols and software.** Physical evidence for these two protocols is unavailable for [public verification](physical-review.md). This experiment asks whether batching arrivals reduces gross board joules per qualified answer relative to even spacing, and what happens to time to first token (TTFT). It uses the public [traffic contract](traffic.md). It cannot reproduce historical measurements made with different prompts or generation rules.

## Frozen comparison

Use one exclusive NVIDIA GeForce RTX 3090 (24 GB), no other compute workload, no power or clock changes. Use one Linux host and the same GPU UUID and driver throughout. Keep the raw identity private. Check the provider allocation and CUDA-visible board before execution. Stop on unexpected activity, device changes or insufficient time to export.

Each cell below is a fresh process with one greeting and two seconds of rest before the window. This warmup does not guarantee thermal equilibrium. Each schedule occupies each ordinal position once. Adjacent-window effects and host drift can remain.

| Block | First | Second | Third |
|---|---|---|---|
| 1 | Back-to-back | Even | Bursts |
| 2 | Even | Bursts | Back-to-back |
| 3 | Bursts | Back-to-back | Even |

- Qwen/Qwen3-0.6B BF16 at `c1899de289a04d12100db370d81485cdf75e47ca`. Use its pinned tokenizer, chat template with thinking disabled, greedy decoding, capacity one and 128-token limit. The [verifier](../tools/audit_rtx3090.py) pins each plan and all prompt token IDs independently.
- Each window offers nine ordered sums (2+3, 4+4, 1+6 repeated three times). Back-to-back releases after completion. Even releases every two seconds. Bursts release three together at 0, 6 and 12 seconds. One FIFO worker serves all. Keep the full 18 seconds including idle time. Drain all requests. A drain overrun disqualifies the window.
- Qualification requires exactly the correct digit token followed by EOS, TTFT ≤500 ms and completion ≤1,000 ms from due time. Late or wrong answers still consume energy. Preserve every event. Failed or cancelled work invalidates the comparison. No replacement windows.
- The [NVML adapter](../board_energy.py) reads cumulative board mJ at the endpoints and polls power at a requested 20 ms interval. Retain call entry, exit, midpoint, mW and status. Match CUDA and NVML UUIDs. Require increasing counter, meter enclosure with combined edge slack ≤2%, positive successful samples bracketing both endpoints, at least two inside and no midpoint gap over 250 ms. Clip and linearly interpolate at boundaries. Reject if absolute integral disagreement exceeds 10% of counter energy.
- Gross J = counter delta / 1,000. Divide by qualifying answers only when positive. Report tail integral separately without subtracting or adding it. No CPU, facility, isolated kernel or per-request attribution. Shared onboard sensors can agree while biased.
- Primary descriptive result is median window J/qualified for each schedule. Inspect all three within-block burst minus even differences and the back-to-back control, gross J, counts and TTFT by request including followers. A zero denominator withholds the schedule efficiency median. Never pool requests as independent replicas. No fleet ranking, causal claim or significance test from one allocation.

## CPU rehearsal

Use Python 3.10+ from the checkout root. No vendor libraries or credentials are needed.

~~~sh
python -m pip install .
python -m unittest discover -s tests -p test_rtx3090.py -v
~~~

Tests generate temporary artificial sensor-shaped controls and run the standalone verifier in an isolated interpreter. They test arithmetic and rejection behavior. No CPU fixture constitutes evidence of a GPU run.

## Capture on separately authorized hardware

Use a clean Git checkout of the reviewed commit, Linux x86-64 and a clean CPython 3.12 environment. Install the [pinned NVIDIA dependencies](../README.md#run-on-an-nvidia-gpu) through the FlashAttention installation step, including PyTorch 2.8.0+cu128, Triton 3.4.0, Transformers 4.57.6, tokenizers 0.22.2 and FlashAttention 2.8.3. Require an appropriate NVIDIA driver, working NVML and nvidia-smi. Run from the root. Use a fresh private output path outside the checkout.

~~~sh
python -m pip install .
python -m pip check
python -I tools/capture_rtx3090.py /private/rtx-public-01
~~~

The [worker](../tools/capture_rtx3090.py) checks installed engine sources, executes the existing metered CLI once per cell and stops on failure. Archive controller stdout and stderr separately, including the review index pin and private inventory pin. Preserve environment metadata, plans, original manifests, logs, partial files and any stop record. Export incrementally to private storage and check SHA-256 from a second machine. An interrupted process may lack a final inventory. Preserve partial files as incomplete. No cloud allocation, export transport, lease enforcement or termination is performed by this script.

Before rental, require an independently enforced expiry, controller deadline with export and deletion reserve, verified private transfer, sufficient disk and explicit all-in spending authorization. Delete on failure or completion, confirm absence through provider readback and retain billing evidence privately. Never wait on publication while a machine is running.

## Independent replay and disclosure

Only a complete run produces a review index. Each numbered review directory contains the plan, transformed trace, report and manifest. The worker substitutes one study alias for the board UUID, shifts monotonic clocks by one common offset and subtracts each starting counter from its two readings. It keeps sample timing differences, energy deltas and token events. Each transformed bundle has its own digest. Keep original bytes, raw identity and transformation receipts private.

Review all fields, rights and identifying information before any release. Do not upload the working directory. Publish only an explicitly approved review copy with the source commit and index SHA-256 delivered through a trusted channel. To replay on a clean CPU machine, obtain the verifier from that commit separately from the data. Set REVIEW to the review directory and PIN to the independently obtained digest.

~~~sh
python -I tools/audit_rtx3090.py "$REVIEW" --pin "$PIN"
~~~

The standard-library audit checks the nine ordered manifests, frozen inputs, token continuity, deadlines, meter arithmetic, reported results and non-overlapping windows. It outputs per-window evidence and schedule summaries. An exception or nonzero exit means withhold the comparison. An audit can confirm internal consistency against a trusted pin. It cannot authenticate the physical device, establish sensor calibration or prove the data came from hardware. Independent physical replication requires a new authorized allocation.

## RTX-PUBLIC-02 · Conditional completion variant

The original protocol remains the default. The new plan changes the prompt format alone. For 2 and 3 the user text is `Calculate 2+3.` and the input continues after the non-thinking chat template with `2+3=`. The API consumer requests the missing digit. That prefix contains no answer. Count only generated tokens. An emitted equation, whitespace, Markdown or punctuation still fails. Never trim generated text or force EOS. This is conditional completion, a different task presentation from free-form instruction following. Do not pool the two versions or attribute an energy difference to scheduling across protocols.

**CPU prerequisite.** Install the package from this checkout. Use a separate CPU environment with PyTorch 2.9.1 CPU, Transformers 4.57.6 and tokenizers 0.22.2. Set MODEL to the local snapshot of the pinned Qwen revision above. The script checks the seven file hashes and independent token pins. From the root use fresh paths.

~~~sh
python -I tools/check_rtx_prompt.py "$MODEL" /private/cpu.jsonl
energy-bench freeze back-to-back /private/plan.json --protocol RTX-PUBLIC-02
~~~

Require 9/9 exact completions including EOS on one sequential CPU pass. Three arithmetic inputs repeat three times. These are development cases, not a generalization test. CPU timing never substitutes for the GPU service or energy gates. Preserve rejected development prompts separately.

**GPU procedure after separate approval.** Use the same Linux GPU environment, nine windows, ordering, strict grader, deadlines, counter and power gates, failure rules and private export procedure above. The CPU and GPU runtimes differ. GPU parity is an open question. The capture command is `python -I tools/capture_rtx3090.py /private/rtx-public-02 --protocol RTX-PUBLIC-02`. Use an absolute controller exit-marker path outside the checkout. Verify the review bundle with the same standalone command above and its own trusted pin. The index selects the protocol and all nine plans must match that version. Retain zero denominators as undefined.
