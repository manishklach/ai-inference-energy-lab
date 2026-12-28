"""Regenerate Graviton4 routing figures from the approved public aggregates."""
import json
from html import escape
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/"docs/figures/v16-v18.json").read_text(encoding="utf-8"))
INK="#152E45"
TEXT="#40596D"
MILD="#E5EEF3"
BLUE="#27549B"
GREEN="#006D62"
RED="#B54923"
PURPLE="#67579B"
WHITE="#FFFFFF"
PAPER="#F3F7FA"


class Chart:
    def __init__(self,section,title,subtitle,desc,height):
        self.buf=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {height}" width="1000" height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">']
        self.box(0,0,1000,height,PAPER,20)
        self.box(34,31,14,14,GREEN,3)
        self.text(60,45,"ENERGYPILOT    /    GRAVITON4",17,GREEN,700)
        self.text(966,45,section,17,TEXT,700,"end")
        self.text(32,99,title,37,INK,700)
        self.text(34,140,subtitle,20,TEXT)

    def text(self,x,y,s,size=20,color=INK,w=400,align="start"):
        self.buf.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{w}" text-anchor="{align}">{escape(str(s))}</text>')

    def box(self,x,y,width,height,color,r=0):
        if width>0:
            self.buf.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" fill="{color}" rx="{r}"/>')

    def finish(self):
        return "\n".join(self.buf+["</g></svg>",""])


def checked(condition):
    if not condition:
        raise ValueError("Inconsistent public counts")


def display():
    rows=DATA["v16"]
    checked(len(rows)==6 and all(0<=r["site"]<=64 and 0<=r["both"]<=32 and
           all(0<=r[k]<=32 for k in ("prompt","schema")) for r in rows))
    totals=[sum(r[k] for r in rows) for k in ("prompt","schema")]
    desc=" ".join(f'{r["model"]} {r["mode"]}. {r["prompt"]} changes for the prompt and {r["schema"]} for the schema.' for r in rows)
    g=Chart("V16     /     01     ANSWER FORMAT","Which change moved the answer?",
            "Same job, same two destinations. Each bar counts site changes across 32 matched trials.",desc,640)
    for x,k,v,c in [(32,"Reorder the choices in the prompt",totals[0],BLUE),
                    (518,"Reverse the output list only",totals[1],PURPLE)]:
        g.box(x,173,450,116,WHITE,12)
        g.text(x+20,208,k,20,c,700)
        g.text(x+20,265,f"{v} / 192",38,INK,700)
        g.text(x+427,263,f"{100*v/192:.1f}%",24,c,700,"end")
    g.text(36,323,"Model",18,TEXT,700)
    g.text(151,323,"Answer",18,TEXT,700)
    g.text(343,323,"Prompt",18,BLUE,700)
    g.text(673,323,"Output list",18,PURPLE,700)
    for j,r in enumerate(rows):
        y=362+j*38+(16 if j>=3 else 0)
        if j==3:g.box(32,y-33,936,1,"#C3D6DD")
        if j%3==0:g.text(36,y,r["model"],20,INK,700)
        g.text(151,y,{"letter":"Letter","name":"Site name","record":"Record + site"}[r["mode"]],20)
        for x,k,color in [(343,"prompt",BLUE),(673,"schema",PURPLE)]:
            g.box(x,y-16,238,16,MILD,3)
            g.box(x,y-16,238*r[k]/32,16,color,3)
            g.text(x+279,y,r[k],20,color,700,"end")
    g.text(34,610,"Eight paired scenarios, repeated under four layouts. A changed answer can be right or wrong.",18,TEXT)
    return g.finish()


def bar(g,y,values,name,side):
    checked(sum(values)==48 and min(values)>=0)
    g.text(52,y+8,name,21,INK,700)
    x=251
    for v,c in zip(values,[GREEN,RED,PURPLE]):
        g.box(x,y-13,v*8,26,c)
        x+=v*8
    for x,v,c in zip((685,764,845),values,[GREEN,RED,PURPLE]):
        g.text(x,y+8,v,22,c,700,"middle")
    g.text(946,y+8,side,20,INK,700,"end")


def heads(g,y,side):
    for x,t,c in zip((685,764,845),("Exact","Wrong","Review"),(GREEN,RED,PURPLE)):
        g.text(x,y,t,17,c,700,"middle")
    g.text(946,y,side,17,INK,700,"end")


