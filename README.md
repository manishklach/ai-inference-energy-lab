# AI Inference Power & Energy Lab

**More Intelligence per Watt — Measured, Verified, and Eventually Learned.**

**How much gross energy buys a correct answer delivered on time?**

Freeze the workload and deadlines. Record the execution trace alongside board telemetry. Independently replay correctness, timing and the meter checks before deciding whether to report **joules per qualified answer (JQA)** or withhold the comparison. For a whole agent task, count the energy of every attempt within its declared boundary.

[Run the CPU benchmark](#run-the-cpu-benchmark) · [Verify a result](docs/traffic.md) · [Try Memory Intelligence v0.4.0](#memory-intelligence) · [Where we fit](#where-we-fit-in-the-ai-benchmark-ecosystem) · [Public claim ledger](docs/research-progress.md#public-claim-ledger)

![Four layers from task definition through inference traces to EnergyEval qualification and verification. Benchmark adapters are proposed and EnergyPilot optimization is future work.](docs/figures/benchmark-energy-stack.svg)

## Run the CPU benchmark

Run three **synthetic controls** in the [v0.5.0 candidate](docs/RELEASE-0.5.0.md). Each tests a different workload and energy boundary. Their scores cannot rank hardware.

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

> **[When can you compare results?](docs/research-progress.md#when-to-withhold-a-comparison)** Synthetic replays test the verifier. The [claim ledger](docs/research-progress.md#public-claim-ledger) limits what historical hardware summaries support. Proposed tests need independent physical validation.

Inspect `trial/plan.json`, `trace.json` and `report.json`. To replay on a second machine, transfer the directory and run `python -I tools/audit_traffic.py trial` from a trusted checkout. [Individual CLI steps and pinned digest](docs/traffic.md) · [v0.4.0 release notes](docs/RELEASE-0.4.0.md).

![Synthetic request counts. Three qualified, five late only, one incorrect and late.](docs/qualification.svg)

## Where We Fit in the AI Benchmark Ecosystem

| Perspective | Question |
|---|---|
| Inference performance | How fast did the model generate tokens? |
| Agent evaluation | Did the agent complete the task correctly? |
| Our research | How much energy and compute did the complete system consume to deliver a qualified outcome? |

**A qualified answer passes both the task check and the deadline.** Failed attempts, retries and idle intervals can consume energy without adding a single success. We count energy once across the declared window. With no qualified outcomes or insufficient measurement evidence, we withhold the efficiency result.

- **AI labs** can [replay a synthetic example](#run-the-cpu-benchmark) of JQA. We also study JQT across model calls and tools.
- **Inference providers** can explore how scheduling and [KV-cache retention](#memory-intelligence) affect latency, throughput and deadlines in inference serving.
- **Chip designers** can use [GPU observability](docs/gpu-dvfs-observatory.md) and [kernel timelines](docs/kernel.md#reading-a-cuda-timeline) for workload characterization. A board reading alone cannot establish whole-system energy or the cost of one kernel.

In eval-driven development, the benchmark lifecycle covers versioned tasks, reproducible environments, agent trajectories and verifiers. [Harbor](https://docs.harborframework.com/) provides a framework for agent evaluations. [Terminal-Bench](https://www.tbench.ai/) tests agents on terminal tasks. [MLPerf Inference](https://github.com/mlcommons/inference) measures system performance under defined scenarios. These are reference points only. We claim no integration, compatibility, affiliation or endorsement.

Our [Playbook](#the-intelligence-efficiency-playbook) asks whether a performance-per-watt improvement survives a controlled comparison with fixed quality requirements and explicit measurement uncertainty.

[Findings](#what-weve-discovered) · [Research mission](#research-mission) · [Architecture](docs/platform-architecture.md) · [Capabilities](docs/product-capabilities.md) · [Roadmap](docs/product-roadmap.md) · [Workload Atlas proposal](docs/research-roadmap.md#workload-atlas) · [v0.4.0 release](https://github.com/manishklach/ai-inference-energy-lab/releases/tag/v0.4.0)

[RTX profiling](#rtx-execution-profiling) · [Board-power simulation](#board-ref-01-synthetic-board-power-demo) · [Measurement limits](docs/research-progress.md#reading-a-measurement) · [Serving architectures](docs/research-roadmap.md#where-to-run-prefill) · [Collaborate](#work-with-the-lab)

## Memory Intelligence

**Can saving energy make a service less efficient?** In this synthetic example an agent waits for a tool. Keeping its key/value (KV) cache avoids recomputation but ties up one of three slots. A peer misses its deadline.

~~~sh
python -m energybench.memory --sweep --export memory-run
~~~

After installation, choose a fresh output directory for each run and open `memory-run/index.html` offline. The explorer uses invented timings and energy costs. It needs no GPU or model.

![Synthetic example. Retain uses 22 J for three qualified tasks. Rebuild uses 26 J for four.](docs/memory-comparison.svg)

**Try one change.** Increase capacity from three slots to four. All four tasks now qualify under both policies. Retaining the cache costs 5.50 simulated J per qualified task and rebuilding costs 6.50. The [Playbook walkthrough](docs/playbook/agents.md#cache-lab) explains the assumptions and how to challenge them.

![Synthetic last peer completion. The delay from retention disappears at four slots for this workload.](docs/memory-capacity.svg)

## RTX execution profiling

**Does a faster GPU trace mean more useful answers per joule?** A request can finish sooner while the board spends longer waiting for the next arrival. Our experimental RTX workflow checks both effects.

| Question | What the lab checks |
|---|---|
| Where did time go? | Separate queueing, prompt processing, cached token steps and tool waits. Inspect kernel launches and memory copies in a separate diagnostic pass. |
| Did observation change the result? | Compare matched runs with and without timing instrumentation. Keep the detailed profiler pass outside scored energy windows. |
| Did useful work improve? | Verify exact outputs and deadlines, count late and failed requests, and compare eligible board energy across complete traffic windows. |

[PyTorch Profiler](https://docs.pytorch.org/docs/stable/profiler.html) records execution events. The lab built the workflow that links those diagnostics to workload controls, qualification decisions and signed evidence replay. A gap in recorded GPU activity alone cannot identify its cause. Board readings cannot assign joules to individual kernels.

**Public starting point** · [Inspect a synthetic kernel trace](examples/kernel/synthetic.json) with the [trace analyzer](energybench/kernel_trace.py). The RTX collector, experimental traces and physical results remain private. The synthetic example demonstrates analysis only.

## The Intelligence Efficiency Playbook

[Start with a design decision](docs/playbook/README.md) or read the [ten guiding principles](docs/playbook/manifesto.md).

- **AI labs** · [Model design](docs/playbook/models.md) — when do smaller weights or faster decoding change the answer?
- **Chip designers** · [Accelerator architecture](docs/playbook/accelerators.md) — which bottleneck should the next design address?
- **Operators** · [Inference systems](docs/playbook/systems.md) and [agentic AI](docs/playbook/agents.md) — when does batching or retaining state help users?
- **Reviewers** · [Measurement and verification](docs/playbook/measurement.md) — could uncertainty reverse the decision?

The [evidence index](docs/playbook/evidence.md) separates runnable demonstrations from restricted hardware findings and proposed tests.

## BOARD-REF-01 synthetic board-power demo

**Would sending requests in bursts save energy?** In this simulation the GPU counter favors bursts, but sampled power favors evenly spaced requests. Both pass the internal agreement check. An independent reference would help determine whether the difference is large enough to act on.

> **All readings and qualifications in this demo are synthetic.** This CPU example uses no GPU, model or physical instrument. The proposed RTX 3090 setup has not been calibrated.

![Synthetic median changes in joules per qualified answer. External reference −1.90%, counter −4.74%, sampled power +1.90%. The external interval crosses zero.](docs/board-reference.svg)

Each of 12 pairs compares bursts with evenly spaced arrivals. Each 18-second window assumes nine qualified answers and includes idle time. Negative values favor bursts.

| Simulated signal | Median change in joules per qualified answer |
|---|---:|
| External reference, summed across board inputs | −1.90% |
| GPU cumulative energy counter | −4.74% |
| Integrated GPU power samples | +1.90% |

**Verdict — `IMPROVEMENT_NOT_ESTABLISHED`.** To support a saving greater than 3%, the entire reference interval must fall below −3%. The interval runs from **−4.78% to +1.08%**, so even a small increase remains plausible.

### Run the board simulation

From the repository root with Python 3.10+ in a virtual environment, choose a fresh export filename.

~~~sh
python -m pip install .
python -I tools/board_reference.py --export synthetic-board.json
python -m unittest discover -s tests -p test_board_reference.py
~~~

The [demo](tools/board_reference.py) prints the first pair and the overall decision. Open `synthetic-board.json` to inspect all 24 windows, including rail voltages and currents, clock markers, counter readings and power samples.

### Proposed measurement architecture

~~~mermaid
flowchart LR
  S["PCIe slot rails"] --> M["External instrument"]
  A["Both auxiliary feeds"] --> M
  M --> E["Sum input power<br/>and integrate"]
  G["GPU telemetry"] --> C["Counter difference"]
  G --> P["Integrate power samples"]
  R["Runtime events<br/>and clock markers"] --> V["Align windows and verify<br/>joules per qualified answer"]
  E --> V
  C --> V
  P --> V
~~~

The external reference must cover every energized input exactly once. Missing a feed makes the board measurement incomplete. [See the proposed RTX 3090 apparatus](docs/board-power-validation.md#measurement-architecture) · [Review the uncertainty and decision rule](docs/board-power-validation.md#decision-rule)

## Why This Research Matters

Throughput counts tokens even when the answer is wrong. **Joules per qualified answer** divides gross eligible window energy by answers meeting both quality and service requirements. The numerator includes failed attempts, retries, queues and idle time within the window, counted once. With no qualifying answers the ratio is undefined. If the measurement fails, we withhold the ratio.

A valid record can document a failing service. The independent checker can reconstruct the result without trusting a dashboard. Replaying the same bytes cannot establish physical accuracy or replicate an experiment on another board.

## Research at a Glance

**[Does measuring power change inference latency?](docs/research-progress.md#does-measuring-power-change-inference-latency)** Every scored answer in our H200 study met its deadline. We explain why we still withheld the comparison and how a monitoring thread that wakes without reading power could help isolate the cause.

| Evidence | What it covers |
|---|---|
| Historical research | RTX 3090, H200, B300 and MI300X studies of startup, serving, memory and failures. There is no verified lifetime total here. |
| [Audited selection, 13 December 2026](docs/research-progress.md#counting-the-research-subset) | **6 leases · 3 accelerator types · 2 checkpoints · 7 workload labels**. The inventory separates 70 window records from 100 request records and 72 CPU-only process trials. |
| [Public replay](examples/traffic) | One pinned synthetic burst fixture. Additional [failure](docs/gpu-failure-intelligence.md), [kernel](docs/kernel.md) and [sensor](docs/gpu-dvfs-observatory.md) examples have distinct boundaries. None certifies a physical measurement. |

Of the 70 audited windows, **37 had internally consistent energy observations, 25 were invalid and 8 unavailable**. Consistency alone says nothing about answer quality. The [counting rules](docs/research-progress.md#counting-the-research-subset) separate these statuses from execution verdicts.

<a id="research-findings"></a>

## What We've Discovered

**Historical observations · restricted evidence.** Each row answers a different question. Do not rank devices across these studies. The [evidence guide](docs/research-progress.md#five-research-findings) separates each observation from the public checks you can run.

| Question | Observation and decision |
|---|---|
| When does idle time matter? | [RTX 3090](#findings-from-gpu-inference-lab) spacing raised median board energy per completed answer by 9.1% versus back-to-back arrivals (three windows per schedule on one board). Bursts reduced that cost but followers waited. Compare the whole window and user latency together. |
| Can faster verification change output? | On [two MI300X prompts](#findings-from-gpu-inference-lab), parallel draft verification changed a close token choice. Serial checks restored exact output at a throughput cost. Check token IDs before celebrating speed. |
| What does a decode step cost? | [H200 ENERGY-07](docs/research-progress.md#phase-boundaries) separated full prompt processing from one fixed-depth decode step. Prompt energy exceeded single-step energy on that placement. Neither unit prices a complete answer. |
| Does buffer reuse remove all setup cost? | [Host initialization](docs/research-progress.md#memory-placement) varied with CPU thread count in H200 tests. Time setup and restoration separately before attributing a delay to GPU memory. |
| When should we withhold a comparison? | [H200 ENERGY-06](docs/research-progress.md#an-incomplete-comparison) lost required diagnostic coverage before completing both orders. Keep the incomplete verdict. Under the [RTX traffic rules](docs/rtx-public-01.md), even a complete run with zero qualified answers has no ratio. |

## Research mission

**Workload Intelligence → Execution Intelligence → Semiconductor Intelligence → Energy Measurement → Verification → Optimization**

Start with a user task. Trace the work it triggers, ask where the hardware spends time and compare the energy of a complete service window against the number of useful answers. A recommendation needs a controlled comparison and an uncertainty bound.

[Workload Atlas](docs/research-roadmap.md#workload-atlas) · [Energy-aware profiling](docs/kernel.md#energy-aware-profiling) · [What reviewers can verify](docs/research-progress.md#public-claim-ledger)

## Platform relationships

~~~mermaid
flowchart TD
  W["Frozen tasks and deadlines"] --> X["Inference execution<br/>CPU simulation"]
  X --> Q["EnergyEval<br/>Quality and service"]
  X --> F["Failure Intelligence<br/>Retain failed work"]
  Q --> J["Qualified work<br/>Gross window joules"]
  F --> J
  O["GPU Observatory<br/>Read-only telemetry"] -.-> J
  J --> V["Scientific Data Platform<br/>Evidence and separate replay"]
  K["Kernel and Memory Intelligence<br/>Experimental diagnostics"] -.-> V
  M["Memory lab<br/>Synthetic slot and deadline sweep"] --> S["Scenario comparison only"]
  S -.-> R
  V --> R["Research Intelligence<br/>Offline diagnosis"]
  R -.-> P["EnergyPilot<br/>Proposed actions for review"]
  T["Digital Twin<br/>Needs validation"] -.-> P
~~~

Solid arrows follow the CPU example, including failure accounting inside the service report. The [separate attempt audit](docs/gpu-failure-intelligence.md) and GPU tools run independently. Dotted links require validation or future integration. [Architecture](docs/platform-architecture.md) · [Capability map](docs/product-capabilities.md)

## Research tools and applications

| Decision | Try it | Limit |
|---|---|---|
| Can we accept a model revision? | [Task and service grading](docs/traffic.md) · [Evaluation principles](docs/evaluation-principles.md) | One arithmetic fixture cannot establish broader quality. [Human calibration](docs/product-roadmap.md#human-feedback--learning-promotion-gates) remains a research goal. |
| Did a serving change waste work? | [Failure audit](docs/gpu-failure-intelligence.md) · [Offline diagnosis](docs/autonomous-research.md) | Partial billing and missing readings must remain visible. |
| What might explain a slowdown? | [Kernel replay](docs/kernel.md) · [GPU Observatory](tools/gpu-dvfs-observatory/README.md) | Synthetic overlaps and read-only NVIDIA/AMD sensors cannot establish HBM or L2 traffic. |
| Can we reuse a trace? | [Evidence lifecycle](docs/scientific-data-platform.md) · [Dataset guides](docs/research-datasets.md) | Check provenance, rights and independence before reuse. |

## Run on an NVIDIA GPU

The optional [Qwen burst harness](docs/gpu-quickstart.md) reports caller latency, throughput and optional board joules per **completed** answer. For strict qualification see the [scheduled RTX protocol](docs/rtx-public-01.md). No physical bundle ships here.

## Can we trust the power reading?

Two signals from one GPU can agree and still leave a scheduling decision unresolved. We ask three separate questions. **Is the run valid? How accurate is the meter? Can it resolve the difference between policies?**

[BOARD-REF-01](#board-ref-01-synthetic-board-power-demo) shows how those decisions can differ. The [instrument comparison](docs/board-power-validation.md#instrument-comparison) covers NVIDIA PCAT and Yokogawa WT5000. [Shared laboratory access](docs/board-power-validation.md#funding-options) is the proposed first step. The physical study remains unfunded.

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

**Observe → Measure → Explain → Verify → Learn → Optimize.** [Research questions](docs/research-roadmap.md) guide the [product roadmap](docs/product-roadmap.md). The 100× vision is an aspiration. The public tools do not learn policies or control production GPUs.

## Work With the Lab

For an evaluation study, replication or cross-hardware collaboration, [open a research discussion as an issue](https://github.com/manishklach/ai-inference-energy-lab/issues/new). Describe the decision, workload, hardware and what result would change your mind. Use public examples only.

## Private evidence and access requests

The private program includes RTX 3090, H200, B300 and MI300X experiments. Depending on the study, it includes benchmark manifests and controls, evaluation prompts, token IDs and delivery timestamps, sampled power and energy counters, runtime and debug logs, and correctness verifiers. For the MI300X study, for example, the lab retains the full next-token score vectors, the verifier patch, and the checksums needed to audit the result.

To request data, open a public issue describing the hardware, workload, and measurements you are interested in. A short description is enough. Keep proprietary prompts and datasets out of the issue. [Request research data](https://github.com/manishklach/ai-inference-energy-lab/issues/new?title=Research%20data%20request)

## Contribute

See [installation, test commands and review guidance](CONTRIBUTING.md). Start with the [traffic tests](tests) or [Observatory adapter tests](tools/gpu-dvfs-observatory/README.md). A small synthetic example that exposes a missed deadline or an unavailable sensor makes a useful regression test. Include the expected result and remove identifying data. See the [MIT license](LICENSE).

Memory and HBM manufacturers, GPU clouds, server builders, infrastructure software teams and academic groups can help test which observations transfer across systems.

## Research publications

For a first review, try [the five outcome categories](docs/autonomous-research.md), [overlapping events](docs/kernel.md) or [the limits of learning from human feedback](docs/autonomous-research.md#learning-readiness). The [inference energy series](docs/publications/README.md) covers board telemetry, useful-answer metrics, phase attribution, intermittent traffic, caching, verification, and datasets for accelerator design.
