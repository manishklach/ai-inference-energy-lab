"""Local only. Dry rehearsal by default. No signing or publication."""

import argparse, datetime, json, os, re, runpy, secrets, shutil, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = runpy.run_path(str(ROOT / "verification/owned.py"))
check, wire, sha = V["check"], V["wire"], V["digest"]
MS = 10**6
FORM = dict.fromkeys(
    "owner operator authority environment authorship model_terms tokenizer_terms prompts outputs labels license retention redactions withdrawal fingerprint redistribution_fields approval_date expires device".split(),
    "",
)
FORM.update(collection=False, exclusive=False, plan=V["PIN"], release=False)


def permission(form):
    check(
        set(form) == set(FORM)
        and form["collection"] is True
        and form["exclusive"] is True
        and form["release"] is False
        and form["plan"] == V["PIN"],
        "permission",
    )
    check(
        all(type(form[k]) == str and form[k].strip() for k in FORM if FORM[k] == ""),
        "incomplete record",
    )
    check(re.fullmatch(r"GPU-[a-fA-F0-9-]{36}", form["device"]))
    today = datetime.datetime.now(datetime.timezone.utc).date()
    check(
        datetime.date.fromisoformat(form["approval_date"])
        <= today
        <= datetime.date.fromisoformat(form["expires"]),
        "expired",
    )


def dry(plan):
    from energybench.traffic import Virtual, Fixture
    from engine_types import TokenEvent

    clock = Virtual()

    class Demo(Fixture):
        def step(self):
            self.clock.t += (300 if not self.pos else 100) * MS
            i = self.req.req_id
            token = (
                151645
                if self.pos
                else 15 + sum(map(int, plan["requests"][i]["prefix"][:-1].split("+")))
            )
            self.pos += 1
            return [TokenEvent(i, token, self.pos == 2)]

    class Meter:
        cpu = 0

        def state(self):
            return [40, 8, None, None]

        def begin(self):
            clock.t = 2 * MS
            return MS

        def finish(self, start):
            end = clock.t + MS
            self.brackets = [[0, start], [clock.t, end]]
            points = [0, *range(20 * MS, end, 20 * MS), end + MS]
            return dict(
                start_ns=start,
                end_ns=end,
                start_mj=0,
                end_mj=1800200,
                samples=[
                    dict(
                        entry_ns=t, monotonic_ns=t, exit_ns=t, power_mw=100000, status=0
                    )
                    for t in points
                ],
            )

        def close(self):
            pass

    return clock, Demo(clock, plan), Meter()


