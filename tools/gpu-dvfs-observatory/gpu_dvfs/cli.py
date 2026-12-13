"""Read-only observatory CLI. Vendor bindings are loaded only for live queries."""
import argparse
from datetime import datetime, timezone
import hashlib
from functools import lru_cache
import importlib
import json
import math
from pathlib import Path
import sys
import time

from .adapters import Amd, Nvidia, native_error


@lru_cache(maxsize=1)
def boot_id():
    try:
        return Path("/proc/sys/kernel/random/boot_id").read_text(encoding="ascii").strip()
    except OSError:
        return None


def snapshot(adapter,handle,index,capabilities,diagnostic=False):
    start=time.monotonic_ns()
    utc=datetime.now(timezone.utc).isoformat()
    fields=adapter.fields(handle,capabilities,diagnostic=True) if diagnostic else adapter.fields(handle,capabilities)
    return dict(schema="gpu-dvfs/1",utc=utc,monotonic_ns=start,end_ns=time.monotonic_ns(),
                vendor=adapter.vendor,device_index=index,boot_id=boot_id(),fields=fields)


def samples(read,interval_ms,duration_s,clock=time.monotonic_ns,sleep=time.sleep):
    if not 1<=interval_ms<=60000 or not math.isfinite(duration_s) or not 0<duration_s<=3600:
        raise ValueError("interval must be 1..60000 ms and duration must be positive and at most 3600 s")
    period=interval_ms*1_000_000
    deadline=clock()
    end=deadline+int(duration_s*1e9)
    while deadline<end:
        delay=deadline-clock()
        if delay>0:
            sleep(delay/1e9)
        if clock()>=end:
            break
        row=read()
        row["scheduled_ns"]=deadline
        yield row
        deadline+=period
        now=clock()
        if deadline<now:
            deadline+=((now-deadline+period-1)//period)*period


def select(handles,index):
    if not 0<=index<len(handles):
        raise ValueError(f"device index {index} unavailable ({len(handles)} visible)")
    return handles[index]


def export(source,out):
    from jsonschema import Draft202012Validator, FormatChecker
    schema=json.loads(Path(__file__).with_name("sample.schema.json").read_text())
    validator=Draft202012Validator(schema,format_checker=FormatChecker())
    checksum=hashlib.sha256()
    count=0
    # Validation precedes publication, including for a malformed final row.
    import tempfile
    with tempfile.TemporaryFile(mode="w+b") as staged, source.open("rb") as stream:
        for raw in stream:
            row=json.loads(raw)
            validator.validate(row)
            utc = datetime.fromisoformat(row["utc"].replace("Z","+00:00"))
            if utc.utcoffset() is None or utc.utcoffset().total_seconds()!=0:
                raise ValueError("UTC timestamp required")
            if row["end_ns"]<row["monotonic_ns"] or any(
                not row["monotonic_ns"]<=f["entry_ns"]<=f["exit_ns"]<=row["end_ns"] for f in row["fields"].values()
            ):
                raise ValueError("invalid sample clock interval")
            line=(json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode()
            staged.write(line)
            checksum.update(line)
            count+=1
        if not count:
            raise ValueError("empty capture")
        staged.seek(0)
        import shutil
        with out.open("xb") as dest:
            shutil.copyfileobj(staged,dest)
    return dict(samples=count,sha256=checksum.hexdigest())


def coverage(source):
    """Summarize one offline capture without loading a vendor binding."""
    import tempfile
    from collections import Counter

    counts = {}
    first = previous = identity = None
    longest = None
    with tempfile.TemporaryDirectory() as name:
        out = Path(name) / "validated.jsonl"
        result = export(source, out)
        with out.open("rb") as stream:
            for line in stream:
                row = json.loads(line)
                fields = row["fields"]
                device = (row.get("boot_id"), row["vendor"], row["device_index"], fields.get("uuid", {}).get("value"))
                start = row["monotonic_ns"]
                if first is None:
                    identity = device
                    first = start
                else:
                    if identity != device or start <= previous or start < end:
                        raise ValueError("mixed identity or invalid sample sequence")
                    longest = max(longest or 0, start - previous)
                previous, end = start, row["end_ns"]
                for field, reading in fields.items():
                    counts.setdefault(field, Counter())[reading["status"]] += 1
    for statuses in counts.values():
        statuses["absent"] = result["samples"] - sum(statuses.values())
    return dict(schema="gpu-dvfs-coverage/1", normalized_sha256=result["sha256"],
                samples=result["samples"], span_ns=end-first, max_start_gap_ns=longest,
                field_status=counts, energy_eligible=None)


def display(row,fmt):
    if fmt!="text":
        print(json.dumps(row,allow_nan=False),flush=True)
        return
    print(f"{row['utc']} {row['vendor']} device {row['device_index']}")
    for name,f in row["fields"].items():
        print(f"  {name}: {f['value'] if f['status']=='ok' else f['status']} {f['unit'] or ''}")


def main(argv=None):
    p=argparse.ArgumentParser(prog="gpu-dvfs")
    commands=p.add_subparsers(dest="command",required=True)
    for name in ("inspect","capabilities","monitor"):
        q=commands.add_parser(name)
        q.add_argument("--vendor",choices=["nvidia","amd"],required=True)
        q.add_argument("--device",type=int,default=0)
        q.add_argument("--format",choices=["jsonl","text"] if name=="monitor" else ["json","text"],
                       default="jsonl" if name=="monitor" else "text")
        if name=="monitor":
            q.add_argument("--diagnostic", action="store_true",
                           help="extra read-only calls including counters, use outside scored windows")
            q.add_argument("--interval-ms",type=int,default=100)
            q.add_argument("--duration-s",type=float,default=10)
    op = commands.add_parser("operating")
    op.add_argument("source",type=Path)
    op.add_argument("--probe",type=Path)
    commands.add_parser("coverage").add_argument("source",type=Path)
    q=commands.add_parser("export")
    q.add_argument("source",type=Path)
    q.add_argument("output",type=Path)
    q.add_argument("--format",choices=["jsonl"],default="jsonl")
    args=p.parse_args(argv)
    try:
        if args.command=="operating":
            from .operating import inspect_state
            print(json.dumps(inspect_state(args.source, args.probe),sort_keys=True))
            return 0
        if args.command=="coverage":
            print(json.dumps(coverage(args.source),sort_keys=True))
            return 0
        if args.command=="export":
            print(json.dumps(export(args.source,args.output)))
            return 0
        adapter = Nvidia(importlib.import_module("pynvml")) if args.vendor=="nvidia" else Amd(importlib.import_module("amdsmi"))
        adapter.open()
        try:
            h=select(adapter.handles(),args.device)
            def read():
                return snapshot(adapter,h,args.device,args.command=="capabilities",getattr(args,"diagnostic",False))
            for row in samples(read,args.interval_ms,args.duration_s) if args.command=="monitor" else [read()]:
                display(row,args.format)
        finally:
            adapter.close()
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        status,code,detail=native_error(exc)
        print(json.dumps(dict(error=detail,status=status,native_status=code)),file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
