"""Render every view from the same synthetic event model."""
from itertools import product
import json
from .memory import compare, DEADLINES, PAUSES

COLORS = ("#116654", "#9d4217")
INK = "#152c41"


def label(x, y, text, size=16, color=INK, weight=500, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')


def box(x, y, w, h, fill, r=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{r}"/>'


def frame(title, subtitle, content, height):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" '
            f'role="img" aria-label="Synthetic · {title}" font-family="Arial, sans-serif">'
            + box(0,0,860,height,"#f1f5f6",16)
            + label(28,34,"MEMORY LAB    /    SYNTHETIC",14,COLORS[0],700)
            + label(28,71,title,26,INK,700) + label(28,99,subtitle)
            + "".join(content) + "</svg>")


def comparison(report):
    items = []
    for j,(key,heading) in enumerate((("last_peer_ms","Last peer · ms"),
                                      ("simulated_j","Gross · simulated J"),
                                      ("simulated_j_per_qualified","Simulated J / qualified"))):
        x=26+272*j
        items += [box(x,120,260,176,"white",10),label(x+16,151,heading,18,INK,700)]
        maximum=max(row[key] or 0 for row in report["rows"])
        for i,row in enumerate(report["rows"]):
            value=row[key]
            y=182+60*i
            items.extend([label(x+16,y,row["policy"],16,COLORS[i],700),
                          label(x+244,y,"Undefined" if value is None else f"{value:.2f}",
                                18,INK,700,"end"),box(x+16,y+10,228,10,"#e6ecee")])
            if value:
                items.append(box(x+16,y+10,round(228*value/maximum,2),10,COLORS[i]))
    counts="     /     ".join(f'{r["policy"]}   {r["qualified"]} of {report["peers"]+1}'
                              for r in report["rows"])
    items.append(label(28,330,"Qualified     "+counts,17,INK,700))
    items.append(label(28,358,"Each panel starts at zero and scales to its larger value. Correct outputs assumed.",15))
    return frame("Who finishes on time?",
                 "{peers} peers   ·   {slots} slots   ·   {pause_ms} ms pause   ·   {peer_deadline_ms} ms peer deadline".format(**report),
                 items,380)


def sweep(peers, deadline, pause):
    rows=[compare(peers,s,deadline,pause)["rows"] for s in range(2,7)]
    items=[]
    for i,policy in enumerate(("Retain","Rebuild")):
        items += [box(592+i*114,23,13,13,COLORS[i]),label(612+i*114,36,policy,15)]
    maximum=max(r["last_peer_ms"] for pair in rows for r in pair)
    for s,pair in enumerate(rows):
        x=70+s*158
        for i,row in enumerate(pair):
            value=row["last_peer_ms"]
            h=round(value/maximum*135,2)
            left=x+56*i
            items.extend([box(left,293-h,48,h,COLORS[i],3),
                          label(left+24,284-h,value,16,COLORS[i],700,"middle")])
        items.append(label(x+52,322,f"{s+2} slots",16,INK,600,"middle"))
    items.append(box(35,293,790,1,"#99adb8",0))
    return frame("Last peer completion by cache capacity · ms",
                 f"{peers} peers   ·   {pause} ms pause   ·   Same arrivals and service durations across capacities",
                 items,346)


def export(report, path):
    path.mkdir(parents=True, exist_ok=False)
    (path/"result.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    options=[]
    axes=[("Peers",range(1,7),"peers"),("Slots",range(2,7),"slots"),
          ("Peer deadline (ms)",DEADLINES,"peer_deadline_ms"),("Pause (ms)",PAUSES,"pause_ms")]
    for name,values,key in axes:
        tags="".join(f'<option{" selected" if v==report[key] else ""}>{v}</option>' for v in values)
        options.append(f'<label>{name}<select>{tags}</select></label>')
    views={}
    sweeps={}
    for p,s,d,t in product(*(axis[1] for axis in axes)):
        item=compare(p,s,d,t)
        summary = []
        for row in item["rows"]:
            ratio = row["simulated_j_per_qualified"]
            value = "undefined" if ratio is None else f"{ratio:.2f} simulated J per qualified task"
            summary.append(f'{row["policy"]} qualifies {row["qualified"]}/{p+1} ({value}).')
        views[f"{p}-{s}-{d}-{t}"] = "<p>" + " ".join(summary) + "</p>" + comparison(item)
        if s==2:
            sweeps[f"{p}-{d}-{t}"]=sweep(p,d,t)
    for name,chart in (("comparison",comparison(report)),
                       ("capacity",sweep(report["peers"],report["peer_deadline_ms"],report["pause_ms"]))):
        (path/f"{name}.svg").write_text(chart+"\n",encoding="utf-8")
    html=PAGE.replace("@controls","".join(options)).replace("@views",json.dumps(views)).replace("@sweeps",json.dumps(sweeps))
    (path/"index.html").write_text(html,encoding="utf-8")


PAGE="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Memory lab · Synthetic cache experiment</title>
<style>
body{margin:32px auto;padding:0 16px;max-width:860px;color:#152c41;font:17px/1.5 system-ui}
h1{line-height:1.15}h1,form{margin:16px 0}strong{color:#116654}
form{display:flex;gap:12px;flex-wrap:wrap}label{font-weight:600;flex:1;min-width:154px}
select{display:block;width:100%;font:inherit;padding:6px;background:white;color:inherit;border:1px solid #789;border-radius:6px}
svg{display:block;margin:16px 0;width:100%}
</style>
<strong>AI INFERENCE POWER &amp; ENERGY LAB · SYNTHETIC</strong>
<h1>Keep the cache or free a slot?</h1>
<p>Try changing the slot count, then relax the deadline. Compare gross energy with energy per qualified task.</p>
<form>@controls</form>
<main aria-live="polite"></main>
<p>All outputs assumed correct. Each peer takes 100 ms. The parent resumes with a 150 ms deadline and needs 40 ms cached or 120 ms rebuilt. One simulated second costs 12 J plus 4 J for the parent, 2 J per peer and 4 J for replay. No hardware readings.</p>
<script>
const views=@views, sweeps=@sweeps;
function render(){
 const [p,s,d,t]=Array.from(document.querySelectorAll("select"),x=>x.value);
 document.querySelector("main").innerHTML=views[[p,s,d,t].join("-")]+sweeps[[p,d,t].join("-")];
}
document.querySelector("form").onchange=render;
render();
</script></html>"""
