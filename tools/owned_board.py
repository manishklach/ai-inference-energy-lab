"""OWNED-BOARD-01. Offline review only. No upload, grant or device access."""

import argparse
import json
from pathlib import Path
import re
import runpy
import tempfile

HERE = Path(__file__).resolve().parent
A = runpy.run_path(str(HERE / "audit_rtx3090.py"))
board = runpy.run_path(str(HERE.parent / "verification/board.py"))["audit"]
check, digest, canonical = A["check"], A["digest"], A["canonical"]
PROFILE = "OWNED-BOARD-01"
PROTOCOL = "RTX-PUBLIC-02"  # public workload definition only
PLAN = A["PINS"][PROTOCOL]["even"]


def fields(obj, names):
    check(set(obj) == set(names.split()), "unexpected or missing field")


def inspect_trace(t):
    fields(
        t, "origin_ns end_ns requests meter meter_error partial_samples inputs runtime"
    )
    check(t["meter_error"] is None and t["partial_samples"] == [], "partial telemetry")
    m = t["meter"]
    fields(
        m,
        "uuid start_ns end_ns start_mj end_mj samples seconds joules "
        "average_watts requested_poll_ms counter_resolved",
    )
    for sample in m["samples"]:
        fields(sample, "entry_ns monotonic_ns exit_ns power_mw status")
    for row in t["requests"]:
        fields(row, "id due_ns arrival_ns start_ns end_ns tokens status error")
    return m


def replay(folder, pin):
    names = {
        "plan.json",
        "trace.json",
        "report.json",
        "manifest.json",
        "board.json",
        "index.json",
    }
    check(
        {p.name for p in folder.iterdir()} == names
        and all(p.is_file() and not p.is_symlink() for p in folder.iterdir()),
        "review inventory",
    )
    idx = A["read"](folder / "index.json", pin)
    fields(idx, "profile plan manifest board disclosure")
    check(
        idx["profile"] == PROFILE
        and idx["plan"] == PLAN
        and idx["disclosure"] == "WITHHOLD",
        "review profile",
    )
    result, _, _ = A["window"](folder, idx["manifest"], "even", PROTOCOL)
    t = json.loads((folder / "trace.json").read_bytes())
    m = inspect_trace(t)
    check(
        m["start_mj"] == 0 and m["samples"][0]["entry_ns"] == 0, "unredacted baseline"
    )
    envelope = A["read"](folder / "board.json", idx["board"])
    meter = {k: m[k] for k in "uuid start_ns end_ns start_mj end_mj samples".split()}
    expected = dict(
        profile="ev-board/1",
        source="physical",
        scope="board",
        clock="monotonic_ns",
        device=A["ALIAS"],
        origin_ns=t["origin_ns"],
        stop_ns=t["end_ns"],
        tail_ns=t["requests"][-1]["end_ns"],
        meter=meter,
    )
    check(canonical(envelope) == canonical(expected), "different board window")
    meter_check = board(canonical(envelope), idx["board"])
    check(
        meter_check.get("status") == "CONSISTENT"
        and meter_check["gross_mj"] == m["end_mj"],
        "board replay",
    )
    times = [row["monotonic_ns"] for row in m["samples"]]
    duration = m["end_ns"] - m["start_ns"]
    excess = duration - (t["end_ns"] - t["origin_ns"])
    return dict(
        samples=len(times),
        max_gap_ns=max(b - a for a, b in zip(times, times[1:])),
        endpoint_excess_ns=excess,
        endpoint_excess_fraction=excess / duration,
        tail_duration_ns=t["end_ns"] - t["requests"][-1]["end_ns"],
        sampled_minus_counter_j=round(result["integrated_j"] - result["board_j"], 9),
        profile=PROFILE,
        provenance="UNATTESTED",
        disclosure="WITHHOLD",
        calibration="UNASSESSED",
        observation=result,
        board_pin=idx["board"],
        absolute_relative_error=meter_check["absolute_relative_error"],
    )


def pack(raw, pin, out, receipt, receipt_pin):
    from tools.capture_rtx3090 import candidate, save
    from tools.extract_board import extract

    # A private external receipt binds the collection to an independently held
    # consent record. Hashes do not authenticate the signatory or origin.
    record = A["read"](receipt, receipt_pin)
    fields(record, "profile plan manifest consent_sha256 source_commit")
    check(
        record["profile"] == PROFILE
        and record["plan"] == PLAN
        and record["manifest"] == pin
        and re.fullmatch("[0-9a-f]{64}", record["consent_sha256"])
        and re.fullmatch("[0-9a-f]{40}", record["source_commit"]),
        "collection binding",
    )
    check(
        not out.exists() and raw.resolve() not in out.resolve().parents,
        "fresh sibling required",
    )
    manifest = A["read"](raw / "manifest.json", pin)
    check(manifest["plan"] == PLAN, "wrong plan")
    t = A["read"](raw / "trace.json", manifest["trace"])
    m = inspect_trace(t)
    check(m["uuid"] != A["ALIAS"], "already aliased")
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staged = Path(tmp) / "review"
        derived = candidate(
            raw, staged, pin, m["uuid"], "even", m["samples"][0]["entry_ns"], PROTOCOL
        )
        data = extract(staged, derived, "physical")
        (staged / "board.json").write_bytes(data)
        index = save(
            staged / "index.json",
            dict(
                profile=PROFILE,
                plan=PLAN,
                manifest=derived,
                board=digest(data),
                disclosure="WITHHOLD",
            ),
        )
        replay(staged, index)
        staged.rename(out)
    return index


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    create = sub.add_parser("pack")
    create.add_argument("raw", type=Path)
    create.add_argument("receipt", type=Path)
    create.add_argument("--receipt-pin", required=True)
    for cmd in (create, sub.add_parser("verify")):
        cmd.add_argument("folder", type=Path)
        cmd.add_argument("--pin", required=True)
    args = parser.parse_args()
    if args.action == "pack":
        print(pack(args.raw, args.pin, args.folder, args.receipt, args.receipt_pin))
    else:
        print(json.dumps(replay(args.folder, args.pin), allow_nan=False))