def live(plan, form):
    permission(form)
    check(sys.platform == "linux" and sys.version_info[:2] == (3, 12))
    os.environ["HF_HUB_OFFLINE"] = "1"
    from importlib.metadata import version

    for k, v in [
        ("torch", "2.8.0"),
        ("transformers", "4.57.6"),
        ("tokenizers", "0.22.2"),
        ("triton", "3.4.0"),
        ("flash-attn", "2.8.3"),
    ]:
        check(version(k).split("+")[0] == v, k)
    from huggingface_hub import snapshot_download

    root = Path(
        snapshot_download(
            plan["model"], revision=plan["revision"], local_files_only=True
        )
    )
    import hashlib, ctypes, torch

    for name, pin in plan["pins"].items():
        with (root / name).open("rb") as f:
            check(hashlib.file_digest(f, "sha256").hexdigest() == pin, name)
    import subprocess

    def inventory():
        def query(flag):
            return subprocess.check_output(
                [
                    "nvidia-smi",
                    "-i",
                    form["device"],
                    flag,
                    "--format=csv,noheader,nounits",
                ],
                text=True,
                timeout=5,
            ).strip()

        info = query("--query-gpu=uuid,driver_version,power.limit")
        check(info.split(",")[0] == form["device"], "inventory")
        pids = query("--query-compute-apps=pid").splitlines()
        check(all(x.strip() == str(os.getpid()) for x in pids), "shared compute")
        return info

    before = inventory()
    check(torch.version.cuda == "12.8", "CUDA build")
    from energybench.cli import qwen, cuda_uuid
    from energybench.traffic import Clock
    from board_energy import BoardEnergy

    check(
        torch.cuda.device_count() == 1
        and cuda_uuid(torch, 0) == form["device"]
        and torch.cuda.get_device_name(0) == plan["device"],
        "device",
    )

    class Meter(BoardEnergy):
        cpu = 0
        brackets = []

        def read(self):
            start = time.monotonic_ns()
            t, m = super().read()
            self.brackets.append([start, t])
            return t, m

        def sample(self):
            start = time.thread_time_ns()
            try:
                return super().sample()
            finally:
                self.cpu += time.thread_time_ns() - start

        def state(self):
            check(
                inventory() == before and cuda_uuid(torch, 0) == self.uuid,
                "identity or environment drift",
            )

            def get(name, *args, wide=False):
                val = ctypes.c_ulonglong() if wide else ctypes.c_uint()
                fn = getattr(self.lib, "nvmlDeviceGet" + name, None)
                if fn and not fn(self.handle, *args, ctypes.byref(val)):
                    return val.value

            # NVML utilization is a pair of unsigned ints.
            u = (ctypes.c_uint * 2)()
            use = (
                None
                if self.lib.nvmlDeviceGetUtilizationRates(self.handle, ctypes.byref(u))
                else u[0]
            )
            return [
                get("Temperature", 0),
                get("PerformanceState"),
                use,
                get("CurrentClocksThrottleReasons", wide=True),
            ]

    m = Meter(uuid=form["device"])
    try:
        a = m.read()
        worker = qwen(plan, 0)
        worker.runtime.update(
            inventory=before, python=sys.version.split()[0], cuda=torch.version.cuda
        )
        b = m.read()
        check(b[0] > a[0] and b[1] > a[1] and m.sample()["status"] == 0, "meter")
        m.brackets.clear()
        m.cpu = 0
        time.sleep(30)
        return Clock(), worker, m
    except BaseException:
        m.close()
        raise


def save(path, data):
    with path.open("xb") as f:
        f.write(wire(data))
        f.flush()
        os.fsync(f.fileno())


def capture(root, form=None, backend=None):
    from energybench.traffic import _drive

    p = V["plan"]()
    if form is not None:
        permission(form)
    check(shutil.disk_usage(root.parent).free > 100 * 1024**2, "disk")
    root.mkdir(mode=0o700)
    physical = form is not None and backend is None
    alias = "run-" + secrets.token_hex(8) if physical else "sim-0000000000000001"
    save(root / "intent.json", dict(plan=V["PIN"], alias=alias, physical=physical))
    try:
        clock, w, m = (backend or dry)(p) if not physical else live(p, form)
        try:
            states = []
            for i in range(3):
                if i:
                    clock.until(clock.now() + 10**9)
                states.append(m.state())
            save(root / "before.json", states)
            check(
                all(0 < c < 85 and 0 <= k <= 15 for c, k, *_ in states)
                and len({s[1] for s in states}) == 1
                and max(s[0] for s in states) - min(s[0] for s in states) <= 2,
                "unstable",
            )
            trace = _drive(p, w, clock, m)
            save(root / "raw.json", trace)
            states.append(m.state())
            check(not trace["meter_error"] and not w.has_unfinished(), "residual")
        finally:
            m.close()
        save(
            root / "complete.json", dict(states=states, brackets=m.brackets, cpu=m.cpu)
        )
    except BaseException as exc:
        save(
            root / "failure.json",
            dict(
                error=type(exc).__name__,
                samples=getattr(locals().get("m"), "samples", []),
            ),
        )
        raise
    seal = {f.name: sha(f.read_bytes()) for f in root.iterdir()}
    save(root / "checkpoint", seal)
    return sha(wire(seal))


