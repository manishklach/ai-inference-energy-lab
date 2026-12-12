# From Inference Evaluation to Decision Intelligence: What Reinforcement Learning Can Teach Us

A latency trace tells an operator that a request waited. Can it tell them whether choosing a different batch would have helped? To answer that second question, an evaluation needs a decision record, an outcome, and evidence that the alternative was available in comparable conditions.

## Record what the decision maker knew

In an inference service, a state might include queue depth, free cache capacity and deadlines at dispatch. The action might be to launch a batch of four. In an agent, the state might include a failed tool call and remaining task budget. Its next action could be to retry or terminate. These are different decisions, made by different systems. A request timestamp alone cannot tell a reviewer which batch the scheduler considered.

A trajectory links those decisions in time. Keep an identifier for the episode, the observation clock, action source, admissible choices and eventual outcome. A retry may succeed immediately while consuming enough time to miss a later deadline. Label the delayed result at its actual time. Using it as an input to the earlier decision would leak the answer into the evaluation.

## A synthetic counterexample

Suppose two equally frequent request classes have different difficulty. A service chooses policy B for 80% of difficult requests and 20% of easy ones. B qualifies 55% of difficult requests and 95% of easy ones. Among requests assigned B, the expected qualification rate is 0.8 × 0.55 + 0.2 × 0.95 = **63%**. Assuming class-specific outcomes transfer to unassigned requests and load stays fixed, if the service used B for everyone, the expected rate would be **75%**. Both numbers are correct. They answer different questions.

If assignment probabilities are recorded and valid, importance sampling reweights each observed outcome by the target probability divided by the behavior probability. A rare action can then receive a large weight. Report the weight distribution, coverage by context and independent episode count. A doubly robust estimator combines a predicted outcome with a weighted residual. Its assumptions still need scrutiny, especially when actions affect later states. [Dudík, Langford and Li on contextual policy evaluation](https://arxiv.org/abs/1103.4601) · [Jiang and Li on sequential policy evaluation](https://arxiv.org/abs/1511.03722)

## Choose the outcome before optimizing

Start with a vector: correct output, qualified task completion, deadline compliance, cost and, where justified, physical energy. A fast wrong answer may violate a hard correctness constraint. An unanswered request still consumed resources. If only uncalibrated device power is available, report the proxy and its scope separately. An unsupported physical-energy component remains missing. [Choosing a denominator for inference energy](useful-answer.md)

| Evidence available | Analysis it can support |
|---|---|
| Timings and outputs under one fixed policy | Descriptive service outcomes |
| Balanced independent pairs with randomized order and a common workload | A paired estimate of the tested intervention |
| Context, supported alternatives, known assignment probabilities and eligible outcomes | Off-policy estimation with an uncertainty analysis |
| Alternatives never taken in relevant states | A prospective experiment to fill the coverage gap |

## Practical decision

Freeze one intervention and one workload. Compare independent windows, include the work that failed, and quantify uncertainty across windows. Before allowing a controller to act, evaluate it offline, then in simulation and shadow mode. Require an operator-approved rollout and a tested rollback path. The unresolved engineering question is often simple: which fields could explain a decision at the moment it was taken, and which became visible only afterward?
