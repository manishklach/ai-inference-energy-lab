# v0.7.0 · EnergyEval request inspector and inference reliability

A request can miss its deadline even when its own processing time stays the same. EnergyEval now lets you follow the delay back to the request ahead of it, inspect the energy measurement and see which conclusions the evidence supports.

## Try the offline inspector

Use a source checkout or extracted release archive with Python 3.10 or later. From the repository root, choose a fresh output filename and run

~~~sh
python -I verification/inspector.py report.html
~~~

Open `report.html` in a browser. The built-in example uses synthetic data and requires no GPU or remote service.

1. In **Overview**, select a late **XB** request and open **Neighbors**. XB takes 35 ms in both runs. The previous request delays its start from 30 to 100 ms. With a deadline of 110 ms, XB goes from 45 ms early to 25 ms late.
2. In **Power and Integrity**, inspect the measurement window. Filtering individual requests keeps the full energy total visible. A window total cannot tell you how many joules a single request consumed.
3. In **Failures**, find the timeout. Restoring service helps later requests. It does not turn the failed request into a success.

[Inspector guide and input format](../verification/README.md#request-inspector) · [Synthetic queue example](evaluation-methodology.md)

## What changed since v0.6.0

| Area | What you can do |
|---|---|
| Request inspection | Compare the same request across runs, filter by configuration and outcome, and inspect queueing, telemetry and failures in a self-contained HTML report. |
| Paired evaluation | Check whether an unchanged score hides a newly incorrect answer. Explore how extra reasoning time affects other requests sharing a queue. |
| Energy accounting | Examine how missed deadlines, observation windows and the number of correct answers change joules per qualified answer. Keep the service verdict separate from meter eligibility. |
| Evidence review | Follow the [one-window challenge](../verification/README.md#one-window-challenge) and [trace-to-decision example](../verification/README.md#trace-to-decision). Inspect uncertainty, missing evidence and reasons to withhold a conclusion. |

## Reproduce the checks

~~~sh
python -I verification/decision.py math
python -m unittest discover -s tests -p test_inspector.py
python -m unittest discover -s tests -p test_neighbors.py
~~~

The first command checks the worked energy calculation. The tests cover the inspector and how neighboring requests cross deadline boundaries. For a broader review, start with the [verification kit](../verification/README.md) and [public claim ledger](research-progress.md#public-claim-ledger).

## Research updates and limits

The [H200 field note](research-progress.md#ep25-fewer-model-calls) describes a small comparison on familiar tasks. One service made fewer model calls and returned more correct answers on time. Median latency fell while the 95th percentile rose slightly. Gaps in measurement and missing host energy prevent a verified savings claim. The underlying physical traces are private. The synthetic walkthrough above illustrates a separate scenario.

The [research roadmap](research-roadmap.md) now covers prefix reuse, mixture-of-experts workloads, evaluation on unfamiliar inputs and service recovery. The [product roadmap](product-roadmap.md) describes proposed hardware advice and incident review. These are research directions. This release does not automate production recovery or rank accelerators.

## Upgrading and sharing reports

Use the source archive for the verification scripts and examples. Existing v0.6.0 reports can be kept alongside new ones. To inspect your own summary, follow the documented input format and supply independently checked grades and meter status. The report embeds the imported rows. Review the data before sharing, even when filters hide some rows.

[Previous release](RELEASE-0.6.0.md) · [Full changelog](https://github.com/manishklach/ai-inference-energy-lab/compare/v0.6.0...v0.7.0)
