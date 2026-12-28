"""Regenerate Graviton4 routing figures from the approved public aggregates."""
import json
from html import escape
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/"docs/figures/v19-v30.json").read_text(encoding="utf-8"))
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
        self.text(60,45,"ENERGYPILOT    /    CPU LAB",17,GREEN,700)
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

HOSTS=['arm','intel','amd']
NAMES=['Graviton4','Intel Xeon','AMD EPYC']
SKU=['m8g.2xlarge','m8i.2xlarge','m7a.2xlarge']
COLORS=[GREEN,BLUE,PURPLE]

def frame(g,y,h):
    g.box(28,y,944,h,WHITE,14)

def comparison():
    rows=[DATA[h] for h in HOSTS]
    title="How long did the same workload take?"
    desc=" ".join(f"{n} {r['wall_s']:.2f} s, median time to first content {r['first_ms']:.1f} ms." for n,r in zip(NAMES,rows))
    g=Chart("V28    /    MATCHED REQUESTS",title,
        "432 scored calls on each host. Each bar sums the time spent on 336 decisions.",desc,669)
    frame(g,170,255)
    g.text(54,206,"Host",18,TEXT,700)
    g.text(264,206,"Decision time",18,TEXT,700)
    g.text(946,206,"First content",18,TEXT,700,"end")
    cap=max(x['wall_s'] for x in rows)
    for i,r in enumerate(rows):
        y=250+i*65
        g.text(54,y,NAMES[i],21,INK,700)
        g.text(54,y+22,SKU[i],16,TEXT)
        g.box(264,y-12,375,21,MILD,4)
        g.box(264,y-12,375*r['wall_s']/cap,21,COLORS[i],4)
        g.text(742,y+5,f"{r['wall_s']:.1f} s",21,INK,700,"end")
        g.text(946,y+5,f"{r['first_ms']:.0f} ms",21,INK,700,"end")
    g.text(33,467,"How often did the outputs match?",24,INK,700)
    for j,(k,n) in enumerate(zip(['arm-intel','arm-amd','intel-amd'],['Graviton4 × Intel','Graviton4 × AMD','Intel × AMD'])):
        x=32+j*316
        g.box(x,488,302,93,WHITE,12)
        g.text(x+16,520,n,18,TEXT,600)
        g.text(x+16,559,str(DATA['matches'][k])+' / 432',26,INK,700)
    g.text(35,618,"First content is the median client wait. Matching decoded replies can still be wrong.",18,TEXT)
    g.text(35,645,"Eight vCPUs each. Graviton4 and AMD exposed eight cores each. Intel exposed four.",18,TEXT)
    return g.finish()

def evidence():
    g=Chart("V19–27    /    DECISION QUALITY","Which answers survived a second test?",
        "Each host saw 48 questions. An exact answer needs the right record and destination.",
        "Exact answers by method and paired tests with decisive and irrelevant records removed.",740)
    for j,(title,labels) in enumerate([
        ("Full evidence",["Joint · 0.6B","Select · 0.6B","Select · 1.7B"]),
        ("One record removed",["Exact if sufficient","Decline if missing","Both tests passed"])]):
        top=168+246*j
        frame(g,top,228)
        g.text(52,top+41,title,22,INK,700)
        for c,l in enumerate(labels):
            g.text(448+205*c,top+41,l,18,TEXT,700,"middle")
        for i,h in enumerate(HOSTS):
            r=DATA[h]
            y=top+88+51*i
            g.text(52,y,NAMES[i],21,INK,700)
            vals=[r[k]['exact'] for k in ('joint','pick','big')] if j==0 else [r['retained']['exact'],r['missing']['none'],r['sufficient_pair']]
            for c,n in enumerate(vals):
                checked(0<=n<=48)
                x=362+205*c
                g.box(x,y-15,123,15,MILD,3)
                g.box(x,y-15,123*n/48,15,COLORS[i],3)
                g.text(x+168,y,str(n),21,INK,700,"end")
    g.text(34,682,"Joint asks for both fields. Select asks for the record and reads its destination in code.",18,TEXT)
    g.text(34,711,"Passing both tests means answering with enough evidence and declining without it.",18,TEXT)
    return g.finish()

