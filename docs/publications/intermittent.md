# Counting the quiet seconds in intermittent inference

What should a service charge to a request that arrives after a long idle gap? An operator pays for energy integrated over time. A kernel measurement often ends as soon as the last token is ready. Both windows are measurable, but they describe different deployments.

## Choose a common observation horizon

Replay the same set of requests in three schedules: consecutive arrivals, evenly spaced arrivals and short bursts. Fix the start and end of the observation window for all schedules. Include the quiet tail after the last response. Record arrival, admission, first token and completion so a queueing delay can be separated from execution. If work spills past the deadline, record outstanding requests and drain energy separately. A schedule that leaves work unfinished cannot claim full service at lower cost.

| Interval | Energy accounting | Delivery accounting |
|---|---|---|
| No work queued | Integrate idle residency and background activity | Record time since last completion |
| Queue nonempty | Include all board energy over the interval | Separate queue wait from first-token execution |
| After final completion | Integrate through the common end time | Preserve observed completion count |

For disjoint time intervals, $E_{window}=E_{busy}+E_{idle}$. Overlapping requests do not have disjoint energy budgets. Dividing total window joules by completed requests gives a service-level average. Subtracting an idle reference produces a conditional incremental estimate; publish the reference duration, temperature, power state and gross result alongside it.

## What the public example supports

The README already documents a fixed-horizon scheduling comparison on one warmed board. Spacing requests changed board energy per answer, and grouped arrivals imposed a first-token wait on followers. Its value is the matched request set and common horizon. It does not determine where a different GPU enters a lower-power state or whether powering down between bursts would repay restart costs. The original graph, scope and repetition count remain with the finding. [Public scheduling experiment](../../README.md#findings-from-gpu-inference-lab)

A follow-up can distinguish a wake-up effect from ordinary queueing: hold prompt and cache state fixed, randomize preceding idle gaps, and compare the *first* arrival after each gap. Analyze followers separately. Vary observation length to determine whether a conclusion is driven by a long idle tail. Use new blocks for each schedule and keep the thermal starting range comparable.

**Open question.** At a fixed first-token deadline, when does keeping a worker warm cost fewer joules per qualified answer than restarting it? Answering that requires startup energy and failed deadlines as well as idle watts. [Related: useful-answer denominators](useful-answer.md)
