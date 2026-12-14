# Physical evidence selection · disclosure review

**Disclosure status as of 14 December 2026.** No physical bundle for the three protocols below is cleared here for public replay. [Claim ledger](research-progress.md#public-claim-ledger). This review uses published protocols and summaries. It includes no physical bundle, rights grant or new result. The inventory below is a checklist for custodians. File existence, eligibility and redistribution rights require separate inspection.

| Candidate | What can be tested | What prevents a stronger claim |
|---|---|---|
| [RTX-PUBLIC-02](rtx-public-01.md) · first choice | Frozen conditional digit completion connects prompt tokens, outputs, deadlines and a board window under one independent reader. | Require at least one eligible window with qualified work. CPU success cannot establish GPU qualification. Never select only successful windows. |
| [RTX-PUBLIC-01](rtx-public-01.md) · companion | Same schedules, free-form instruction. Test whether completed work fails qualification and forces an undefined ratio. | A zero denominator supports abstention only. Prompt protocols differ. Never pool them. |
| [RTX-PUBLIC-03](rtx-public-03.md) · diagnostic | Test for reporting delays after cutoff. | Recovery readings cannot retroactively change the original boundary. |
| [Earlier traffic and H200 studies](research-progress.md#five-research-findings) | Historical scheduling and phase questions. | Completion and isolated operations cannot supply the strict qualified-answer denominator. |

## Minimum proposed release

1. Freeze the source revision, driver and runtime versions, model and tokenizer pins, task definition, scheduled arrivals, deadline origin, drain and stopping rules. Identify the observation unit and number of independent placements.
2. Include the review index, original per-window manifests, plans, complete token streams and timestamps, queue and failure events, meter endpoints, samples, coverage diagnostics and reports. Reconcile every expected cell against starts, stops and partial attempts. A missing cell precludes a complete schedule comparison.
3. Keep private originals immutable. Check prompt and output rights, model terms, provider restrictions, third-party code, consent and commercial sensitivity. Exclude credentials, account IDs, device identifiers, controller paths, private logs and cost records. Review nested metadata too. If required fields need redaction, stop and design a separately labeled derivative with new hashes and an audited mapping. Never claim an edited file matches the original digest.
4. Obtain written permission for the precise files and license. The code license alone does not grant data rights. Require a second disclosure review and owner approval of the exact release digest before distribution.

## Independent challenge after clearance

Obtain the reviewed source and trusted index pin from a channel independent of the bundle. In a clean checkout with only Python, run

~~~sh
python -I tools/audit_rtx3090.py "$REVIEW" --pin "$PIN"
~~~

Compare the returned windows and per-schedule summary against the frozen order. Independently recount exact digit and EOS matches inside both deadlines. Divide the full eligible window counter delta by that count only when positive. Reject edited or missing members and a wrong pin. Preserve undefined outcomes. Report all window values and spread by schedule, including the direction under sampled-power integration. Do not promote a ranking if plausible meter or order uncertainty reverses it.

Replay checks arithmetic against a trusted pin. Attribution to an authentic device needs independent provenance. [Electrical validation](board-power-validation.md) needs a reference on all board inputs. Independent replication needs a new allocation and protocol approval. None follows from a matching hash.
