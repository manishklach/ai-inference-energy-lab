"""Offline diagnostics over validated gpu-dvfs/1 rows. No energy grants."""
import hashlib
import json
import math
import tempfile
from collections import Counter
from pathlib import Path

from .cli import coverage


def counter_j(fields):
    def value(name, unit):
        f = fields.get(name, {})
        v = f.get("value")
        if (f.get("status") == "ok" and f.get("unit") == unit
                and type(v) in (int, float) and math.isfinite(v) and v >= 0):
            return v
    if "energy_mj" in fields:
        v = value("energy_mj", "mJ")
        return None if v is None else v / 1000
    n = value("energy_accumulator", "count")
    scale = value("energy_counter_resolution", "uJ/count")
    return None if n is None or not scale else n * scale / 1e6


def inspect_state(source, probe=None):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "capture"
        raw = source.read_bytes()
        path.write_bytes(raw)
        result = coverage(path)
        source_hash = hashlib.sha256(raw).hexdigest()
    calls, statuses = {}, {}
    previous = identity = None
    flags = set()
    for line in raw.splitlines():
        row = json.loads(line)
        f = row["fields"]
        current = tuple(f.get(k, {}).get("value") for k in ("uuid", "name", "driver", "firmware"))
        if identity is None:
            first = row["monotonic_ns"]
            binding = [row["vendor"], row["device_index"], row.get("boot_id"),
                       f.get("library", {}).get("value")]
        elif binding[-1] != f.get("library", {}).get("value"):
            raise ValueError("changing library")
        if identity is not None and identity != current:
            raise ValueError("changing device or software identity")
        identity = current
        if not all(current[:3]) or not row.get("boot_id"):
            flags.add("incomplete_identity")
        for k, v in f.items():
            duration = v["exit_ns"] - v["entry_ns"]
            calls[v["api"]] = max(calls.get(v["api"], 0), duration)
            status = v["status"]
            if status == "ok":
                status = "measured"
            elif status == "unsupported" and v["native_status"] is None:
                status = "unknown"
            elif status not in ("unsupported", "permission_denied"):
                status = "unknown"
            statuses.setdefault(k, Counter())[status] += 1
        joules = counter_j(f)
        if joules is None:
            flags.add("missing_counter_or_scale")
        elif previous is not None and joules < previous:
            flags.add("counter_decrease")
        if joules is not None:
            previous = joules
    if probe is not None:
        evidence = inspect_state(probe)
        if (not all(identity[:3]) or not row.get("boot_id") or
                evidence["binding"] != binding or evidence["identity"][:3] != identity[:3] or
                evidence["samples"] != 1 or evidence["last_ns"] > first):
            raise ValueError("unmatched capability snapshot")
        for k, counts in evidence["capability_counts"].items():
            if counts.get("measured") and k not in statuses:
                statuses[k] = {"supported_not_collected": result["samples"]}
        result["probe_sha256"] = evidence["source_sha256"]
    return dict(result, binding=binding, last_ns=row["end_ns"], source_sha256=source_hash, identity=identity, max_call_ns=calls,
                capability_counts=statuses, warnings=sorted(flags), energy_eligible=None)
