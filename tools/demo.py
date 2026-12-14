"""Create, independently audit and challenge the shipped CPU fixture."""
import json
from pathlib import Path
import runpy
import shutil
import sys
import tempfile

from energybench.cli import execute
from energybench.protocol import freeze, require
from energybench.verify import verify


def demonstrate(folder):
    standalone = runpy.run_path(str(Path(__file__).with_name("audit_traffic.py")))
    plan = freeze("bursts")
    pin, _ = execute(plan, folder, "fixture")
    require(pin == standalone["PIN"], "fixture changed")
    report = verify(folder, standalone["PIN"])
    independent = standalone["audit"](folder)
    require(independent["synthetic"] and report["scientific"] == "SYNTHETIC", "scope")
    with tempfile.TemporaryDirectory() as temp:
        copy = shutil.copytree(folder, Path(temp) / "copy")
        trace = copy / "trace.json"
        trace.write_bytes(trace.read_bytes() + b" ")
        try:
            verify(copy, pin)
        except ValueError as exc:
            if str(exc) != "hash trace":
                raise
        else:
            raise RuntimeError("edited trace accepted")
        try:
            standalone["audit"](copy)
        except ValueError as exc:
            if str(exc) != "fixture mismatch":
                raise
        else:
            raise RuntimeError("independent audit accepted the edit")

    rows = report["requests"]
    return dict(
        scope=report["scientific"],
        workload=dict(
            task=plan["task"],
            oracle="Expected digit token followed by EOS",
            arrivals_ms=[r["arrival_ms"] for r in plan["requests"]],
            first_token_ms=plan["ttft_ms"],
            completion_ms=plan["deadline_ms"],
            window_ms=plan["window_ms"],
        ),
        task=report["correctness"],
        service=report["service"],
        offered=len(rows),
        qualified=independent["qualified"],
        late_only=sum(r["correct"] and not r["on_time"] for r in rows),
        wrong_and_late=sum(not r["correct"] and not r["on_time"] for r in rows),
        accounting="Simulated window includes late and wrong answers and idle time",
        gross_j=report["eligible_j"],
        idle_tail_j=report["measurement"]["tail_integral_j"],
        j_per_qualified=independent["j_per_qualified"],
        independent_replay=independent["verified"],
        changed_copy="rejected by both verifiers",
        manifest_sha256=pin,
    )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I tools/demo.py NEW_DIRECTORY")
    print(json.dumps(demonstrate(Path(sys.argv[1])), indent=2))
