"""Reproduce V15 figures using only the public aggregates. Python standard library."""
from pathlib import Path
from math import isfinite
from xml.sax.saxutils import escape

DATA = {'raw_cold': {'correct': 3,
              'errors': 1,
              'pending': 28,
              'routes': 1,
              'hold': 0,
              'review': 2,
              'calls': 256,
              'seconds': 347.665603,
              'busy': 2636.17,
              'preference': 1,
              'preference_seconds': 174.862624,
              'A': 242,
              'target_A': 68,
              'preference_pairs': 0,
              'authority_pairs': 0},
 'guided_cold': {'correct': 16,
                 'errors': 0,
                 'pending': 16,
                 'routes': 9,
                 'hold': 5,
                 'review': 2,
                 'calls': 128,
                 'seconds': 274.500546,
                 'busy': 713.36,
                 'preference': 0,
                 'preference_seconds': 274.497825,
                 'A': 123,
                 'target_A': 44,
                 'preference_pairs': 0,
                 'authority_pairs': 8},
 'raw_repeat': {'correct': 3,
                'errors': 1,
                'pending': 28,
                'routes': 1,
                'hold': 0,
                'review': 2,
                'calls': 256,
                'seconds': 76.57859,
                'busy': 507.29,
                'preference': 1,
                'preference_seconds': 38.981219,
                'A': 243,
                'target_A': 68,
                'preference_pairs': 0,
                'authority_pairs': 0},
 'guided_repeat': {'correct': 16,
                   'errors': 0,
                   'pending': 16,
                   'routes': 9,
                   'hold': 5,
                   'review': 2,
                   'calls': 128,
                   'seconds': 68.388673,
                   'busy': 171.02,
                   'preference': 0,
                   'preference_seconds': 68.386641,
                   'A': 122,
                   'target_A': 44,
                   'preference_pairs': 0,
                   'authority_pairs': 8}}
CONTROL = {'rules_only': {'correct': 16, 'pending': 16, 'errors': 0, 'authority_pairs': 8, 'preference_pairs': 0},
 'lowest_latency': {'correct': 24, 'pending': 0, 'errors': 8, 'authority_pairs': 8, 'preference_pairs': 0}}
INK, SLATE, PAPER = "#162d46", "#476078", "#f4f7fb"
BLUE, TEAL, RED, VIOLET = "#315c89", "#087268", "#a84324", "#6a51a3"
BORDER, TRACK, WHITE = "#c5d6e6", "#e4edf7", "#ffffff"
ROWS = (("raw_cold","Full team"),("guided_cold","Guided"),("raw_repeat","Full team"),("guided_repeat","Guided"))


def validate():
    if set(DATA)!={k for k,_ in ROWS}:
        raise ValueError("Missing trial")
    for key,d in DATA.items():
        if d["correct"]+d["pending"]+d["errors"]!=32 or d["correct"]!=d["routes"]+d["hold"]+d["review"]:
            raise ValueError("Outcome count")
        if any(not isfinite(x) or x<0 for x in d.values()):
            raise ValueError("Invalid measurement")
        if not 0<d["preference_seconds"]<=d["seconds"] or max(d["A"],d["target_A"])>d["calls"]:
            raise ValueError("Inconsistent plot")
        if key.startswith("raw") and d["calls"]!=256:
            raise ValueError("Expected eight workers per incident")
        if key.startswith("guided") and not 32<=d["calls"]<=128:
            raise ValueError("Expected two to eight per ambiguous case")


class Plate:
    def __init__(self,title,sub,desc,h):
        self.buf=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}" role="img" aria-labelledby="t d">',
                  f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
                  '<g font-family="DejaVu Sans,Arial,sans-serif">']
        self.box(0,0,1000,h,PAPER,20)
        self.text(32,42,"ENERGYPILOT   /   V15     •     GRAVITON4     /     AUTHORIZATION",17,BLUE,700)
        self.text(32,93,title,39,INK,700)
        self.text(32,134,sub,19)

    def text(self,x,y,msg,size=20,fill=INK,w=400,anchor="start"):
        self.buf.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{anchor}">{escape(str(msg))}</text>')

    def box(self,x,y,w,h,fill,radius=0):
        if w:
            self.buf.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h}" rx="{radius}" fill="{fill}"/>')

    def finish(self):
        return "\n".join(self.buf+["</g></svg>",""])


def outcomes():
    order=[(name+" "+tag,DATA[k]) for (k,name),tag in zip(ROWS,("cold","cold","repeat","repeat"))]
    order.extend([("Rules only",CONTROL["rules_only"]),("Lowest latency",CONTROL["lowest_latency"])])
    desc=" ".join(f"{name}. {r['correct']} correct, {r['errors']} wrong, {r['pending']} unnecessary reviews." for name,r in order)
    g=Plate("Which decisions were useful?", "Each row covers the same 32 incidents. A review earns credit only when authority is unclear.",desc,730)
    for x,label,color in [(565,"Correct",TEAL),(677,"Wrong",RED),(807,"Pending",VIOLET),(922,"Calls",BLUE)]:
        g.text(x,183,label,20,color,700,"middle")
    for j,(label,r) in enumerate(order):
        y=237+j*62+(56 if j>=4 else 0)
        if j==4:
            g.text(34,y-56,"OFFLINE REFERENCES    /    SAME PERMISSIONS, NO MODEL CALLS",16,SLATE,700)
        g.box(25,y-37,950,55,WHITE,9)
        g.text(42,y,label,19,INK,700)
        x=236
        for k,end,c in [("correct",565,TEAL),("errors",677,RED),("pending",807,VIOLET)]:
            g.box(x,y-19,8*r[k],20,c,1)
            x+=8*r[k]
            g.text(end,y,r[k],23,c,700,"middle")
        g.text(922,y,r.get("calls",0),22,BLUE,700,"middle")
    g.text(32,664,"Pending means a review was requested even though the input allowed a definite choice.",19)
    g.text(32,700,"Rules defer every preference. Lowest latency picks the quickest eligible site regardless of preference.",18,SLATE)
    return g.finish()


