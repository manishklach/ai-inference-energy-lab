# Can a failed run still be reproducible?

Consider a synthetic service test. Two requests must return token sequences
[7, 8] and [9]. A board meter reports 240 J. The service log has both
answers, but the last power sample is earlier than the final token.

**Which statements can a reviewer defend?** A correct answer, a complete
trace, a supported energy comparison and a replicated result each require
different evidence. A single green status obscures these distinctions.

## Freeze before allocating

Store the hypothesis, claim, model and tokenizer revisions, image digest,
ordered inputs, arrival plan, oracle, measurement boundary, rejection rules
and independent replication unit in one versioned record. Give the reviewer
a digest through a trusted channel. Changing a prompt after seeing the
result creates a new experiment. Keep the rejected version.

Check three identities separately. Compare what was ordered, what the
provider reports and what a read-only device query returns. Compare the
architecture, visible count, partition state, memory, driver and runtime.
A matching product name cannot establish that the intended device was
visible. Record the device identifier and bus address privately. Repeat
the check before inference. If they differ, stop, preserve the allocation
and guest records, and confirm cleanup. A discrepancy alone cannot explain
a scheduler's decision.

## Try the failure controls

Run `python tools/assurance_example.py` on CPU. The example contains only
invented identifiers and events.

| Case | Execution | Service | Board energy |
|---|---|---|---|
| Complete | Admitted | Correct | Arithmetic only |
| Last power sample missing | Admitted | Correct | Abstain |
| Unexpected device | Rejected | Unobserved | Abstain |
| Reordered output | Admitted | Incorrect | No qualified comparison |

Two equal readings of 120 W separated by 2 s integrate to 240 J under
linear interpolation. The missing final reading removes the right boundary.
Extrapolating the last sample would introduce an assumption. Even with
complete coverage, two software interfaces may share a sensor. Establishing
physical accuracy needs a separately validated reference over the same
electrical domain and time interval. Wall energy includes other components.

## Independent review

1. Verify a detached signature against a separately trusted key and check
   every artifact against the pinned manifest. A digest stored with a
   modified file is insufficient.
2. Rebuild requests, attempts, token order, clock boundaries and terminal
   outcomes from the originals. Mark unavailable observations explicitly.
   A retry does not erase an earlier failure.
3. Recompute the task decision and energy arithmetic separately. Preserve
   gaps, error codes, acquisition overhead and stop conditions. The example
   illustrates the decision logic only. It does not implement cryptographic
   verification, hardware discovery or sensor calibration.
4. Record independent placements and matched controls. Many windows in
   one process can reveal variability within that process. They cannot
   establish replication across boards.

For a deployment team, the useful artifact may be a reproducible rejection.
For a modeling team, the same record might inform failure classification
while remaining ineligible as a physical energy label. Check permission
for each use. An open question is how much instrumentation can be removed
before a rare failure becomes impossible to distinguish from missing data.

See [measurement duration](board-energy.md), [the release gate](release-gate.md)
and [prediction boundaries](prediction-boundaries.md).
