"""Compare an externally collected pair. Usage: python compare.py A.json A.jsonl B.json B.jsonl"""
import argparse
import json
from pathlib import Path
from statistics import median

from gpu_dvfs.research import watts


def arm(result_path,trace_path):
    result=json.loads(result_path.read_bytes())
    rows=[json.loads(line) for line in trace_path.read_bytes().splitlines()]
    if not result.get("boot_id") or any(r.get("boot_id") != result["boot_id"] for r in rows):
        raise ValueError("common host boot required for monotonic join")
    rows=[r for r in rows if result["start_ns"]<=r["monotonic_ns"]<=r["end_ns"]<=result["end_ns"]]
    if not rows:
        raise ValueError("no complete sensor snapshots inside inference interval")
    devices={r["fields"]["uuid"]["value"] for r in rows}
    if len(devices)!=1 or None in devices:
        raise ValueError("unverified or mixed device UUID")
    series={}
    for row in rows:
        for name,f in row["fields"].items():
            if f["status"]=="ok" and f["unit"] in {"MHz","%","degC","W","mW"} and type(f["value"]) in (int,float):
                power=f["unit"] in {"W","mW"}
                key=(name+"_W") if power else name
                series.setdefault(key,[]).append(watts(f["value"],f["unit"]) if power else f["value"])
    return result,devices.pop(),{k:dict(samples=len(v),median=median(v)) for k,v in series.items()}


def compare(a,b):
    ra,da,sa=a
    rb,db,sb=b
    if da!=db or any(ra[k]!=rb[k] for k in ("input_sha256","checkpoint_revision","max_tokens","capacity","completed")):
        raise ValueError("unmatched workload or device")
    if any(not r["outputs"] or len(r["outputs"]) != r["completed"] for r in (ra,rb)) or any(
            not v or not v[-1][1] for r in (ra,rb) for v in r["outputs"].values()):
        raise ValueError("incomplete outputs")
    keys=("tokens_per_second","median_ttft_ms","p99_gap_ms")
    return dict(exact_output_parity=ra["outputs"]==rb["outputs"],
                baseline={k:ra[k] for k in keys},candidate={k:rb[k] for k in keys},
                baseline_sensors=sa,candidate_sensors=sb,physical_joules=None)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths",nargs=4,type=Path)
    paths=p.parse_args().paths
    print(json.dumps(compare(arm(*paths[:2]),arm(*paths[2:])),indent=2))
