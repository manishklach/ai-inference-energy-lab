# Building a Verifiable Evaluation Harness for AI Agents and Inference Infrastructure

An agent returns a correct answer on its second attempt. Did the system work? The user may have received a useful answer within the deadline. The first operation still failed. A release engineer needs both facts, and a researcher comparing costs needs the resources consumed by both attempts.

## Start with a check someone else can repeat

Consider a synthetic inventory task containing the entries A, A and B. The contract asks for the number of entries. An agent counts distinct identifiers and returns two. The grader compares that result with three and returns feedback explaining that duplicates count. One authorized revision uses the full list length. The second result qualifies. Preserve the original result, feedback, revised operation and independent check.

This example uses a closed vocabulary of operations with a deterministic oracle. For code submitted by an open-ended agent, isolate its execution, bound time and resources, and freeze the test and dependency versions. Record compile failures, test output and cancellation as outcomes. A passing suite establishes only the properties exercised by its checks.

## Follow the task across boundaries

Assign the task a trace identifier. Record a child span for each operation, model invocation or tool check, including the scheduled arrival, actual start, completion and clock domain where available. An end-to-end latency measured by a client answers a different question from a kernel duration measured on a device. A missing device sample should remain missing. Distributed trace context provides a way to link these observations across components. [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/)

## Give a second verifier enough evidence

Freeze the workload and runtime identities. A producer hashes each artifact and signs a receipt. An evaluator signs its decision and the receipt digest it evaluated. A separate verifier obtains trusted public keys and an expected decision digest through an independent channel, checks integrity, reconstructs outcomes from events and compares its derivation with the decision. Substituting the label or dropping the failed attempt should invalidate verification. Provenance records can connect an artifact to the inputs and process that produced it. [SLSA provenance](https://slsa.dev/spec/v1.1/provenance)

Signatures establish who attested to particular bytes under a trust configuration. A deterministic grader shared by two machines can still contain a common bug. Negative controls, boundary cases and an independently reviewed oracle address different failure modes.

## Study decisions before optimizing them

For each decision retain the observations available at the time, the allowed actions if known, the chosen action and its source. Preserve subsequent events as outcomes. For the inventory example, the first result and feedback are valid inputs to the revision; the corrected output would leak its label. Keep both attempts and all repeated instances of the same fixture together during evaluation.

A fixed policy can be examined in a randomized simulator with known action probabilities. Report support, effective sample size and uncertainty across independent episodes. A passive production trace may lack the alternative actions or the probability of selecting the observed one. Such a trace still enables descriptive analysis, but cannot by itself answer what a different scheduler would have achieved.

## Decide what the measurements support

Report correctness, service deadlines, reliability, attributable cost and eligible energy separately. A CPU fixture with no meter can establish that a revision corrected a result. It supplies no joule denominator. For a metered service, match energy and qualified-task boundaries, include the cost of failed attempts and disclose sensor scope and uncertainty. These distinctions let a reviewer reproduce a software decision while reserving physical claims for experiments able to support them.