def choices():
    s=DATA["v17"]
    names=["Small pair","Larger model","Held-out rule"]
    rows=[s[k] for k in ("pair","large","lofo")]
    desc=" ".join(f"{name}. {v[0]} exact, {v[1]} wrong, {v[2]} review." for name,v in zip(names,rows))
    g=Chart("V17     /     02     CALIBRATION","When would a larger model help?",
            "48 questions. Two small calls and one larger call were measured on every question.",desc,613)
    g.box(32,168,936,252,WHITE,14)
    heads(g,208,"Total")
    for j,(row,label) in enumerate(zip(rows,names)):
        bar(g,252+60*j,row,label,"48")
    g.text(37,459,"Where were exact answers available?",24,INK,700)
    overlap=s["overlap"]
    checked(sum(overlap)==48 and overlap[0]+overlap[1]==rows[0][0] and overlap[1]+overlap[2]==rows[1][0])
    for j,(n,l) in enumerate(zip(overlap,["Small pair only","Both","Larger only","Neither"])):
        x=34+j*236
        g.box(x,478,222,62,WHITE,8)
        g.text(x+13,517,l,18,TEXT)
        g.text(x+202,518,n,24,INK,700,"end")
    g.text(35,581,"The rule was replayed 24 times. Each fit excluded both questions from one scenario.",19,TEXT)
    return g.finish()


def routing():
    s=DATA["v18"]
    rows=[s[k] for k in ("pair","large","adaptive")]
    names=["Small pair","Larger model","Learned rule"]
    desc=" ".join(f"{name}. {a} exact, {b} wrong, {c} review, {r['calls']} calls in {r['seconds']:.1f} s."
        for name,r in zip(names,rows) for a,b,c in [r["outcomes"]])
    g=Chart("V18     /     03     NEW SCENARIOS","What did each route deliver?",
            "The same 48 questions, run three ways. Exact requires the right site and record.",desc,706)
    g.box(32,169,936,252,WHITE,14)
    heads(g,208,"Calls")
    for j,(r,name) in enumerate(zip(rows,names)):
        bar(g,252+60*j,r["outcomes"],name,r["calls"])
    g.text(36,466,"Total decision time",23,INK,700)
    g.text(951,466,"Both questions exact",18,INK,700,"end")
    cap=max(r["seconds"] for r in rows)
    for j,(r,name) in enumerate(zip(rows,names)):
        y=510+j*50
        g.text(52,y+6,name,21,INK,700)
        g.box(251,y-11,370,20,MILD,3)
        g.box(251,y-11,370*r["seconds"]/cap,20,BLUE,3)
        g.text(730,y+7,f'{r["seconds"]:.1f} s',21,BLUE,700,"end")
        g.text(949,y+7,f'{r["both"]} / 24 pairs',21,INK,700,"end")
    g.text(34,670,"Separate permission checks passed 16 of 16 in each run. None needed a model call.",19,TEXT)
    return g.finish()


def opportunity():
    # Equal-area cells are counts. They do not correspond across the two panels.
    groups=[DATA[k]["overlap"] for k in ("v17","v18")]
    colors=(BLUE,GREEN,PURPLE,"#D1DEE6")
    names=("Small pair only","Both","Larger only","Neither")
    desc=" ".join(f"V{j+17}. "+", ".join(f"{k} {v}" for k,v in zip(names,group))+"." for j,group in enumerate(groups))
    g=Chart("V17 + V18     /     AVAILABLE ANSWERS","Could a perfect selector solve it?",
            "Each square represents one question. Color shows which route had an exact answer.",desc,607)
    for j,(label,counts) in enumerate(zip(("Calibration","New scenarios"),groups)):
        checked(sum(counts)==48 and min(counts)>=0)
        x=33+478*j
        g.box(x,174,457,311,WHITE,14)
        g.text(x+22,217,label,23,INK,700)
        g.text(x+432,217,f"{48-counts[3]} / 48",24,GREEN,700,"end")
        codes=[k for k,count in enumerate(counts) for _ in range(count)]
        for i,k in enumerate(codes):
            g.box(x+23+34.6*(i%12),248+35*(i//12),29,29,colors[k],5)
        for i,n in enumerate(counts):
            g.box(x+24+i*105,421,16,16,colors[i],3)
            g.text(x+49+i*105,437,n,21,INK,700)
    for i,label in enumerate(names):
        x=44+i*237
        g.box(x,511,18,18,colors[i],4)
        g.text(x+31,528,label,20,INK,700)
    g.text(36,575,"This upper bound uses the answer key after the run. A live selector cannot see it.",19,TEXT)
    return g.finish()


def main():
    for name,build in [("v16-display",display),("v17-choices",choices),
                       ("v18-routing",routing),("v18-overlap",opportunity)]:
        data=build()
        target=ROOT/"docs"/"figures"/(name+".svg")
        if "--check" in sys.argv:
            checked(target.read_text(encoding="utf-8")==data)
        else:
            target.write_text(data,encoding="utf-8")


if __name__=="__main__":
    main()
