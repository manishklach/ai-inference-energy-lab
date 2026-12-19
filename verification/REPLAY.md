# Local reproduction record

Checked the public source archive at 1efab11 on Windows with CPython 3.11.9. Baseline 99c5e7c passed the four useful-work tests before editing. Runtime package and CLI versions unchanged. These results cover local CPU execution only.

## Clean installation

In a fresh virtual environment, from the unpacked tree run the following commands. Dependency acquisition ends before offline tests. GPU Observatory is a separate package. It brings jsonschema, used for structural checks. The [solver](MODEL.md) has a separate development environment.

~~~sh
python -m pip install .
python -m pip install ./tools/gpu-dvfs-observatory
python -m pip check
python -m unittest discover -s tests -p test_useful_work_demo.py -v
~~~

Dependency check clean. In PowerShell enable the real-clock test for this session.

~~~powershell
$env:TRAFFIC_WALL = '1'
python -m unittest discover -s tests -v
python -m unittest discover -s tools/gpu-dvfs-observatory -v
~~~

75 tests passed in 59.124 seconds including the wall-clock test. 18 Observatory tests passed in 0.659 seconds. Zero failures and zero skips.

## Outside the source tree

From the root of the installed source checkout use a new empty sibling output directory, retaining the activated environment.

~~~powershell
$src = (Get-Location).Path
New-Item -ItemType Directory ../replay-output | Out-Null
Set-Location ../replay-output
energy-bench --help
energy-verify --help
qwen-burst --help
python -I "$src/tools/demo.py" trial
energy-bench freeze bursts plan.json
energy-bench run plan.json bundle
energy-verify bundle --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I "$src/tools/audit_traffic.py" bundle
python -I "$src/tools/step_demo.py" steps.json
python -I "$src/tools/audit_step.py" steps.json
python -I "$src/tools/audit_coding.py" "$src/examples/coding/task.json"
python -I "$src/tools/useful_work_demo.py" --out work.json
python -I "$src/tools/audit_useful_work.py" work.json --deadline-ms 550
python -I "$src/tools/draw_useful_work.py" work.json --check
Set-Location $src
~~~

Help resolved all three entry points. Both serial readers accepted the [published pin](../docs/traffic.md). The independent controls returned 60 JQA, 10 JQA and 8 JQT respectively. The [two-service table](README.md#challenge-a-claim) reproduced exactly with only reply 10 changing.

## Offline checks

~~~sh
python -I tools/audit_failure.py
python -I tools/audit_traffic.py examples/traffic
python -I -m energybench.kernel_trace examples/kernel/synthetic.json ef10bbf1004b52eafc6b1f8baa72c101f139830525c8bbd7ea6036bedb2648e8
python -I -m energybench.diagnose examples/traffic --pin f64f0549d052f1355d1f03ddafc7af7a60beaccb9fbb4af9def6ba695c6ecd83
python -I verification/conformance.py
python -I verification/conformance.py --check verification/expected.json
python -I verification/reference.py verification/cases/false-summary.json --pin dd431d96bf0e66d5a95e41a19cfb33613dbdcffc481d2e42938861bc7e76de4a
python -I verification/conformance.py --mutant
~~~

All positive checks passed. The final two commands intentionally exit 1 with SUMMARY despite integrity MATCH and a mismatch on boundary. All 21 input structures and reports passed JSON Schema 2020-12 validation with jsonschema 4.26.0. Structural validation includes semantically invalid records by design. Expected reports were initially generated from the reference. Independent checks include pencil calculations, explicit witnesses, exhaustive state projections and comparisons with the existing implementations. No external implementation was tested.

Run the [model commands](MODEL.md#reproduce) to inspect the 14 SAT witnesses and UNSAT queries. Two builds of the text report matched. Two generations of each [figure](../tools/draw_useful_work.py) from audited work.json produced identical bytes. Local browser previews of the README opening and SVGs used light and dark backgrounds at 375 and 704 CSS pixels. Text stayed inside the SVG bounds. Minimum calculated text/background contrasts exceeded 5.6 to 1. This is a local rendering check. GitHub rendering, assistive technology and external URL availability were outside the check.

In a Git checkout run `python -I tools/check_docs.py` for local links and anchors. The release package, workflows and original evidence files remain unchanged. There was no hosted run, hardware evaluation or physical calibration.
