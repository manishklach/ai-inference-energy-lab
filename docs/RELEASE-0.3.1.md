# v0.3.1 · BOARD-REF-01 and the scientific claim ledger

**Can two GPU energy readings pass the same consistency check and still point to opposite scheduling decisions?** The new CPU demonstration shows how. It compares bursts with evenly spaced requests, then asks whether the evidence supports a useful reduction in joules per qualified answer.

**All BOARD-REF-01 results below are synthetic.** The physical study is proposed and unfunded. This release includes no physical calibration, GPU performance ranking or new hardware dataset.

## Run the comparison

Use Python 3.10 or newer in an activated virtual environment. The scripts live in the source checkout. No GPU, model weights, vendor software or cloud credentials are required.

~~~sh
git clone --depth 1 --branch v0.3.1 https://github.com/manishklach/ai-inference-energy-lab.git
cd ai-inference-energy-lab
python -m pip install .
python -I tools/board_reference.py --export synthetic-board.json
python -m unittest discover -s tests -p test_board_reference.py
~~~

Choose a new filename for each export. The [demo](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/tools/board_reference.py) prints the first pair and the decision. The JSON preserves all 24 windows, including voltage and current by input, clock markers, energy-counter endpoints, power samples and the comparison. The four focused tests cover a known integral, opposing rankings, a clear improvement and rejection of invalid records.

## What the synthetic result means

Each of 12 pairs compares two 18-second windows including idle time. Each window assumes nine qualified answers. The demo holds quality constant to isolate measurement effects. It runs no inference. Negative changes favor bursts.

| Synthetic measurement | Median change in joules per qualified answer |
|---|---:|
| External reference summed across board inputs | −1.90% |
| GPU energy-counter difference | −4.74% |
| Integrated GPU power samples | +1.90% |

![Synthetic comparison with the reference interval and 3% threshold](https://raw.githubusercontent.com/manishklach/ai-inference-energy-lab/v0.3.1/docs/board-reference.svg)

**Expected verdict — `IMPROVEMENT_NOT_ESTABLISHED`.** In the first burst window the two GPU estimates disagree by 7.45%, within the 10% internal gate. Across the paired windows the estimates favor opposite schedules. The widened reference interval spans **−4.78% to +1.08%**. To support a saving greater than 3%, the entire interval must lie below −3%. Even a small increase remains plausible.

The bounds illustrate assumptions about measurement error and timing. They do not establish the accuracy of any instrument. The result explains why internal consistency, accuracy and decision reliability need separate checks.

## What changed

- **BOARD-REF-01.** The [engineering and funding proposal](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/docs/board-power-validation.md) traces the proposed RTX 3090 Founders Edition measurement boundary through the PCIe slot and both auxiliary feeds. It compares NVIDIA PCAT and Yokogawa WT5000, specifies clock alignment, observer controls and an uncertainty budget, and describes three funding routes. Compatibility, calibration, export rights and costs still require confirmation.
- **Scientific claim ledger.** The [dated ledger](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/docs/research-progress.md#public-claim-ledger) links headline figures to their sources, units, scope and disclosure status. It separates public fixtures from historical summaries and distinguishes measurement consistency from task qualification. The [disclosure checklist](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/docs/physical-review.md) explains what a physical evidence package would need.
- **README.** A [dedicated section directly below the quickstart](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/README.md#board-ref-01-synthetic-board-power-demo) puts the proposed architecture, comparison graph, uncertainty interval, verdict and runnable commands together. The opening navigation links to verification, research findings, agent tasks and collaboration.
- **Stronger traffic replay.** The [independent fixture checker](https://github.com/manishklach/ai-inference-energy-lab/blob/v0.3.1/tools/audit_traffic.py) checks request accounting, token timing, correct and timely answers, simulated measurement labels and idle-tail arithmetic. The original fixture and its qualification thresholds are unchanged.

## Check the complementary traffic example

~~~sh
python -I tools/demo.py trial
python -I tools/audit_traffic.py trial
~~~

Use a fresh directory. This separate fixture grades nine requests. Three qualify, five are correct but late and one is wrong and late. The 180 simulated joules already include 48 idle-tail joules, giving 60 simulated joules per qualified answer. Replay should succeed and both verifiers should reject the altered copy. A successful replay can document a failed service.

[Compare all changes since v0.3.0](https://github.com/manishklach/ai-inference-energy-lab/compare/v0.3.0...v0.3.1)
