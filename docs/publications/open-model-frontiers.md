# Measuring Intelligence Efficiency Across Open Models and AI Accelerators

Which system should serve the next request? A model can finish quickly by
truncating an answer. A scheduler can reduce median latency by dropping long
requests. A power trace can miss the most expensive part of a burst. Each
can produce an appealing number while making the service less useful.

## Start with a decision

Freeze the arrival trace, input text, allowed tools, answer rubric and
deadline before running either configuration. Declare the population, for
example 100 requests to extract invoice totals, including 20 documents with
multiple currencies. A qualified result must return the correct amount
and currency, satisfy the schema and arrive by the deadline. Score one
logical request once. Charge retries to the same serving window. Retain
failed attempts. If a label is missing, report how many decisions remain
unknown and withhold a definitive ranking.

For request i, let q_i be one when all required gates pass and zero for a
known failure. Over a complete window of duration T seconds with N requests,
Q = sum(q_i). Report Q/N, Q/T and, given eligible energy E, E/Q. If Q is
zero there is no finite measured energy per success. Dividing by generated
tokens answers a different question. Token counts can change with tokenizer
and verbosity even for identical business outcomes.

## Two experiments with different controls

| Contrast | Keep fixed | Record as potential confounders |
|---|---|---|
| Model release | Task population, rubric, device, serving limits | Tokenizer, template, precision, decoding and runtime changes |
| Accelerator | Checkpoint, tokenizer, input IDs, precision, decoding, service policy | Driver, compiler, kernels, host placement, cooling |

Compare different models by task outcomes. For a matched model on two
devices, record the first differing token and whether the outcome changed.
A different synonym may preserve meaning. A different decimal digit may
invalidate an invoice. Token equality alone cannot decide both cases.

## A worked frontier

All numbers below are invented for arithmetic. Each row receives the same
100 requests. Latency is the mean time to a terminal outcome across all
attempted requests, with timeouts retained at their deadline. The fictional
meter covers one board for the entire window.

| System | Q | Seconds | Mean ms | Q/s | Board J | J/Q |
|---|---:|---:|---:|---:|---:|---:|
| A | 90 | 10 | 80 | 9 | 900 | 10 |
| B | 96 | 8 | 70 | 12 | 1152 | 12 |
| C | 80 | 10 | 95 | 8 | 960 | 12 |
| D | 96 | 8 | 65 | 12 | unknown | unknown |

A configuration dominates another if it is at least as good on every
declared axis and strictly better on at least one. Among A, B and C,
A dominates C. A and B remain on the frontier because B gains speed and
quality at higher energy per success. A buyer requiring at least 95 correct
on-time answers would exclude A before optimizing energy.

D changes the question. On the common service axes D dominates B. There
is no basis for that conclusion on energy. Show a service frontier for all
four and an explicitly restricted energy analysis for A through C. Never
fill D with zero or quietly remove its failed measurement. A single table
cannot establish that D is the best deployment.

## Make the meter part of the experiment

Record sensor scope, native units, sampling times, counter endpoints, resets
and coverage. Integrate power using actual time intervals. Compare with
counter deltas over aligned boundaries and flag disagreement under a
predeclared rule. Two readings may share upstream electronics. Agreement
cannot establish independent physical accuracy. An external reference must
cover the same electrical boundary. See [board energy](board-energy.md)
and [independent verification](verification.md).

Count a shared window once. For a fleet estimate use total eligible energy
divided by total qualified work over the same windows. Averaging per-window
ratios equally gives a different estimate when volumes differ. Preserve
the number and workload mix of rejected windows to expose selection bias.

## Learn from decisions without inventing counterfactuals

Record visible queue state before dispatch, available actions, chosen
action, policy version and the eventual outcome. Keep correctness, delay,
failure, energy and cost separate. An agent choosing a tool and an inference
server choosing a batch act on different information.

A deterministic policy that always batches long requests provides no
observation of serving those same states singly. Importance weighting
requires support and known behavior probabilities. A fitted outcome model
does not repair missing support by itself. Start with balanced paired
interventions. Keep all variants of one input group in one data split.
Challenge a simulator against unseen real workloads before acting on its
predictions.

## Verify the result and repeat the experiment

1. **Replay.** A second verifier receives a trusted key and digest separately,
   authenticates the signed manifest and recomputes grades, meters and
   dominance from raw events. Change one byte and confirm rejection.
2. **Re-execute.** Run the frozen protocol again with a new run ID. Compare
   paired window differences, preserving failures and startup costs.
3. **Replicate.** Repeat across independently selected boards or sites.
   Report allocation count separately from request count. Estimate uncertainty
   by resampling independent groups while retaining both arms together.

A signature authenticates bytes. A rerun tests stability. Independent
replication tests how far the result travels. A useful next question is
whether the frontier survives a shift toward longer requests, or disappears
when uncertainty in the paired differences is included.

[Publications index](README.md)
