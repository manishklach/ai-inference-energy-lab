# Public integration review for 0.2.1rc1

Base tree `7ad18b17bd74643425a3604684c8bc0a1e11412f`. GitHub reports #1–18, #28 and #34 merged. #19–27 and #29–33 closed without a GitHub merge. All 34 heads are ancestors of this base. #35 is the only proposed change in this review. No unresolved review threads appeared in the snapshot.

## File decisions

Read each row across both file columns. Paths are repository-relative. **Already integrated** means matching Git blob IDs at the PR head and base tree. **Superseded** means the base retains a later implementation or edit, including routine navigation changes. The retired candidate notes in #30–32 became [0.2.0](RELEASE-0.2.0.md). The final column also includes redundant older index entries. No competing implementation, restricted data or conflicting branch needs to be imported. Compare PR files with `git ls-tree -r <head>` and `git ls-tree -r 7ad18b1` after fetching the PR heads. Counts include files repeated across PRs.

| PR and head | Target at review | Already integrated | Superseded |
|---|---|---|---|
| #1 `760e91e89` | `main` | `docs/publications/accelerator-data.md`<br>`docs/publications/board-energy.md`<br>`docs/publications/intermittent.md`<br>`docs/publications/phase-energy.md`<br>`docs/publications/prefix-caching.md`<br>`docs/publications/useful-answer.md`<br>`docs/publications/verification.md` | `README.md`<br>`docs/publications/README.md` |
| #2 `e58e0f033` | `main` | — | `README.md`<br>`docs/publications/README.md` |
| #3 `24465ed27` | `main` | `docs/publications/failure-or-missing-evidence.md`<br>`docs/publications/three-layers-of-truth.md` | `README.md`<br>`docs/publications/README.md` |
| #4 `18b7d8e91` | `main` | `docs/publications/cold-start-agent-replay.md`<br>`docs/publications/failed-work-accounting.md` | `docs/publications/README.md` |
| #5 `328a6a3ae` | `main` | `docs/publications/agent-trace-benchmarks.md`<br>`docs/publications/comparing-accelerators.md` | `README.md`<br>`docs/publications/README.md` |
| #6 `b18de1f47` | `main` | `docs/publications/blackwell-qualification.md` | `docs/publications/README.md`<br>`docs/publications/counter-replay.md` |
| #7 `9854d0ac5` | `main` | — | `docs/publications/README.md`<br>`docs/publications/decision-intelligence.md` |
| #8 `7d89b4d88` | `main` | `docs/dataset-access.md`<br>`docs/datasets-for-ai-labs.md`<br>`docs/datasets-for-semiconductor-research.md`<br>`docs/publications/research-ready-datasets.md`<br>`docs/research-datasets.md` | `README.md`<br>`docs/publications/README.md` |
| #9 `773a67709` | `main` | `docs/publications/verifiable-evaluation-harness.md` | `docs/publications/README.md` |
| #10 `edb53a3a2` | `main` | `docs/publications/finding-evaluation-metrics.md` | `docs/publications/README.md` |
| #11 `1602b10ed` | `main` | `.github/workflows/gpu-dvfs-observatory.yml`<br>`docs/publications/understanding-gpu-dvfs.md`<br>`tools/gpu-dvfs-observatory/compare.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/__init__.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/research.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/sample.schema.json`<br>`tools/gpu-dvfs-observatory/pyproject.toml`<br>`tools/gpu-dvfs-observatory/synthetic.jsonl` | `.gitignore`<br>`README.md`<br>`docs/gpu-dvfs-observatory.md`<br>`docs/publications/README.md`<br>`harness.py`<br>`tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/adapters.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/cli.py`<br>`tools/gpu-dvfs-observatory/test_observatory.py` |
| #12 `b9881fde2` | `main` | `docs/publications/faster-and-energy.md`<br>`docs/publications/intelligence-per-watt.md`<br>`docs/publications/low-power-inference.md`<br>`docs/publications/telemetry-to-task.md` | `README.md`<br>`docs/publications/README.md`<br>`docs/research-roadmap.md`<br>`tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/adapters.py`<br>`tools/gpu-dvfs-observatory/test_observatory.py` |
| #13 `920eb884a` | `main` | — | `README.md`<br>`docs/publications/README.md`<br>`docs/publications/rl-inference-energy.md`<br>`docs/research-progress.md` |
| #14 `195e95d52` | `main` | — | `docs/publications/README.md`<br>`docs/publications/release-gate.md` |
| #15 `bfa0c232f` | `main` | `docs/publications/hybrid-inference.md` | `docs/publications/README.md` |
| #16 `7484b6d26` | `main` | `docs/publications/open-model-frontiers.md` | `docs/publications/README.md` |
| #17 `44ff93036` | `main` | `docs/dataset-access.md`<br>`docs/datasets-for-ai-labs.md`<br>`docs/datasets-for-semiconductor-research.md`<br>`docs/publications/agent-trace-benchmarks.md`<br>`docs/publications/blackwell-qualification.md`<br>`docs/publications/cold-start-agent-replay.md`<br>`docs/publications/comparing-accelerators.md`<br>`docs/publications/counter-replay.md`<br>`docs/publications/decision-intelligence.md`<br>`docs/publications/deployment-failure-boundaries.md`<br>`docs/publications/failed-work-accounting.md`<br>`docs/publications/failure-or-missing-evidence.md`<br>`docs/publications/faster-and-energy.md`<br>`docs/publications/finding-evaluation-metrics.md`<br>`docs/publications/hybrid-inference.md`<br>`docs/publications/intelligence-per-watt.md`<br>`docs/publications/low-power-inference.md`<br>`docs/publications/open-model-frontiers.md`<br>`docs/publications/release-gate.md`<br>`docs/publications/research-ready-datasets.md`<br>`docs/publications/rl-inference-energy.md`<br>`docs/publications/telemetry-to-task.md`<br>`docs/publications/three-layers-of-truth.md`<br>`docs/publications/verifiable-evaluation-harness.md`<br>`docs/research-datasets.md` | `README.md`<br>`docs/publications/README.md`<br>`docs/research-progress.md`<br>`docs/research-roadmap.md` |
| #18 `d6e8fad74` | `main` | `docs/publications/architecture-aware-efficiency.md` | `docs/publications/README.md` |
| #19 `42d2f7371` | `codex/architecture-efficiency` | — | `README.md`<br>`docs/publications/README.md`<br>`docs/research-progress.md`<br>`docs/research-roadmap.md`<br>`tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/cli.py`<br>`tools/gpu-dvfs-observatory/test_observatory.py` |
| #20 `2b89aa1a5` | `codex/m15c-public` | `docs/publications/scientific-knowledge.md` | `docs/publications/README.md`<br>`docs/research-progress.md` |
| #21 `ea8146258` | `codex/m16-public` | `docs/publications/execution-traces.md` | `docs/publications/README.md` |
| #22 `51e15a687` | `codex/m17-public` | `docs/publications/memory-boundaries.md`<br>`docs/publications/prediction-boundaries.md` | `README.md`<br>`docs/platform.md`<br>`docs/publications/README.md`<br>`docs/research-progress.md`<br>`docs/research-roadmap.md`<br>`tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/cli.py`<br>`tools/gpu-dvfs-observatory/test_observatory.py` |
| #23 `f894711ea` | `codex/m21-methods` | `docs/publications/storage-to-silicon.md` | `docs/publications/README.md` |
| #24 `a45c25d32` | `codex/m22-storage` | `tools/release_example.py` | `.gitignore`<br>`README.md`<br>`docs/gpu-dvfs-observatory.md`<br>`docs/publications/README.md`<br>`docs/research-progress.md`<br>`docs/research-release.md`<br>`docs/research-roadmap.md`<br>`tools/gpu-dvfs-observatory/README.md` |
| #25 `cbedb4a79` | `codex/public-research-release` | `docs/publications/execution-assurance.md`<br>`tools/assurance_example.py` | `README.md`<br>`docs/publications/README.md` |
| #26 `d0e0d43a1` | `codex/m23-assurance-public` | `docs/publications/scientific-training.md`<br>`tools/coverage_example.py` | `README.md`<br>`docs/publications/README.md` |
| #27 `0508991c8` | `codex/m24-public` | `docs/evaluation-methodology.md`<br>`docs/evaluation-principles.md`<br>`tools/useful_work.py` | `README.md`<br>`docs/publications/README.md` |
| #28 `96646fe2f` | `main` | `.github/workflows/traffic.yml`<br>`board_energy.py`<br>`docs/traffic.md`<br>`energybench/__init__.py`<br>`energybench/cli.py`<br>`energybench/protocol.py`<br>`energybench/traffic.py`<br>`energybench/verify.py`<br>`examples/traffic/.gitattributes`<br>`examples/traffic/manifest.json`<br>`examples/traffic/plan.json`<br>`examples/traffic/report.json`<br>`examples/traffic/trace.json`<br>`harness.py`<br>`qwen_compact.py`<br>`tests/test_traffic.py`<br>`tests/test_wall.py`<br>`tools/audit_traffic.py` | `.gitignore`<br>`README.md`<br>`pyproject.toml` |
| #29 `7e657bd6f` | `codex/public-traffic` | `tools/gpu-dvfs-observatory/VALIDATION.md`<br>`tools/gpu-dvfs-observatory/audit_pair.py`<br>`tools/gpu-dvfs-observatory/overhead.py`<br>`tools/gpu-dvfs-observatory/test_pair.py` | `tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/adapters.py` |
| #30 `a0d93fcb1` | `codex/observatory-controls` | — | `README.md`<br>`docs/RELEASE-0.2.0rc1.md`<br>`docs/publications/README.md`<br>`docs/research-progress.md`<br>`docs/research-roadmap.md` |
| #31 `58fd2d1cf` | `codex/replay-rc` | `docs/kernel.md`<br>`energybench/kernel_trace.py`<br>`examples/kernel/.gitattributes`<br>`tests/test_kernel_trace.py` | `README.md`<br>`docs/RELEASE-0.2.0rc1.md` |
| #32 `e62c52846` | `codex/kernel-example` | `docs/scientific-data-platform.md`<br>`energybench/diagnose.py`<br>`tests/test_diagnose.py` | `README.md`<br>`docs/RELEASE-0.2.0rc1.md`<br>`docs/autonomous-research.md`<br>`docs/platform-architecture.md`<br>`docs/product-capabilities.md`<br>`docs/product-roadmap.md`<br>`docs/product-strategy.md`<br>`docs/research-progress.md`<br>`docs/research-roadmap.md` |
| #33 `1c1b1747f` | `codex/platform-guide` | `docs/product-strategy.md` | `docs/autonomous-research.md`<br>`docs/platform-architecture.md`<br>`docs/product-capabilities.md`<br>`docs/product-roadmap.md` |
| #34 `b971b6109` | `main` | `docs/gpu-dvfs-observatory.md`<br>`docs/product-roadmap.md`<br>`tools/gpu-dvfs-observatory/OPERATING.md`<br>`tools/gpu-dvfs-observatory/README.md`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/adapters.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/cli.py`<br>`tools/gpu-dvfs-observatory/gpu_dvfs/operating.py`<br>`tools/gpu-dvfs-observatory/synthetic-amd.jsonl`<br>`tools/gpu-dvfs-observatory/synthetic-nvidia.jsonl`<br>`tools/gpu-dvfs-observatory/test_operating.py` | — |