def finalize(root, pin, out):
    data = (root / "checkpoint").read_bytes()
    check(sha(data) == pin, "checkpoint")
    names = ["intent.json", "raw.json", "complete.json", "before.json"]
    blobs = {n: (root / n).read_bytes() for n in names}
    check(data == wire({n: sha(raw) for n, raw in blobs.items()}), "raw integrity")
    intent, x, extra, before = [json.loads(blobs[n]) for n in names]
    check(intent["plan"] == V["PIN"] and before == extra["states"][:3])
    p = V["plan"]()
    alias = intent["alias"]
    source = "physical" if intent["physical"] else "synthetic"
    m = x["meter"]
    if intent["physical"]:
        check(m["uuid"] == x["runtime"]["uuid"])
    zero = m["samples"][0]["entry_ns"]
    origin = x["origin_ns"] - zero
    stop = origin + 18000 * MS
    check(x["end_ns"] - zero >= stop)
    rows = []
    for t, r in zip(p["requests"], x["requests"], strict=True):
        i = t["id"]
        check(r["id"] == i)
        status = "ok" if r["status"] == "complete" else r["status"]
        tokens = [[a - zero, b] for a, b, _ in r["tokens"]]
        due = r["due_ns"] - zero
        done = r["end_ns"] - zero
        correct = (
            status == "ok"
            and len(tokens) == 2
            and tokens[1][1] in (151645, 151643)
            and tokens[0][1] == 15 + sum(map(int, t["prefix"][:-1].split("+")))
        )
        dispatched = status != "cancelled"
        rows.append(
            dict(
                id=i,
                logical=i,
                pair=i,
                variant="base",
                input=sha(wire(t)),
                due=due,
                enqueue=r["arrival_ns"] - zero,
                dispatch=r["start_ns"] - zero if dispatched else None,
                batch=i if dispatched else None,
                slot=0 if dispatched else None,
                tokens=tokens,
                done=done,
                status=status,
                retry=None,
                correct=correct,
                timely=status == "ok"
                and tokens[0][0] <= due + 500 * MS
                and done <= due + 1000 * MS,
            )
        )
    s = dict(
        profile="owned/2",
        source=source,
        device=alias,
        plan=V["PIN"],
        origin=origin,
        stop=stop,
        rows=rows,
        states=extra["states"],
        brackets=[[v - zero for v in pair] for pair in extra["brackets"]],
        poll_cpu_ns=extra["cpu"],
        cleanup="drained",
    )
    samples = [
        {k: a - zero if k.endswith("_ns") else a for k, a in z.items()}
        for z in m["samples"]
    ]
    b = dict(
        profile="ev-board/1",
        source=source,
        device=alias,
        scope="board",
        clock="monotonic_ns",
        origin_ns=origin,
        stop_ns=stop,
        tail_ns=rows[-1]["done"],
        meter=dict(
            uuid=alias,
            start_mj=0,
            end_mj=m["end_mj"] - m["start_mj"],
            start_ns=m["start_ns"] - zero,
            end_ns=m["end_ns"] - zero,
            samples=samples,
        ),
    )
    r = V["compute"](s, b)
    files = {
        "owned.json": wire(p),
        "service.json": wire(s),
        "board.json": wire(b),
        "result.json": wire(r),
        **V["assets"](s, r),
    }
    out.mkdir(mode=0o700)
    for name, raw in files.items():
        (out / name).write_bytes(raw)
    manifest = {k: sha(v) for k, v in files.items()}
    save(out / "manifest.json", manifest)
    fingerprint = sha(wire(manifest))
    V["replay"](out, fingerprint)
    return fingerprint


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "action",
        choices=[
            "plan",
            "template",
            "preflight",
            "capture",
            "finalize",
            "demo",
            "export-preview",
        ],
    )
    ap.add_argument("root", type=Path, nargs="?", default=Path("review"))
    ap.add_argument("--collect-once", type=Path)
    ap.add_argument("--pin")
    a = ap.parse_args()
    p = V["plan"]()
    root = a.root
    if a.action == "plan":
        print(p["alias"], V["PIN"], json.dumps(p, indent=2))
    elif a.action == "template":
        print(json.dumps(FORM, indent=2))
    elif a.action == "export-preview":
        print(V["replay"](root, a.pin), sorted(V["FILES"]))
    elif a.action == "preflight":
        if a.collect_once:
            permission(json.loads(a.collect_once.read_bytes()))
        check(shutil.disk_usage(root.parent).free > 100 * 1024**2 and not root.exists())
        print("Static checks only. Device untested.")
    elif a.action == "capture":
        print(
            capture(
                root,
                json.loads(a.collect_once.read_bytes()) if a.collect_once else None,
            )
        )
    elif a.action == "finalize":
        print(finalize(root, a.pin, root / "preview"))
    else:
        print(finalize(root, capture(root), root / "preview"))


if __name__ == "__main__":
    main()
