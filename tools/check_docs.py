from pathlib import Path
import re, json, subprocess, posixpath, urllib.parse, sys, hashlib

files = set(subprocess.check_output(["git", "ls-files"], text=True).splitlines())
docs = {p: Path(p).read_text(encoding="utf8") for p in files if p.endswith(".md")}
blocks = []
urls = set()
n = 0
bad = []
for p, s in docs.items():
    blocks += re.findall(r"(?ms)^(?:~~~|\x60{3})mermaid\s*\n(.*?)^(?:~~~|\x60{3})", s)
    for u in re.findall(r"\]\(([^)\s]+)", s):
        if u.startswith("http"):
            urls.add(u)
            continue
        if ":" in u:
            continue
        path, _, anchor = urllib.parse.unquote(u).partition("#")
        q = (
            posixpath.normpath(posixpath.join(posixpath.dirname(p), path))
            if path
            else p
        )
        n += 1
        if q not in files and not any(x.startswith(q + "/") for x in files):
            bad.append((p, u))
        if anchor and q in docs:
            slugs = [
                re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-")
                for t in re.findall(r"^#+ (.*)$", docs[q], re.M)
            ]
            if anchor not in slugs:
                bad.append((p, u))
print(len(docs), n, len(urls), len(blocks), bad[:20], file=sys.stderr)

if bad:
    raise SystemExit("Invalid local documentation links")


def enforce(ok, reason):
    if not ok:
        raise SystemExit(reason)


def pin(path):
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def registry():
    md = "docs/research-progress.md"
    section = (
        docs[md].split("| Claim and study |")[1].split("### Reading a protocol")[0]
    )
    units = {
        "lifecycle": "decision",
        "owned": "owned",
        "paired": "paired",
        "peer": "decision",
        "scheduled": "schedule",
        "repair": "coding",
        "cache": "memory",
        "burst": "traffic",
    }
    known = set(units) | {
        "protocol",
        "inventory",
        "windows",
        "traffic",
        "draft",
        "throughput",
        "phase",
        "readiness",
        "latency_mix",
        "matched_answers",
        "selective_service",
        "answer_mix",
        "energy_accounting",
        "queue_wait",
        "review_priority", "meter_uncertainty", "pilot_scoring", "prediction_transfer",
        "early_review", "route_revision", "arm_timeline", "team_review", "arm_admissions", "first_receipt", "prompt_reuse", "context_limit", "planner_order",
        "agent_wait",
        "worker_time", "worker_coverage", "package_windows",
        "confirmation",
        "recovery_shift",
        "decision_checks",
        "selective_cases", "cpu_deadline", "cpu_freshness",
        "monitor_timing",
        "phase_cohorts", "pulse_checks",
        "window_map", "phase_offset", "fallback_value",
        "burst_power", "dispatch_outcomes",
        "burst_coverage",
        "fallback_limits",
        "ep25",
    }
    entries = {}
    for row in section.strip().splitlines()[2:]:
        cells = [s.strip() for s in row.strip("|").split("|")]
        enforce(len(cells) == 6 and all(cells), "claim fields")
        key = re.match(r"\x60([\w-]+)\x60", cells[0])
        enforce(
            key and key[1] not in entries and key[1] in known,
            "unreviewed or duplicate claim ID",
        )
        key = key[1]
        links = re.findall(r"\]\(([^)]+)\)", cells[1])
        enforce(links, "missing source")
        sources = set()
        for link in links:
            dest = link.split("#")[0]
            ref = posixpath.normpath(posixpath.join("docs", dest)) if dest else md
            enforce(
                ref in files or any(f.startswith(ref + "/") for f in files),
                "untracked source",
            )
            sources.update(f for f in files if f == ref or f.startswith(ref + "/"))
        cmd = None
        if key in units:
            enforce(
                cells[3] in ("Public simulation", "Public synthetic files"),
                "unreviewed fixture",
            )
            test = "test_" + units[key] + ".py"
            sources.add("tests/" + test)
            cmd = "python -m unittest discover -s tests -p " + test
        else:
            enforce(
                cells[3]
                in ("Summary only", "Chart and summary only", "Public protocols only")
                and "no public raw replay" in cells[-1],
                "unapproved physical promotion",
            )
        entries[key] = dict(
            claim=cells[0],
            scope=cells[2],
            disclosure=cells[3],
            verdict=cells[5],
            replay=cmd,
            pins={f: pin(f) for f in sorted(sources)},
        )
    enforce(set(entries) == known, "missing claim")
    return dict(schema="review/1", entries=entries, ledger=pin(md), version=version)


