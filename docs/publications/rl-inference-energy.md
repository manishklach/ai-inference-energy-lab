# Evaluating Useful Intelligence per Joule: From GPU Inference to Policy Decisions

A serving team can increase the batch limit, wait for another arrival, or dispatch immediately. Which choice produces more correct answers within the deadline for a given energy budget? A trace can show what the server did. Answering what another policy would have achieved requires a comparison with support for that alternative.

## When is learning worth testing?

First ask how much a different choice could help. For each independent comparison, let a hypothetical scheduler inspect all recorded outcomes and pick the best eligible action. Compare that optimistic score with the best fixed rule. In the [CPU routing study](../research-roadmap.md#could-a-learned-router-beat-a-fixed-rule), the two tied at the original deadline. A more complex learner could not improve that score with those choices.

A different question arises when available memory changes between bursts. Could a scheduler use the free memory and request deadlines it sees before dispatch to choose a batch size? Compare it with a simple rule that already responds to both signals. Count the time spent deciding. Keep unseen workloads separate. Where a choice changes the next queue or cache, evaluate the whole sequence instead of combining unrelated outcomes.

A contextual bandit learns from the immediate outcome of a chosen action. [Bounded recursive self-improvement](../vision.md#learning-from-inference-outcomes) would add a separate step in which successive policies propose changes under an unchanged independent evaluation. That remains a research proposal.

## Define one decision before training a policy

Use a scheduling opportunity as the decision instant. Immediately before it, record the pending request IDs and ages, deadline slack, free capacity, known cache residency, feasible actions and policy revision. Record when each field became available. A counter read that completes after dispatch cannot be an input to that dispatch. Keep unavailable fields explicitly unknown.

An action might dispatch the oldest request, batch two eligible requests or wait up to a fixed limit. Record the actual batch membership and dispatch time. Seeing two streams emit tokens close together is insufficient evidence that a scheduler batched them. A configuration file establishes the permitted concurrency; actual admissions establish what ran. A cache hit observed after an action belongs in the outcome unless the policy could verify residency beforehand.

The next queue depends on this action. Waiting can improve utilization while consuming the oldest request's slack. Serving a long prompt can delay several unrelated requests. The episode should therefore contain arrivals, actions, failed attempts and a declared drain or censoring rule. Charging only the successful requests would conceal part of the intervention's cost.

## A worked comparison with a hard deadline

Consider an illustrative service receiving two requests at time zero. Serial dispatch completes them at 40 and 80 ms. Batched dispatch completes both at 55 ms. Assume all outputs are correct and the completion deadline is 60 ms. Suppose an independently validated, same-domain meter integrates 12 J for serial service and 15 J for the batch over identical 100 ms horizons, including idle time. These numbers are synthetic.

| Policy | Correct | Within deadline | Qualified tasks | J per qualified task | Last completion |
|---|---:|---:|---:|---:|---:|
| Serial | 2 | 1 | 1 | 12 | 80 ms |
| Batch | 2 | 2 | 2 | 7.5 | 55 ms |

If the contract requires **every** request to finish within 60 ms, serial service is infeasible. If the requirement instead allows misses, retain the failed request in total energy and report its deadline violation. The choice of objective matters even with perfect meters. Energy times time-to-last-completion gives 0.96 and 0.825 J·s; using the fixed 100 ms observation horizon instead gives 1.2 and 1.5 J·s. Declare which delay measures the service objective.

## Read throughput and energy together

In the synthetic example, suppose both answers generate 30 output tokens. Across the fixed 100 ms horizon both policies deliver 600 tokens/s. Serial service consumes 0.20 J/token and batching consumes 0.25 J/token. Yet batching delivers 0.133 qualified tasks/J compared with 0.083 for serial service. Choosing a different denominator reverses the ordering because the second serial answer misses its deadline. Predeclare the oracle, service limits and denominator so this choice cannot be made after seeing the result.

A counter on an accelerator board observes a different electrical boundary from a server inlet meter. Fix the start and end of the serving window, align the clocks, retain the raw samples, and compare a cumulative counter delta with a power integral when both are available. Agreement checks the internal consistency of the readings. Establish physical accuracy separately against an independent reference with a compatible domain. A missing endpoint, a counter reset or an unresolved short window can leave service throughput reportable while making J/task unavailable. Standardized inference workloads also specify scenarios and performance constraints. [MLCommons datacenter inference benchmarks](https://mlcommons.org/benchmarks/inference-datacenter/)

A hardware operating point adds another experimental variable. If clock limits, thermal state or memory activity change between policy arms, measured differences can combine policy and hardware effects. Record the observed clocks, device identity, limits and temperature through the window. For a supported intervention, balance order and change one setting on exclusive hardware. A read-only observability study can characterize correlations without claiming that a setting caused them.

## Independent reproduction

Export a versioned workload, arrival timestamps, token and completion events, meter boundaries and one immutable manifest per run. A verifier on another machine checks the signature against an independently supplied key, reconstructs service grades from the events, recomputes the energy eligibility decision, and compares the derived report. Test that changing a token, truncating the meter trace or submitting a valid signature for another workload fails verification. Even perfect cryptographic verification leaves the sensor's calibration as a separate scientific question.

## Rewards that a reviewer can reconstruct

Keep a vector with correctness, qualified completion, latency compliance, reliability, useful throughput, cost and eligible energy. Set hard service constraints before choosing an objective. For example, minimize mean board joules per qualified task subject to an agreed maximum timeout rate and exact outputs on a golden workload. Specify how to handle zero qualified tasks and unavailable energy. A mean constraint can hide a tenant or request class with severe tail violations; check those groups separately. Constrained policy search provides one mathematical formulation of an objective with explicit constraints. It does not supply deployment guarantees for an uncharacterized server. [Achiam et al., Constrained Policy Optimization](https://proceedings.mlr.press/v70/achiam17a.html)

Use one energy total per declared measurement boundary. Simultaneous requests share that total. Assigning it in full to every request doubles the charge for a pair. Per-request allocation requires a stated model and uncertainty. Retain a missing physical-energy reward when sensor scope, calibration or coverage fails. A compute-time proxy may still help debug scheduling. [Energy measurement and eligibility](board-energy.md)

## What logged decisions can identify

For a one-step decision with logged behavior probability b(a|s), target probability π(a|s) and eligible outcome y, an importance-weighted contribution is π(a|s)y/b(a|s). In a sequential episode the ratios accumulate along its history. If a behavior policy never batches urgent requests in a particular state, its records cannot identify the outcome of always batching them there. Counting how often batches appeared across all states does not recover that missing conditional probability.

Report the share of target decisions with support, the largest weights, and effective sample size, (Σw)²/Σw². Keep entire episodes and shared queues together in train/test splits and uncertainty estimates. A hundred requests under one congestion event do not provide a hundred independent replications. Doubly robust evaluation combines an outcome model with propensity corrections. Validate the outcome model on held-out episodes and examine overlap before interpreting its value estimate. [Jiang and Li, Doubly Robust Off-policy Value Evaluation](https://proceedings.mlr.press/v48/jiang16.html)

Behavior cloning asks whether a model can imitate observed actions. Agreement with the operator gives no evidence of improved efficiency. A simulator can compare actions outside historical support, but its predictions then depend heavily on its transition and service models. Test it on withheld arrival patterns, queue depths, cold starts and failed requests; publish the regions where its latency or energy predictions break down.

## From shadow decisions to an experiment

In shadow mode, timestamp the recommendation, available actions, policy version and baseline action. Measure recommendation latency, infeasible action rate and disagreement by queue state. Only the baseline action affects the server. A shadow recommendation has no observed counterfactual energy or latency label. To compare outcomes, predeclare a bounded intervention, match arrivals and initial cache conditions, balance policy order, and report uncertainty across independent windows. Preserve timeouts and abandoned work.

An open question for a first study is whether a policy that waits briefly for a batch still meets the oldest request's deadline under a shifted arrival distribution. Freeze the baseline, deadline, qualification oracle, drain rule and measurement domain before collecting the first comparison. The experiment can answer that narrow question even if no learned policy is ever deployed.
