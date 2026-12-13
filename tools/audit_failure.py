"""Independent arithmetic check of the public synthetic failure fixture."""
from hashlib import sha256
import json
import math
from pathlib import Path

PIN = "3c2e3f8bb2dc6b4c646c392feec5f406c70b7d136011f471d8775dc2e458f4b8"


def replay(rows):
    seen = set()
    failed = []
    for r in rows:
        if not r["attempt"] or r["attempt"] in seen:
            raise ValueError("duplicate or missing ID")
        if r["retry_of"] is not None and r["retry_of"] not in seen:
            raise ValueError("unknown predecessor")
        seen.add(r["attempt"])
        if r["outcome"] not in {"loader_error", "late", "qualified"}:
            raise ValueError("outcome")
        if r["outcome"] != "qualified":
            failed.append(r)
        for key in ("seconds", "usd_per_hour", "board_j", "usage_usd"):
            value = r[key]
            if value is None and key in ("board_j", "usage_usd"):
                continue
            if type(value) not in (float, int) or not math.isfinite(value) or value < 0:
                raise ValueError(key)
        if type(r["coverage"]) is not bool or (r["coverage"] and r["board_j"] is None):
            raise ValueError("coverage")
    usage = [x["usage_usd"] for x in failed if x["usage_usd"] is not None]
    energy = [x["board_j"] for x in failed if x["coverage"]]
    return dict(synthetic=True, attempts=len(rows), failed=len(failed),
                retries=sum(x["retry_of"] is not None for x in rows),
                failed_seconds=sum(x["seconds"] for x in failed),
                failed_compute_estimate_usd=round(sum(
                    x["seconds"] * x["usd_per_hour"] / 3600 for x in failed), 6),
                failed_usage_records=len(usage), failed_usage_subtotal=sum(usage) if usage else None,
                failed_invoice_usd=None, covered_failures=len(energy),
                failed_board_j=sum(energy) if energy and len(energy) == len(failed) else None)


def verify(raw):
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("fixture changed")
    result = replay(json.loads(raw))
    if result != dict(synthetic=True, attempts=3, failed=2, retries=1,
                      failed_seconds=70, failed_compute_estimate_usd=0.116667,
                      failed_usage_records=1, failed_usage_subtotal=0.07,
                      failed_invoice_usd=None, covered_failures=1, failed_board_j=None):
        raise ValueError("unexpected result")
    return result


if __name__ == "__main__":
    print(json.dumps(verify(Path("examples/failure.json").read_bytes()), sort_keys=True))
