# Public platform review, 17 December 2026

Local candidate for owner review. Public main and the initial checkout both pointed at 57db015ecb2296e548ec31d81a8f8c2a2e6de369. No intervening merges or open PRs were present at audit. The local codex/public-platform-02 branch adds a stepped path while preserving the original threaded serial producer and fixture. All results below use public sources or constructed data.

## Scheduled traffic and public evidence reconciliation

| Original requirement | Already present | Added and verified | Remaining limits |
|---|---|---|---|
| Evidence trail and runnable example | README, research progress, Playbook, v0.4.0 memory and board examples | [Ledger](research-progress.md#public-claim-ledger) separates dates, summaries and CPU replay. [Method](evaluation-methodology.md), [quickstart](gpu-quickstart.md) and [Playbook](playbook/README.md) link to controls | Restricted aggregates retain original dates and scope. No new rights grant |
| Headline claims and physical disclosure | Historical chart, counted subset, [review](physical-review.md), [reference plan](board-power-validation.md), [RTX protocol](rtx-public-01.md) | Checked linked public summaries, both 70-window partitions, arithmetic contrasts, replay and classification | No authorized recording or exact allowlist supplied. Independent physical replay, replication and calibration remain unavailable |
| Compatible arrival contract | Request field present, serial schedules working. Batched harness submitted all prompts immediately | Stable due queue, monotonic ns, explicit CLI units, spaced and seeded traces, preserved burst default. See [migration](traffic.md#migration-and-physical-limits) | Submission and engine acceptance observable. Internal queue residence and first execution unknown |
| Timing, service and failure | Serial trace with deadline grading | Batched step traces, gap and tail accounting, timeout, rejection and cancellation controls. Service starts at due time | No asynchronous preemption of a blocked step. Physical tests pending |
| Gross measurement and useful work | Historical J/completion and serial screen | Shared energy screen, separate oracle and deadlines, pooled gross JQA, null outcomes, failure retention. [Whole task](../examples/coding) includes repair | Generic free text has no grader. Meter agreement cannot validate physical accuracy |
| Negative controls and tampering | Existing burst replay and verifier | [Scheduler tests](../tests/test_schedule.py), [independent reader](../tools/audit_step.py), [agent mutations](../tests/test_coding.py). Missing coverage invalidates energy separately | Readers pin particular teaching cases. No general-purpose certification of arbitrary engines |
| Figures, docs and free demonstration | Serial demo and prior release retained | [Four diagrams](traffic.md#scheduled-stepping) and [task timeline](../examples/coding/task.svg), reproducible from scripts | Illustrative only. No real training, integration or hardware claim |

## Review receipt

Clean local clone of ad245c4485814ba0b6d2d95955cb16a9973899fc, Windows, Python 3.11.9. The package installed in a fresh environment with no runtime dependencies. Exact commands below use relative output paths and the virtual environment's Python for installation and examples. The unit suites used the local Python 3.11.9 interpreter.

~~~powershell
$env:TRAFFIC_WALL="1"
python -m unittest discover -s tests
python -m unittest discover -s tools/gpu-dvfs-observatory
python -I tools/check_docs.py
python -m pip install --disable-pip-version-check .
qwen-burst --help
python -I tools/demo.py ../demo02b
python -I tools/audit_traffic.py examples/traffic
python -I tools/audit_failure.py
python -m energybench.memory --sweep --export ../memory02b
python -I tools/board_reference.py --export ../synthetic02b.json
python -I tools/step_demo.py ../step02b.json
python -I tools/audit_step.py ../step02b.json
python tools/draw_step.py ../step02b.json
python tools/audit_coding.py examples/coding/task.json --svg examples/coding/task.svg
~~~

- CPU suite passed 57 of 57 in 57.292 s including wall-clock controls. Observatory passed 18 of 18 in 0.615 s. Zero failures or skips. At this revision the checker found 669 local references across 87 Markdown documents with zero broken links. It counted external links and Mermaid blocks without fetching or rendering them.
- Installed CLI help, memory sweep, board simulation, failure replay and both traffic checks passed. The serial fixture retained 3/9 qualified and 60 simulated JQA with 48 J in the tail. Both readers rejected the damaged copy. The step control returned 2/4 and 10 simulated JQA. Coding replay reconstructed one task at 8 simulated JQT including 5 board J.
- Ran both drawing commands twice. All five SHA-256 values matched across runs. XML parsing passed. Git normalized Windows line endings on comparison. Reviewed new files and scanned additions for local paths, tokens and operator identifiers. No restricted evidence included.
- Proposed next minor release includes optional stepping and synthetic task replay, subject to approval. No version bump, publication, remote CI or hardware execution. No cloud cost.