## Decisions on overlapping branches

* #1–18 supplied articles, the original monitoring code and later editorial consolidation. Preserve the current publication index and amended articles. Restoring older snapshots would undo subsequent coverage and CLI checks.
* #19–27 extend #18 in order. Preserve the current coverage checker, boot checks, research guides and examples. Historical navigation and release summaries would duplicate the product map.
* #28 supplies traffic execution, qualification and replay. #29 adds matched polling controls. Keep #34’s later read-only sensor discovery alongside those controls. The current adapter extends the older fields interface.
* #30’s candidate guidance was superseded at release. #31’s kernel code and tests are present, but the referenced example was ignored before commit. This was the functional gap in a clean checkout. #32’s diagnosis and architecture and #33’s feedback gates survive release wording edits. The product roadmap also incorporates #34’s hardware validation gate.
* No historical branch requires a merge or cherry-pick. Keep the existing schemas, thresholds and roadmap. Physical validation, learning from reviewer feedback and automated hardware changes are outside this patch.

## Proposed #35 against main

| Classification | Files | Disposition |
|---|---|---|
| Valuable and missing | `examples/kernel/synthetic.json`, `.gitignore` | Recover only the public example matching the pre-existing SHA-256. Permit that exact path. |
| Valuable and missing | `.github/workflows/traffic.yml`, `tests/test_release_evidence.py` | Trigger on fixture changes, run installed diagnostics and exercise independent replay with damaged and missing inputs. |
| Valuable and missing | `docs/kernel.md`, `tools/gpu-dvfs-observatory/VALIDATION.md` | Document the fixture gap and repair the vendor reference. |
| Valuable and missing | `README.md`, `docs/integration-0.2.1.md`, `docs/RELEASE-0.2.1.md`, `pyproject.toml` | Connect public evidence, limitations, provenance and candidate packaging. |

See [release checks and rollback](RELEASE-0.2.1.md). This matrix records the pre-merge snapshot. The owner approved [#35](https://github.com/manishklach/ai-inference-energy-lab/pull/35), merged at `91155bc`.
