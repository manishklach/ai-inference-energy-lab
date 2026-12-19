"""Extract a local ev-board/1 input from a pinned serial traffic bundle."""

import argparse
import json
from pathlib import Path

from energybench.protocol import encode, require, sha
from energybench.verify import verify


def extract(folder, pin, source):
    # Verify the original report first. Rebind the exact bytes read for projection.
    verify(folder, pin)
    manifest = (folder / "manifest.json").read_bytes()
    require(sha(manifest) == pin, "manifest pin")
    raw = (folder / "trace.json").read_bytes()
    require(sha(raw) == json.loads(manifest)["trace"], "trace pin")
    trace = json.loads(raw)
    runtime = trace["runtime"]
    require(source in ("synthetic", "physical"), "source")
    require(source != "physical" or runtime["kind"] == "qwen", "synthetic runtime")
    m = trace["meter"]
    meter = None
    if m and trace["meter_error"] is None:
        meter = {k: m[k] for k in ("uuid", "start_ns", "end_ns", "start_mj", "end_mj")}
        # Do not invent call timings for older fixtures.
        keys = ("entry_ns", "monotonic_ns", "exit_ns", "power_mw", "status")
        meter["samples"] = [{k: row[k] for k in keys} for row in m["samples"]]
    return encode(
        dict(
            profile="ev-board/1",
            source=source,
            scope="board",
            clock="monotonic_ns",
            device=runtime["uuid"],
            origin_ns=trace["origin_ns"],
            stop_ns=trace["end_ns"],
            tail_ns=trace["requests"][-1]["end_ns"],
            meter=meter,
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--pin", required=True)
    p.add_argument("--source", required=True, choices=["synthetic", "physical"])
    args = p.parse_args()
    try:
        envelope = extract(args.folder, args.pin, args.source)
        require(len(envelope) <= 1048576, "meter exceeds profile size")
        with args.output.open("xb") as f:
            f.write(envelope)
    except (KeyError, ValueError, TypeError, OSError) as exc:
        p.exit(1, f"Cannot extract complete board fields: {exc}\n")
    print(json.dumps(dict(manifest_pin=args.pin, board_pin=sha(envelope))))
