"""Rebuild the V7 decision chart with aggregate counts only."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def figure():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 532" width="960" height="532" role="img" aria-labelledby="title desc">',
    '<title id="title">Which proposals can skip review?</title>',
    '<desc id="desc">Four-way agreement would stop 30 right and 57 wrong proposals. Verification stops 37 right and zero wrong. Both policies finish with 40 correct answers of 102.</desc>',
    '<rect width="960" height="532" rx="22" fill="#f3f6fb"/>',
    '<g font-family="DejaVu Sans,Arial,sans-serif">']
    def label(x,y,t,size=18,color='#162d46',weight=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{t}</text>')
    label(38,45,'ENERGYPILOT    /    07      •      GRAVITON4 REPLAY      /      102 VISITS',16,'#31587a',700)
    label(36,96,'Which proposals can skip review?',38,weight=700)
    colors=['#066a60','#aa3624','#d5dfed']
    for i,t in enumerate(['Correct early answer','Wrong early answer','Sent to review']):
        x=38+300*i
        out.append(f'<rect x="{x}" y="128" width="17" height="17" rx="4" fill="{colors[i]}"/>')
        label(x+26,143,t,18)
    for i,(title,a,b,c) in enumerate([('Four agree',30,57,15),('Agree + verify',30,0,72),('Verify alone',37,0,65)]):
        assert a+b+c==102
        y=178+i*69
        label(38,y+31,title,20,weight=700)
        x=210
        for j,n in enumerate((a,b,c)):
            if n:
                out.append(f'<rect x="{x}" y="{y}" width="{7*n}" height="48" fill="{colors[j]}"/>')
                label(x+3.5*n-14,y+32,str(n),22,'#ffffff' if j<2 else '#162d46',700)
                x+=7*n
    out.append('<rect x="32" y="400" width="896" height="105" rx="14" fill="#142f4a"/>')
    label(54,440,'40 / 102 correct at the end under every policy',26,'#ffffff',700)
    label(54,477,'Verification changes when review stops. The same 62 final errors remain.',20,'#deebf6')
    return '\n'.join(out+['</g></svg>',''])

if __name__=='__main__':
    (ROOT/'docs/figures/v7-review.svg').write_text(figure(),encoding='utf8')