def workers():
    g=Chart("V29    /    WORKER OVERLAP","Did parallel calls finish sooner?",
        "Each question went to the same two workers in both modes. Execution order rotated.",
        "Total time for 48 serial pairs and 48 concurrent pairs. Speedup equals serial divided by parallel.",614)
    cap=max(DATA[h][k]['seconds'] for h in HOSTS for k in ('parallel','serial'))
    for j,(k,color) in enumerate([('Serial',BLUE),('Parallel',GREEN)]):
        g.box(34+150*j,172,18,18,color,4)
        g.text(63+150*j,188,k,19,INK,600)
    g.text(943,188,"Serial ÷ parallel",18,TEXT,700,"end")
    for i,h in enumerate(HOSTS):
        y=211+i*111
        frame(g,y,101)
        g.text(50,y+58,NAMES[i],21,INK,700)
        for j,(k,c) in enumerate([('serial',BLUE),('parallel',GREEN)]):
            t=DATA[h][k]['seconds']
            g.box(243,y+24+34*j,401*t/cap,18,c,4)
            g.text(745,y+40+34*j,f'{t:.1f} s',20,INK,600,'end')
        g.text(942,y+60,f"{DATA[h]['serial']['seconds']/DATA[h]['parallel']['seconds']:.2f}×",27,INK,700,"end")
    g.text(35,579,"Repeated prompts may reuse cached work. This measures elapsed time, not electricity.",18,TEXT)
    return g.finish()

def agreement():
    g=Chart("V29   /   REDUNDANT WORKERS","When both workers agree, are they right?",
        "Two small workers received the same prompt in parallel. Each row contains 48 pairs.",
        "Each block represents one question. Compare exact agreement, wrong agreement and other outcomes.",608)
    for i,(label,c) in enumerate([('Both exact',GREEN),('Same wrong record',RED),('Other',MILD)]):
        x=[36,254,565][i]
        g.box(x,169,18,18,c,3)
        g.text(x+28,185,label,18,TEXT,700)
    for i,h in enumerate(HOSTS):
        y=214+i*111
        frame(g,y,98)
        g.text(52,y+56,NAMES[i],22,INK,700)
        r=DATA[h]['parallel']
        a,b=r['all_exact'],r['agree_incorrect']
        checked(a+b<=r['agree']<=48)
        for j in range(48):
            g.box(245+20.2*(j%24),y+24+26*(j//24),17,21,GREEN if j<a else RED if j<a+b else MILD,3)
        g.text(947,y+45,f"{a} both exact",20,GREEN,700,"end")
        g.text(947,y+73,f"{b} same wrong",20,RED,700,"end")
    g.text(35,576,"Other pairs disagreed or both declined. These workers shared model weights and settings.",18,TEXT)
    return g.finish()

def position():
    counts=json.loads((ROOT/"docs/figures/v19-position.json").read_text())
    rows=[counts[h]["retained"] for h in HOSTS]
    desc=" ".join(f"{n} scored {r['exact'][0]} of 23 with the first record and {r['exact'][1]} of 25 with the second."
                  for n,r in zip(NAMES,rows))
    g=Chart("V19–27    /    POSITION CHECK","Did it matter which record came first?",
            "After one distractor was removed, the model usually chose the second record.",desc,582)
    for i,(label,c) in enumerate([("First record decisive",BLUE),("Second record decisive",GREEN)]):
        x=36+281*i
        g.box(x,169,18,18,c,4)
        g.text(x+29,185,label,18,TEXT,700)
    g.text(946,185,"Share correct",18,TEXT,700,"end")
    for i,(h,r) in enumerate(zip(HOSTS,rows)):
        checked(r["targets"]==[23,25] and counts[h]["pick"]["targets"]==[19,14,15])
        checked(sum(r["exact"])==DATA[h]["retained"]["exact"] and sum(r["chosen"])+DATA[h]["retained"]["none"]==48)
        y=209+100*i
        frame(g,y,92)
        g.text(54,y+53,NAMES[i],21,INK,700)
        for j,(k,n) in enumerate(zip(r["exact"],r["targets"])):
            checked(0<=k<=min(n,r["chosen"][j]))
            yy=y+19+j*34
            g.box(239,yy,450,19,MILD,4)
            g.box(239,yy,450*k/n,19,[BLUE,GREEN][j],4)
            g.text(821,yy+16,f"{k} / {n}",19,TEXT,600,"end")
            g.text(944,yy+16,f"{k/n:.0%}",21,INK,700,"end")
    g.text(34,536,"Each host saw the same 48 questions. The two groups contain different questions.",18,TEXT)
    g.text(34,562,"A rule that always picks the second record would score 25 of 48 on every host.",18,TEXT)
    return g.finish()


if __name__=='__main__':
    for name,fn in [('v28-hosts',comparison),('v19-evidence',evidence),('v29-workers',workers),('v29-agreement',agreement),('v19-position',position)]:
        p=ROOT/'docs'/'figures'/(name+'.svg')
        if '--check' in sys.argv:checked(p.read_text()==fn())
        else:p.write_text(fn())
