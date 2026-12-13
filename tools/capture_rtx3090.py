"""Local worker for a separately authorized RTX-PUBLIC allocation. No cloud API."""

import argparse
import json
import os
from pathlib import Path
import platform
import runpy
import subprocess as sp
import sys

from energybench.protocol import encode, freeze, require, sha
from energybench.verify import verify

HERE = Path(__file__).resolve().parent
AUDIT = runpy.run_path(str(HERE / "audit_rtx3090.py"))


def save(path, obj):
    data = encode(obj)
    with path.open("xb") as f:
        f.write(data)
    return sha(data)


def identity():
    lines = (
        sp.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,uuid,driver_version",
                "--format=csv,noheader",
            ],
            text=True,
        )
        .strip()
        .splitlines()
    )
    require(len(lines) == 1, "need one visible GPU")
    name, uuid, driver = map(str.strip, lines[0].split(","))
    require(name == AUDIT["GPU"] and uuid.startswith("GPU-"), "unexpected GPU")
    return dict(name=name, uuid=uuid, driver=driver)


def candidate(raw, out, pin, uuid, schedule, offset=0, protocol="RTX-PUBLIC-01"):
    result = verify(raw, pin)
    require(result["scientific"] == "BOARD_OBSERVATION_ONLY", "ineligible window")
    trace = json.loads((raw / "trace.json").read_bytes())
    for obj in (trace["runtime"], trace["meter"]):
        require(obj["uuid"] == uuid, "device change")
        obj["uuid"] = AUDIT["ALIAS"]
    # Keep the private counter baseline out of review copies.
    m = trace["meter"]
    m["end_mj"] -= m["start_mj"]
    m["start_mj"] = 0

    for obj, keys in ((m, ("start_ns", "end_ns")), (trace, ("origin_ns", "end_ns"))):
        for key in keys:
            obj[key] -= offset
    for sample in m["samples"]:
        for key in ("entry_ns", "monotonic_ns", "exit_ns"):
            sample[key] -= offset
    for row in trace["requests"]:
        for key in ("due_ns", "arrival_ns", "start_ns", "end_ns"):
            row[key] -= offset
        for event in row["tokens"]:
            event[0] -= offset
    out.mkdir()
    hashes = {
        k: save(out / (k + ".json"), v)
        for k, v in dict(
            plan=freeze(schedule, protocol), report=result, trace=trace
        ).items()
    }
    public_pin = save(out / "manifest.json", hashes)
    AUDIT["window"](out, public_pin, schedule, protocol)
    return public_pin


def capture(root, protocol, guard=False):
    require(
        platform.system() == "Linux" and sys.version_info[:2] == (3, 12),
        "Linux CPython 3.12 required",
    )
    repo = HERE.parent

    def git(*args):
        return sp.check_output(["git", "-C", str(repo), *args], text=True).strip()

    require(
        not git("status", "--porcelain") and not root.resolve().is_relative_to(repo),
        "use a clean checkout and external directory",
    )
    source = git("rev-parse", "HEAD")
    from importlib.metadata import version

    packages = {
        name: version(name)
        for name in (
            "torch",
            "transformers",
            "tokenizers",
            "flash-attn",
            "triton",
            "ai-inference-energy-lab",
        )
    }
    require(
        [
            packages[n].split("+")[0] if n == "flash-attn" else packages[n]
            for n in ("torch", "transformers", "tokenizers", "flash-attn")
        ]
        == ["2.8.0+cu128", "4.57.6", "0.22.2", "2.8.3"],
        "software mismatch",
    )
    from importlib.metadata import distribution

    dist = distribution("ai-inference-energy-lab")
    for name in git(
        "ls-files",
        "energybench/*.py",
        "board_energy.py",
        "engine_types.py",
        "prefix_cache.py",
        "qwen_compact.py",
        "qwen_kernels.py",
    ).splitlines():
        require(
            dist.locate_file(name).read_bytes() == (repo / name).read_bytes(),
            "installed code drift " + name,
        )
    require(packages["triton"] == "3.4.0", "Triton mismatch")
    board = identity()
    save(
        root / "environment.json",
        dict(source=source, python=sys.version, packages=packages, board=board),
    )
    review = root / "review"
    review.mkdir()
    pins = []
    offset = None
    for i, schedule in enumerate(AUDIT["SEQUENCE"]):
        require(identity() == board, "GPU changed before window")
        folder = root / str(i)
        folder.mkdir()
        path = folder / "plan.json"
        require(
            save(path, freeze(schedule, protocol)) == AUDIT["PINS"][protocol][schedule],
            "protocol drift",
        )
        raw = folder / "raw"
        with (
            (folder / "stdout.log").open("xb") as stdout,
            (folder / "stderr.log").open("xb") as stderr,
        ):
            sp.run(
                [
                    sys.executable,
                    "-I",
                    "-m",
                    "energybench.cli",
                    "run",
                    str(path),
                    str(raw),
                    "--backend",
                    "qwen-metered",
                    "--device",
                    "0",
                    *(["--guard"] if guard else []),
                ],
                stdout=stdout,
                stderr=stderr,
                check=True,
            )
        require(identity() == board, "GPU changed during window")
        pin = (folder / "stdout.log").read_text().splitlines()[-1]
        if offset is None:
            first = json.loads((raw / "trace.json").read_bytes())
            require(
                first.get("meter") and first["meter"]["samples"], "missing first window"
            )
            offset = first["meter"]["samples"][0]["entry_ns"]
        if guard:
            from energybench.guard import analyze

            extra = json.loads((raw / "guard.json").read_bytes())
            save(
                folder / "diagnostic.json",
                analyze(json.loads((raw / "trace.json").read_bytes()), extra),
            )
        pins.append(
            candidate(
                raw, review / str(i), pin, board["uuid"], schedule, offset, protocol
            )
        )
        save(
            folder / "receipt.json",
            dict(original=pin, review=pins[-1], schedule=schedule),
        )
    pin = save(
        review / "index.json",
        dict(
            protocol=protocol,
            source=source,
            driver=board["driver"],
            windows=pins,
        ),
    )
    save(root / "audit.json", AUDIT["audit"](review, pin))
    print(pin, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--protocol", choices=list(AUDIT["PINS"]), default="RTX-PUBLIC-01")
    p.add_argument("--guard", action="store_true")
    args = p.parse_args()
    require(not args.guard or args.protocol == "RTX-PUBLIC-02", "guard requires 02")
    os.umask(0o077)
    root = args.root.resolve()
    root.mkdir()
    try:
        capture(root, args.protocol, args.guard)
    except Exception as exc:
        save(root / "stop.json", dict(error=type(exc).__name__, message=str(exc)))
        raise
    finally:
        print(
            "Private inventory SHA256",
            save(
                root / "inventory.json",
                {
                    f.relative_to(root).as_posix(): sha(f.read_bytes())
                    for f in sorted(root.rglob("*"))
                    if f.is_file()
                },
            ),
            file=sys.stderr,
        )
