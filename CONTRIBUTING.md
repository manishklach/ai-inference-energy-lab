# Contributing to AI Inference Power & Energy Lab

A useful first patch makes an inference result easier to challenge. You can do that without a GPU.

## Local setup

Start in the checkout root with Python 3.10 or newer. Create a virtual environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `. .venv/bin/activate` in a POSIX shell. Install both packages and run the CPU checks.

~~~sh
python -m pip install . ./tools/gpu-dvfs-observatory
python -m pip check
python -m unittest discover -s tests -v
python -m unittest discover -s tools/gpu-dvfs-observatory -v
python -I tools/check_docs.py
python -I tools/audit_traffic.py examples/traffic
python -I tools/audit_failure.py
gpu-dvfs export tools/gpu-dvfs-observatory/synthetic.jsonl sample-copy.jsonl
python -I -m gpu_dvfs.cli coverage tools/gpu-dvfs-observatory/synthetic.jsonl
~~~

Use a fresh output filename for export. Keep generated files out of commits. The single synthetic telemetry sample has no sampling gap estimate and cannot establish energy eligibility. Set `TRAFFIC_WALL=1` in the environment to include the optional real-clock CPU test. Reinstall after editing installed modules. [Generate a fresh bundle](README.md#run-the-cpu-benchmark) to check the packaged commands.

## Pick a boundary to test

- **Grading** — start with [traffic tests](tests/test_traffic.py). Change one deadline or output in a temporary copy. Check that the verifier rejects tampering and that the original still passes.
- **Instrumentation** — extend [Observatory tests](tools/gpu-dvfs-observatory/test_observatory.py) with an injected sensor response. Distinguish a valid zero, unavailable data and errors. Preserve native status and units.
- **Scientific review** — match one [capability](docs/product-capabilities.md) to an executable example. Document what evidence would disprove a claim.

## Citing a result

Cite *AI Inference Power & Energy Lab*, the [repository](https://github.com/manishklach/ai-inference-energy-lab), release tag or full commit, protocol, schedule and trusted manifest digest. Include the oracle, deadlines, denominator and sensor scope. Label the CPU fixture synthetic. For a historical summary cite the exact report revision and state whether you inspected the original evidence. Never attach credentials or customer traces.

## Challenge the score

Where would this metric mislead a team? Submit a public or synthetic task, expected answer, arrival pattern, deadline, measurement scope, failure case, expected verdict and one replay command. Keep customer prompts, credentials and production logs out of the submission.

For example, extend the [deadline replay](docs/traffic.md#what-did-a-joule-buy) with `python -I tools/audit_useful_work.py work.json --deadline-ms 399`. Both services answer correctly but even 400 ms misses this hypothetical limit. Expect zero qualified answers and undefined JQA for both, with all gross energy retained. Include the original 500 ms verdict alongside your example.

## Submit a focused change

[Open an issue](https://github.com/manishklach/ai-inference-energy-lab/issues) with the command, package and Python versions, expected result, observed result and a minimal synthetic input. Include a failing regression case for fixes. For a PR, report tests, skips, measurement scope and remaining uncertainty. Keep frozen evidence intact. Propose a separately versioned protocol for a changed oracle or scientific threshold.

Use material you have permission to share under the [MIT license](LICENSE). Exclude credentials, private prompts, unreviewed traces, provider logs and host identifiers. For security issues use private vulnerability reporting if available. Never put exploit details or secrets in a public issue. The [hardware validation guide](tools/gpu-dvfs-observatory/VALIDATION.md) describes separate, authorized tests. No hardware access is required for the steps above.
