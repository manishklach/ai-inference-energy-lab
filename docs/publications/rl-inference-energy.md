# Reinforcement Learning for Energy-Efficient AI Inference: From Evaluation to Decision Intelligence

A serving team can increase the batch limit, wait for another arrival, or dispatch immediately. Which choice produces more correct answers within the deadline for a given energy budget? A trace can show what the server did. Answering what another policy would have achieved requires a comparison with support for that alternative.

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

