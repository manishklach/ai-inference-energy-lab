# Scientific Principles for Evaluating Useful Intelligence

A deployment team must decide whether a cheaper model can replace a working one. If the application consumes a strict object, an extra field can break the workflow even when the number is right. The evaluator can change the apparent winner without changing either model.

## What informs these principles

Eugene Yan's [Task-Specific LLM Evals that Do & Don't Work](https://eugeneyan.com/writing/evals) describes practical choices for different output types, the continuing role of human assessment and how consequences influence standards. We draw on those ideas in principles 1 through 6. The operational rules below are our interpretation. Principles 7 through 12 extend them to trace evidence, measurement, datasets and optimization. This project is independent of Yan.

1. **Evaluate the actual task.** Sample inputs from the decision being made. Keep malformed requests, rare formats and tool failures visible. Describe deployment traffic separately from stress tests.
2. **Use task-specific success criteria.** An extractor can be checked against typed fields. A summary needs separate judgments about support and relevance. A translation must preserve meaning for the target audience. An agent must achieve an authorized final state.
3. **Validate the evaluator.** Give it both accepted examples and plausible failures. Include valid but unusual formats. Measure false acceptance, false rejection and how often it declines to decide.
4. **Separate dimensions.** Report factual accuracy, completeness, relevance, safety, reliability, latency and energy separately. A fast response cannot compensate for a privacy violation.
5. **Calibrate against human judgment.** Ask qualified reviewers to label independently before seeing scores or one another's decisions. Keep original votes after adjudication. Agreement can reflect shared mistakes. [Follow three identical announcements back to their source](../verification/README.md#when-do-three-notices-count-as-one-source) in a synthetic planetarium exercise.
6. **Match standards to risk.** A private draft and an irreversible external action have different costs of error. Specify which errors block release, who can clear them and what happens when evidence is inconclusive.
7. **Preserve failure evidence.** Retain authorized original inputs, outputs, tool events, timeouts and scorer exceptions under access controls. Distinguish a failed task from an unavailable evaluator. Do not collect inaccessible internal reasoning.
8. **Version the instrument.** Freeze the reference, rubric, parser, model revision, thresholds, service objective and calibration population before a comparison. Replay a new version alongside its predecessor.
9. **Limit the claim.** Ask which languages, task families and hardware placements were represented. A change on one slice does not establish a general model ranking.
10. **Optimize useful intelligence.** Count work that satisfies the task and service requirements. Charge failed attempts to their window. Report tokens separately. A hardware recommendation requires matched workloads and verified quality.
11. **Preserve uncertainty.** Mark ambiguous references and missing measurements explicitly. Give plausible bounds when the denominator is uncertain. Exclude unsupported labels from training and abstain from selecting a policy.
12. **Require independent verification.** Provide a trusted verifier with frozen artifacts, source identities, signatures and reproduction instructions. Reconstruct the decision from original observations. A valid signature cannot establish the correctness of a label or calibrate a meter.

## Choosing evidence by task

| Decision | Useful evidence | Counterexample to test |
|---|---|---|
| Flag a rare class | Precision and recall at the operating point, prevalence and score overlap | Strong ranking with too many false alerts |
| Populate a record | Missing, unexpected and wrong fields plus strict schema validation | Plausible value under the wrong key |
| Summarize a record | Source support by claim, salience, omissions and length | A faithful answer that omits the decision |
| Translate instructions | Bilingual review by direction, domain and severity | Fluent reversal of a negation |
| Screen for copied passages | Licensed corpus, matched spans, near matches and human review | Standard boilerplate with high overlap |
| Check safety | Separate harmful compliance and false refusal by prompt group | Benign content incorrectly blocked |
| Execute an agent workflow | Authorized calls, interpreted results, retries, state diff and cost | A success message after a failed write |

Run the [synthetic exercise](evaluation-methodology.md) to see how one evaluator error changes the apparent energy result. See also [execution assurance](publications/execution-assurance.md) and [training coverage](publications/scientific-training.md).