# Keep the original core budget. Only these reviewed publication pages and
# four dedicated asset directories have a separate allocation.
publication_pages = {
    "docs/blog/01-founding-vision.md",
    "docs/blog/02-efficiency-beyond-tokens.md",
    "docs/blog/03-healthy-not-ready.md",
    "docs/blog/04-kv-cache-reuse.md",
    "docs/blog/05-correctness-in-energy.md",
    "docs/blog/06-scientific-verification.md",
    "docs/blog/07-negative-results.md",
    "docs/blog/08-predictive-inference.md",
    "docs/findings-gallery.md",
}
publication_dirs = {Path(d) for d in ("docs/blog", "docs/visuals", "docs/visuals/graphs", "tools/viz")}
parents = {d for f in files for d in Path(f).parents}
enforce(
    len(set(docs) - publication_pages) <= 100 and len(parents - publication_dirs) <= 20
    and len(publication_pages) <= 9 and len(publication_dirs) <= 4,
    "review directory or document growth",
)
enforce(
    all(Path(f).is_file() and not Path(f).is_symlink() for f in files),
    "missing file or unexpected symlink",
)
version = re.search(r'(?m)^version = "([^"]+)"', Path("pyproject.toml").read_text())[1]
enforce(
    set(p for p in files if "roadmap" in p.lower() and p.endswith(".md"))
    == {"docs/product-roadmap.md", "docs/research-roadmap.md"},
    "review roadmap proliferation",
)
import runpy
runpy.run_path("tools/viz/check_evidence.py")
runpy.run_path("verification/decision.py")["verify_math"]()
for name, data in runpy.run_path("tools/draw_evidence.py")["figures"]():
    enforce((Path("docs") / (name + ".svg")).read_text(encoding="utf8") == data,
            "Regenerate teaching diagrams with python -I tools/draw_evidence.py")
for generator in ("tools/draw_v16_v18.py", "tools/draw_v19_v30.py", "tools/draw_v31_v34.py", "tools/draw_v35_v38.py", "tools/draw_cpu_pilot.py", "tools/draw_sustained.py", "tools/draw_sustained_memory.py"):
    subprocess.run([sys.executable, "-X", "utf8", "-I", generator, "--check"], check=True)
# Reserve stdout for the registry or coverage report.
subprocess.run(
    [sys.executable, "-X", "utf8", "-I", "tools/service_window.py", "--check"],
    check=True,
    stdout=sys.stderr,
)
r = registry()
out = json.dumps(r, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode()
lock = Path("verification/claims.sha256")
digest = hashlib.sha256(out).hexdigest()
if sys.argv[1:] == ["--refresh"]:
    lock.write_bytes((digest + "\n").encode())
enforce(lock.read_text().strip() == digest, "review ledger/source drift before refresh")
if sys.argv[1:] == ["--registry"]:
    print(out.decode())

commands = {}
for key, row in sorted(r["entries"].items()):
    if row["replay"]:
        commands.setdefault(row["replay"], []).append(key)
coverage = (
    f'{sum(map(len, commands.values()))} of {len(r["entries"])} claims have runnable checks '
    f'across {len(commands)} distinct commands.'
)
for page in ("README.md", "verification/README.md"):
    enforce(coverage in docs[page], f"Update {page}: {coverage}")
if sys.argv[1:] == ["--coverage"]:
    print(coverage)
    for command, claims in sorted(commands.items()):
        print(f'{command}  # {", ".join(claims)}')
