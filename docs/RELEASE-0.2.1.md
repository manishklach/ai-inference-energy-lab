# v0.2.1 · Reproducible traffic and kernel replay

Source release for Python 3.10+. [PR #35](https://github.com/manishklach/ai-inference-energy-lab/pull/35) restores the example required to run the full CPU suite from a clean checkout. See the [file decisions](integration-0.2.1.md) and [previous release](RELEASE-0.2.0.md).

## What changes

A clean 0.2.0 source archive lacked the synthetic kernel input. This release restores the pinned bytes, narrows the ignore exception to that file and exercises the installed diagnostics in the traffic workflow. A new isolated audit test requires rejection of altered and missing traffic evidence. The Observatory validation guide now links to the current device query reference. No task, arrival, timing, hardware or measurement threshold changes.

## Reproduce from a clean source checkout

Use Python 3.10+ in a fresh virtual environment at tag `v0.2.1`. The examples and standalone auditor live in the source tree. Run the following once in an empty working copy from its root. The wall-clock control takes about 54 seconds.

~~~sh
python -m pip install . ./tools/gpu-dvfs-observatory
python -m pip check
TRAFFIC_WALL=1 python -m unittest discover -s tests
python -m unittest discover -s tools/gpu-dvfs-observatory
energy-bench freeze bursts plan.json
energy-bench run plan.json bundle
energy-verify bundle --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I tools/audit_traffic.py bundle
python -I tools/audit_traffic.py examples/traffic
python -I -m energybench.diagnose examples/traffic --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I -m energybench.kernel_trace examples/kernel/synthetic.json ef10bbf1004b52eafc6b1f8baa72c101f139830525c8bbd7ea6036bedb2648e8
~~~

In PowerShell set `$env:TRAFFIC_WALL="1"` before the first test command and omit its inline environment assignment.

## What the numbers mean

The [traffic example](traffic.md) schedules nine synthetic requests. Three satisfy the digit grader and both deadlines, five are late only and one is wrong and late. The gross window includes the idle tail. Simulated 10 W over 18 s gives 180 J, or 60 J per qualified answer and 1/60 qualified answers per joule. Missing or inconsistent meter evidence must suppress efficiency ratios. A trusted manifest pin detects altered bytes. The standalone auditor independently checks this fixture only.

The [kernel example](kernel.md) has 11 µs summed event time, 8 µs occupied time and a 10 µs span. It provides no kernel energy. The real Qwen path requires separate GPU dependencies. [Electrical and thermal discovery](../tools/gpu-dvfs-observatory/OPERATING.md) has offline controls. Hardware coverage, overhead and physical calibration require independent evidence. No hardware efficiency claim or policy deployment follows from this release.

## Rollback

For an application rollback, reinstall from the previous trusted source tag in a clean environment. To back out this integration in Git, revert the release metadata commit first, then run `git revert -m 1 91155bc` on a review branch. Rerun both suites and compare with the recorded base. A full revert restores the missing fixture defect. Prefer a targeted revert retaining the pinned example when possible. Keep historical tags and evidence intact.
