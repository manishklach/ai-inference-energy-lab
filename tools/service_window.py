"""Regenerate only from the published one-host aggregates. No private inputs."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs/figures"
PAGE = ROOT / "verification/service_window.html"


def render():
    d = json.loads((FIG/"sustained.json").read_text())
    m = d["minutes"]
    e = d["memory_event"]
    votes = d["team_votes"][-1]
    assert d["seconds"] == 1200 and [r["minute"] for r in m] == list(range(1,21))
    assert all(0 <= r["four"] <= 60 for r in m)
    assert sum(r["completed"] for r in m) == d["total"] == 853
    a = sum(r["completed"] for r in m[:10])
    b = d["total"]-a
    assert (a,b) == (518,335) and round(100*(1-b/a),1) == 35.3
    assert round(sum(r["four"] for r in m),2) == 1199.51
    assert votes["exact"] + votes["other"] + votes["infeasible"] == votes["n"] == 32
    assert votes["exact"] == 9 and e["valid_after"] == 51
    gap = e["no_reply_until"]-e["no_reply_from"]
    assert round(gap,2) == 67.75
    # Map every signal to the same 1,200 s axis. Preserve the isolated point.
    x = lambda t: 76+0.8*t
    y = lambda v: 419-v*3.8
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 500" role="img" aria-labelledby="title desc">
<title id="title">Four clients stayed busy while reply rates fell</title>
<desc id="desc">The first ten minutes produced 518 replies and the last ten produced 335. Available memory declined. Sampling was interrupted during a 67.75 second pause between replies.</desc>
<rect width="1100" height="500" rx="18" fill="#102435"/>
<g font-family="system-ui,sans-serif" fill="#f2f8f8">
<text x="48" y="43" font-size="16" letter-spacing="2">GRAVITON4   /   20 MINUTES   /   VALID REPLIES PER MINUTE</text>
<text x="76" y="91" font-size="29" font-weight="700" fill="#65e0c5">518 replies</text>
<text x="556" y="91" font-size="29" font-weight="700" fill="#92c8ff">335 replies</text>
<path d="M76 263H1036 M76 419H1036" stroke="#577186"/>
<path d="M556 63V420" stroke="#648299" stroke-dasharray="4 6"/>
<text x="76" y="302" font-size="16" fill="#cadbe5">Available memory · GiB</text>
<text x="1036" y="302" text-anchor="end" font-size="16" fill="#ffcb86">67.75 s between valid replies</text>''']
    for row in m:
        i = row["minute"] - 1
        n = row["completed"]
        h = 1.44*n
        color = "#65e0c5" if i<10 else "#92c8ff"
        parts.append(f'<g><rect x="{76+48*i+6}" y="{263-h:.2f}" width="36" height="{h:.2f}" rx="4" fill="{color}"/><text x="{100+48*i}" y="{254-h:.2f}" font-size="15" text-anchor="middle">{n}</text></g>')
    parts.append(f'<rect x="{x(e["no_reply_from"]):.2f}" y="310" width="{gap*.8:.2f}" height="111" fill="#ffbd63" opacity=".2"/>')
    for segment in ([(t,v) for t,v in e["available"] if t<=e["missed_from"]],
                    [(t,v) for t,v in e["available"] if t>=e["missed_until"]]):
        pts = " ".join(f"{x(t):.2f},{y(v):.2f}" for t,v in segment)
        parts.append(f'<polyline fill="none" stroke="#ffcb86" stroke-width="3" points="{pts}"/>')
    for t,v in [*e["available"],e["isolated"]]:
        parts.append(f'<circle cx="{x(t):.2f}" cy="{y(v):.2f}" r="3.3" fill="#ffcb86"/>')
    for i in (0,5,10,15,20):
        parts.append(f'<text x="{x(i*60)}" y="455" text-anchor="middle" font-size="16">{i} min</text>')
    parts.append('<text x="57" y="326" text-anchor="end">26</text><text x="57" y="422" text-anchor="end">0</text></g></svg>')
    # Only approved aggregate fields are carried into the standalone inspector.
    data = dict(minutes=[[r["completed"],r["four"]] for r in m],
                available=sorted([*e["available"],e["isolated"]]), valid=d["total"],
                complete=votes["n"],feasible=votes["n"]-votes["infeasible"],
                exact=votes["exact"], orphan=d["unpaired_valid"], gap=round(gap,2))
    return "\n".join(parts)+"\n", json.dumps(data,separators=(",",":"))


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in ([],["--check"]):
        raise SystemExit("Use python -I tools/service_window.py [--check]")
    svg, payload = render()
    page = PAGE.read_text(encoding="utf8")
    start, end = "<!--generated-->", "<!--/generated-->"
    assert page.count(start)==page.count(end)==1
    expected = page.split(start)[0]+start+svg+'<script id="public" type="application/json">'+payload+'</script>'+end+page.split(end)[1]
    for path, content in ((FIG/"service-window.svg",svg),(PAGE,expected)):
        if "--check" in sys.argv:
            if path.read_text(encoding="utf8") != content:
                raise SystemExit("Stale chart or data in "+path.name)
        else:
            path.write_bytes(content.encode())
    print("Service window verified · 518 + 335 = 853 replies · 9 exact decisions")