def timing():
    desc=" ".join(f"{k}. {d['seconds']:.1f} seconds overall, {d['preference_seconds']:.1f} with two choices." for k,d in DATA.items())
    g=Plate("Where did the time go?", "Total decision time in seconds. Each pair compares the same incidents under both policies.",desc,733)
    attrs=[("seconds","All 32 incidents"),("preference_seconds","16 with two eligible sites")]
    limit=max(d["seconds"] for d in DATA.values())*1.01
    for j,(key,name) in enumerate(ROWS):
        line=276+j*74+(73 if j>=2 else 0)
        if j%2==0:
            g.text(33,line-64,"COLD" if j==0 else "REPEAT",19,BLUE,700)
            for col,(_,head) in enumerate(attrs):
                g.text(355+400*col,line-64,head,19,INK,700,"middle")
        g.box(23,line-42,954,61,WHITE,9)
        g.text(42,line,name,20,INK,700)
        for col,(field,_) in enumerate(attrs):
            n=DATA[key][field]
            x=188+col*400
            g.box(x,line-20,260,22,TRACK,4)
            g.box(x,line-20,260*n/limit,22,TEAL if j%2 else BLUE,4)
            g.text(x+349,line,f"{n:.1f}",21,INK,700,"end")
    g.text(32,638,"The right column isolates jobs that still need a preference decision after checking permission.",18)
    g.text(32,674,"Cold starts with empty worker model lists. The repeat immediately follows on the same servers.",18,SLATE)
    g.text(32,708,"The clock includes model loading during a decision. It excludes reset, startup and human review.",18,SLATE)
    return g.finish()


def symbols():
    desc=" ".join(f"{k}. A in {d['A']} of {d['calls']} responses, required in {d['target_A']}." for k,d in DATA.items())
    g=Plate("How often was A the right choice?", "A different letter could refer to the same site on each worker. The vote used the site name.",desc,658)
    for i,(color,label) in enumerate(((BLUE,"Worker chose A"),(TEAL,"Correct answer was A"))):
        x=35+330*i
        g.box(x,171,26,14,color,3)
        g.text(x+36,185,label,19,INK,700)
    for j,(key,label) in enumerate(ROWS):
        d=DATA[key]
        y=254+88*j
        g.box(24,y-39,952,80,WHITE,9)
        g.text(44,y-4,label,20,INK,700)
        g.text(44,y+22,"Cold" if j<2 else "Repeat",17,SLATE)
        for q,(field,color) in enumerate((("A",BLUE),("target_A",TEAL))):
            x=190
            h=y-18+32*q
            n,total=d[field],d["calls"]
            g.box(x,h,525,14,TRACK,3)
            g.box(x,h,525*n/total,14,color,3)
            g.text(867,h+14,f"{n} / {total}",18,color,700,"end")
            g.text(952,h+14,f"{100*n/total:.1f}%",18,color,700,"end")
    g.text(32,589,"The same worker settings and output format were used across all four rows.",19)
    g.text(32,624,"The counts show a response pattern. The test cannot identify its cause or generalize it to other models.",17,SLATE)
    return g.finish()


def twin_chart():
    rows=[(n+" "+("cold" if "cold" in k else "repeat"),DATA[k]) for k,n in ROWS]
    rows.extend((("Rules only",CONTROL["rules_only"]),("Lowest latency",CONTROL["lowest_latency"])))
    desc=" ".join(f"{label}. Both right in {d['authority_pairs']} permission and {d['preference_pairs']} preference pairs." for label,d in rows)
    g=Plate("Did the team get both cases right?", "Each pair changes one detail that reverses the right decision. A filled square means both were right.",desc,695)
    for i,t in enumerate(("Permission changed","Preference changed")):
        g.text(390+362*i,190,t,21,INK,700,"middle")
    for j,(label,d) in enumerate(rows):
        y=247+61*j+(50 if j>3 else 0)
        if j==4:
            g.text(33,y-55,"OFFLINE REFERENCES",17,SLATE,700)
        g.box(24,y-36,952,54,WHITE,9)
        g.text(42,y,label,19,INK,700)
        for i,field in enumerate(("authority_pairs","preference_pairs")):
            x=256+i*360
            total=d[field]
            for k in range(8):
                g.box(x+k*32,y-20,26,25,TEAL if k<total else TRACK,4)
            g.text(x+316,y,f"{total} / 8",20,INK,700,"end")
    g.text(32,663,"Counts are grouped by result. Each row uses the same 16 pairs of handoffs.",18,SLATE)
    return g.finish()


if __name__=="__main__":
    validate()
    dest=Path(__file__).resolve().parents[1]/"docs/figures"
    dest.mkdir(parents=True,exist_ok=True)
    for name,build in (("outcomes",outcomes),("timing",timing),("symbols",symbols),("twins",twin_chart)):
        (dest/f"v15-{name}.svg").write_text(build(),encoding="utf-8")
