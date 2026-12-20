# Physical evidence selection · disclosure review

## One window on a consented board

**Collection blocked. Distribution withheld.** ENERGYEVAL-PUBLIC-01 is OWNED-BOARD-01 under a public alias. [Version 2](../verification/owned.json) preserves the even cadence and service contract and uses nine distinct ordered sums. Earlier plans and observations remain historical. Use only this version for a new capture. Start with the [CPU challenge](../verification/README.md#one-window-challenge).

The plan SHA-256 is `0bb5a3710059db93d3e941069a0c1d61fbfc977ff9af91ba37447244f3b2fede`. Register a unique attempt, UTC approval, source revision and plan pin independently before collection. Use a clean installed checkout and private storage. No remote transfers. First produce a **blank** rights record with `python -I tools/collect_owned.py template`. Keep completed records and signatures outside the checkout. The owner and operator must authorize this particular device, operation and telemetry. Counsel or the rights holder must clear the license, workload, outputs, labels, dependencies, timing fingerprints, permitted redactions, retention and limits of withdrawal. Mark unresolved distribution rights withheld. A populated form checks shape and dates only. Human verification of identity, written approval, exclusivity and terms remains mandatory. The collection record must keep release false. Later require independent review of exact manifest bytes and a separate distribution decision.

### Later authorized operator only

Use one owner-controlled exclusive Linux GeForce RTX 3090 24 GB, working NVML whole-board mJ counter and mW samples, no sharing or MIG, local model and tokenizer cache matching all seven pins. Use the [Linux dependencies](gpu-quickstart.md) and exact versions in the plan. Confirm driver compatibility, no competing graphics or compute users, independent access to interrupt the process, safe cooling and at least 100 MiB free beyond dependencies. Establish an owner-approved local timeout and energy allowance first. No clock writes. Capture diagnostic output privately. Never retry a failure automatically.

~~~sh
python -I tools/collect_owned.py plan
python -I tools/collect_owned.py preflight "$RAW" --collect-once "$FORM"
python -I tools/collect_owned.py capture "$RAW" --collect-once "$FORM"
python -I tools/collect_owned.py finalize "$RAW" --pin "$CHECKPOINT"
python -I tools/collect_owned.py export-preview "$RAW/preview" --pin "$MANIFEST"
python -I verification/owned.py "$RAW/preview" --pin "$MANIFEST"
~~~

Set RAW to a new private path and FORM to the approved private file. Save the capture checkpoint digest and final manifest digest separately. Preflight is static. Only explicit capture with the authorized record touches hardware. The operator must compare the source and environment, protect the original receipt and independently review the transformation before sharing anything. Recheck plan pin after capture. Raw includes UUID and diagnostic details. The preview is a candidate only. A hash detects changes relative to a trusted copy. It cannot prove ownership, origin or accuracy. No verifier can detect a consistently fabricated trace given a new trust root.

### Evidence dictionary

| File and class | Fields, units and source | Validation and missingness |
|---|---|---|
| Private intent, before, raw, complete, checkpoint | Attempt alias, NVML and CUDA identity, runtime, inputs, exact service events, cumulative ticks, unshifted monotonic ns, CPU and cleanup | Hash each member. Failure receipt on handled interruption. Preserve partial directories after a hard stop. No resumption of scored work. |
| owned.json, review | UTF-8 prompt plus assistant prefix, ordered input keys, revision, pins, policy, due ms, stopping rule | Exact plan bytes including LF. Hash input over canonical task JSON with LF. |
| service.json, review | Random device/run alias, source, logical/pair/id, base variant, due, enqueue, dispatch, batch and slot, token [ns,id] pairs, done, status, correct, timely | One logical attempt, null retry. Absent dispatch has no batch. Missing output fails qualification. Pending lacks done. Any residual work or overrun blocks this bounded preview. Errors remain private. |
| board.json, review | Same alias, first sample entry as time zero for both files. Exact service interval, last terminal event, enclosing counter endpoints at read exit and delta mJ relative to first tick. Poll entry, midpoint, exit ns, status and mW | Whole board, no partition. Preserve both offsets. Samples must bracket endpoints. Timing gaps over 250 ms or unresolved counter withhold energy. Tail uses the clipped service horizon. |
| service.json, review | Counter brackets, summed thread CPU ns inside sample calls, three pre-states then post-state [C, P-state, utilization %, throttle mask], drained marker | Optional unsupported utilization and throttle flags are null. Abort initial spread over 2 C, any start at least 85 C, changing starting P-state, identity drift or observed sharing. No continuous exclusivity guarantee. |
| result.json, timeline.svg and README.txt, review | Exact fraction string pairs, 20 ms target vs observed gaps, count, offsets, read span, tail ns, energy and scenario verdict | Recreate from evidence. Reject unexpected members, tampering and switched inputs. Withhold incomplete packages. Private-to-preview transform subtracts one clock and one energy origin, replaces hardware identity, and omits private runtime fields. |

Only the frozen nine offers count. No retries. Charge all idle, failed and waiting work in the gross boundary. A late correct answer is a service miss. Zero qualified means undefined efficiency. Thermal establishment follows a Hello warmup, fixed 2 s plus 30 s rest and three one-second-spaced starts. The 18 s horizon is fixed even if the host wakes late. Counter padding above 2% or disagreement above 10% with clipped linear interpolation blocks descriptive energy. A consistent single observation cannot establish a ranking.

### Uncertainty and later replication

Endpoint quantization for rounded ticks of size q contributes at most q to a difference under the ideal rounding assumption. mJ encoding alone does not establish q. For verified maximum power P, bracket widths plus service padding multiplied by P bound the associated time-placement error in joules after conversion to seconds. For a known curvature bound K, linear integration error is bounded by K times the sum of cubed sample intervals divided by 12. Without these assumptions leave the bounds unknown. Compare both phases of every-other-sample decimation to full cadence. This sensitivity cannot bound hidden transients. Call CPU time excludes scheduling overhead. Separate polling controls must measure its effect.

Before a comparison, fix six independent board-session pairs per primary contrast as an exploratory minimum for the existing sign interval. Balance clean/noisy and identical-policy order equally, use the same 32 s rest, match starting states and preserve drift, misses and exclusions. Treat repeated windows on a board as clustered. Keep one primary endpoint. Other subgroup tests are descriptive pending multiplicity control. Use [credible_effect](../verification/decision.py) with the larger of practical floor and worst matched sham, plus differential quantization, observer, clock, integration and bias bounds. Unknown bounds or insufficient independent units force abstention. An internally shared sensor bias may survive perfect agreement. For future unfunded BOARD-REF use synchronized slot and auxiliary rail instruments, load steps, idle references and repeats. Propagate channel calibration, time alignment and correlated errors before any accuracy claim.

**20 December 2026 review.** The public tree still has no complete physical replay. The synthetic [operator fixture](../verification/README.md#trace-to-decision) can be redistributed under the repository license. Never attach a physical label to its scripted clocks or energy.

## Historical revision 1 only

Archived procedure for interpreting earlier plans. Do not execute this version or mix its repeated tasks with revision 2.

**HOLD for consent and hardware authorization.** Can an outside reviewer reproduce gross board joules per correct, on-time answer from one newly collected record? No cloud rental or automatic retry is proposed. RTX-PUBLIC-02 measurements stay withheld. Only its published workload definition is reused. Never repackage an old attempt.

Before collection, preregister one unique attempt ID, clean source commit, plan hash, outcome rules and operator. Obtain signed consent from the independent owner of an exclusive GeForce RTX 3090 24 GB and the operator. Review authority to distribute prompts, tokens, timing and power samples, model and tokenizer terms, license and withdrawal limits. Keep consent, serials, environment, timestamps and raw records private. Record even failed starts and retain incomplete telemetry. One attempt ends the pilot regardless of result.

### CPU preparation

From the repository root with the project installed, use a fresh private directory outside Git. These commands exercise the workload definition and fabricated controls only.

```sh
energy-bench freeze even "$PRIVATE/plan.json" --protocol RTX-PUBLIC-02
python -m unittest discover -s tests -p test_rtx3090.py -k owned
```

Require plan SHA-256 `b9f9435abda08c6ad0d817dbdfa483a53ab65bcd9f23ed1f38242c83d631c9cf`. Check the seven [model and tokenizer hashes](../tools/check_rtx_prompt.py) and exact greedy outputs for Qwen3-0.6B revision `c1899de289a04d12100db370d81485cdf75e47ca`. CPU output checks cannot establish CUDA correctness or service eligibility.

### Future capture, only after separate authorization

Use Linux CPython 3.12, torch 2.8.0+cu128, Transformers 4.57.6, tokenizers 0.22.2, Triton 3.4.0 and flash-attn 2.8.3. Confirm installed sources match the registered commit. Privately record driver, package versions, power limit, starting temperature, other processes, warmup, meter resolution and device UUID before and after. Stop on sharing, identity drift, runtime mismatch or missing consent. Use the single-window CLI once, **never** the nine-window collection loop.

```sh
energy-bench run "$PRIVATE/plan.json" "$PRIVATE/raw" --backend qwen-metered --device 0
```

Preserve stdout, stderr, manifest pin and all raw files. Nine serial FIFO tasks arrive at 0, 2, ..., 16 seconds. The horizon is 18 seconds including idle time. Score exact digit and termination, first token within 500 ms and completion within 1,000 ms of scheduled arrival. Keep misses in the denominator of service attainment and their work in gross energy. Incomplete service records stay private. An eligible observation reports counter delta in mJ divided by 1,000 and then by qualified count. Zero qualified means undefined. No idle subtraction, host energy, phase attribution or savings claim.

Retain every power call with entry, midpoint, exit, status and mW. Require increasing counter, enclosing endpoints with at most 2% combined excess time, bracketed 20 ms target polling, gaps at most 250 ms, and integrated power within 10% of counter joules. Reject meter failures. Report both readings, signed difference, observed gaps, endpoint excess and post-service integral. Agreement is a consistency screen. Shared bias, sampling lag and observer cost remain unknown. One window cannot estimate repeatability, establish calibration or justify deployment.

### Private transformation and independent replay

After checking the original device identity, sign and independently pin a private receipt. Store the detached signature separately. Canonical receipt JSON uses sorted keys, no spaces and one final LF. Replace placeholders with lowercase hex digests and the 40-character commit. The consent digest covers the attempt registration and signed permissions.

```json
{"consent_sha256":"<consent>","manifest":"<raw manifest>","plan":"<plan>","profile":"OWNED-BOARD-01","source_commit":"<commit>"}
```

Verify signer authority and receipt externally. The packer checks content binding only. Preserve the original separately. Run from the checkout and transmit the resulting index pin independently to the authorized reviewer.

```sh
python -m tools.owned_board pack "$PRIVATE/raw" "$PRIVATE/receipt.json" "$PRIVATE/review" --pin "$RAW_PIN" --receipt-pin "$RECEIPT_PIN"
python -I tools/owned_board.py verify "$PRIVATE/review" --pin "$INDEX_PIN"
```

The six-file derivative removes the UUID, counter baseline and absolute monotonic origin. The independent standard-library reader regrades tokens and deadlines, checks the report, and binds the board projection to the same calls and endpoints. Run the [C++ reader](../verification/BOARD.md) on the derivative's board.json with the returned board pin. Reject disagreement or any unexpected file. Fabricated device-shaped inputs can pass numerical checks, so provenance stays UNATTESTED and disclosure stays WITHHOLD. Require independent review of source provenance, output rights and residual fingerprint risk plus explicit owner release approval.

## Alternative collection with consent

Use a new collection ID and participants who authorize redistribution before collection. Prefer an independently owned board with no shared workloads. Freeze an author-owned arithmetic task and exact typed answers, permissively distributable model and tokenizer revisions, deployment license, request roster, offers, deadlines, fixed horizon including post-service time, thermal matching and failure rules. Precommit paired order and repeated identical-service controls. First publish a single complete feasibility record with no comparative claim. Retain every failed or truncated attempt in the cohort manifest.

Derive an alias per collection. Save actual clock domain, boundary, raw counter units and resolution, sampled power timestamps, complete output and error events and observer configuration. Follow [the board reader](../verification/BOARD.md#use-existing-serial-evidence) with the actual supported serial evidence format. Unsupported formats stay blocked. Independently replay service eligibility with the frozen task oracle and reconcile the same window ID, clock, endpoint and offer counts. Never substitute the synthetic service join for physical qualification.

Require two checks before disclosure. A second engineer should verify all hashes from a clean checkout and reproduce the verdict including wrong-pin rejection. A rights reviewer must approve the license, attribution, sanitized keys, timing fingerprint risk and immutable download warning. Preserve the source separately and issue fresh hashes for approved derivatives. If a required fact cannot be shared, publish only a scoped summary. Revoking future access cannot retract downloaded copies.

**Original disclosure status as of 14 December 2026.** No physical bundle for the three protocols below is cleared here for public replay. [Claim ledger](research-progress.md#public-claim-ledger). This review uses published protocols and summaries. It includes no physical bundle, rights grant or new result. The inventory below is a checklist for custodians. File existence, eligibility and redistribution rights require separate inspection.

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
