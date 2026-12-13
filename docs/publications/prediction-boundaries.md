# When should an inference digital twin decline to predict?

*Methods note 1.0. This is a synthetic exercise. It describes a research design.*

A capacity planner wants to know whether a new serving configuration will keep interactive requests inside their deadline. Historical runs have detailed token timings, final output length and GPU clocks. Which columns could the planner have seen at admission?

## Specify one prediction

Define the target as the median time to first token across complete trials in an independent experiment group. State the first-token convention and the arrival clock. Keep timed-out requests in the failure accounting. If a timeout prevents identification of the median, decline the point estimate or use a separately validated censoring method. Dropping failures can make a broken configuration look faster.

Freeze the input signature. Include model revision, runtime, precision, placement, permitted clock settings, prompt size, arrival pattern, batching rules, prefix state and maximum output budget. The actual answer length, last observed GPU temperature and final cache-hit rate are outcomes. Training on them gives a prediction system information the operator lacks.

## Split before fitting

```text
allocation A --- prompt family X --- allocation B
                                           |
                                     workload Y
                                           |
                                     allocation C

These three allocations belong to one connected group.
```

Group by the sources of dependence relevant to the proposed use. Two rows on different machines can still share templates. Two unrelated tasks can share the same thermal or compilation history. Build links before reading outcomes. Place an entire connected component into one partition. Report the resulting independent count. If every run connects, collect new groups or define a narrower question.

## Reproduce a prediction interval

Start with an exact-match median. For a supported configuration, let the three training group medians be 80, 85 and 95 ms. The prediction is 85 ms. Freeze it before calibration. For an illustrative 90% split-conformal interval with nine calibration groups, sort their absolute residuals and take rank ceil((9 + 1) x 0.90) = 9.

```python
from math import ceil
from statistics import median

prediction = median([80, 85, 95])
calibration = [83, 86, 81, 90, 88, 79, 92, 93, 75]
residuals = sorted(abs(x - prediction) for x in calibration)
rank = ceil((len(residuals) + 1) * .90)
assert rank <= len(residuals)
radius = residuals[rank - 1]
lo, hi = prediction - radius, prediction + radius
held_out = [78, 92, 110]
assert (lo, hi) == (75, 95)
assert sum(lo <= x <= hi for x in held_out) == 2
assert sum(abs(x - prediction) for x in held_out) / 3 == 13
```

The interval is 20 ms wide. Two of three held-out groups land inside. Mean absolute error is 13 ms. The nominal coverage target does not guarantee that 90% of every small test set lands inside. Split conformal relies on exchangeability between calibration and future examples. A driver change or a switch from steady arrivals to synchronized bursts may break that assumption. Even perfect coverage for group medians would give no assurance for individual p99 latency.

## Translate a forecast into a decision

For a median deadline of 90 ms this interval straddles the limit. A conservative release process holds the candidate and requests a matched trial. Test an unseen runtime as a negative control. The expected response is an explicit unsupported-domain result, with no numeric estimate. Track how often the system abstains alongside error on predictions it makes. A system that declines difficult cases can appear deceptively accurate.

Calibrate energy targets separately using eligible windows with compatible electrical boundaries. A latency prediction cannot validate a meter. Do not divide a predicted average energy by a predicted average task count without testing that ratio against the intended window-level quantity.

A useful next study compares the median lookup to a workload-conditioned linear model on the same grouped split. Freeze an accuracy target, minimum supported fraction and maximum interval width first. Report error by hardware, model family and arrival regime, including groups with zero support.

See [Angelopoulos and Bates on conformal prediction](https://arxiv.org/abs/2107.07511), [evidence and replication](scientific-knowledge.md), [offline policy evaluation](rl-inference-energy.md) and [the release gate](release-gate.md).
