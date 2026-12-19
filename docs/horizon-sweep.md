# When does the lower-energy service change?

Both imaginary services deliver two correct, on-time replies by second 2. If you stop the meter there, A uses 12 J and B uses 18 J. Let the same two traces run through second 10 and B wins by 7 J. All numbers are invented. The example assumes qualification and uses no device, model or customer data.

## Try a different cutoff

From the checkout root with Python 3.10 or newer, run

~~~sh
python -IB tools/horizon_sweep.py 2 4 5.25 6 8 10
python -IB tests/test_horizon_sweep.py
~~~

The [calculator](../tools/horizon_sweep.py) prints exact fractions. The shared cutoff must fall between completion at 2 seconds and the end of coverage at 10 seconds.

| Elapsed seconds | A gross J | B gross J | Lower energy |
|---:|---:|---:|---|
| 2 | 12 | 18 | A |
| 4 | 24 | 29 | A |
| 5.25 | 31.5 | 31.5 | Tie |
| 6 | 36 | 33 | B |
| 8 | 44 | 37 | B |
| 10 | 48 | 41 | B |

## Check the arithmetic

A draws 6 W through second 6, falls linearly to 2 W at second 8, then stays at 2 W. B draws 9 W through second 2, falls linearly to 2 W at second 4, then stays at 2 W.

At second 4, B has used 5 J more. Over the next two seconds A draws 4 W more, erasing that difference in 5 / 4 = 1.25 seconds. After second 8 both draw 2 W. The 7 J difference then stays constant while its percentage of gross energy shrinks.

## Choose the question before measuring

Energy through the last reply answers a service-period question. A shared longer window also captures the cost of staying powered afterward. Specify the primary boundary before collecting data, keep arrivals and obligations comparable, and show sensitivity to other supported cutoffs separately. If a trace ends while power remains elevated, report the incomplete observation. Never count a tail twice.

At 10 seconds the gross cost is 24 J per qualified answer for A and 20.5 for B. This arithmetic cannot establish electrical accuracy, service quality or a deployable policy. For pinned meter evidence use the [board readers](../verification/BOARD.md). For qualification see [EnergyEval](../verification/README.md).

For a separate example that verifies service and board evidence, run the [pinned walkthrough](../verification/BOARD.md#when-does-stopping-at-the-final-reply-pick-the-wrong-winner). Its invented power traces differ from this arithmetic exercise.
