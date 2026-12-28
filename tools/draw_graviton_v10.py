"""Draw the V10 hold and plan comparison from reviewed aggregate counts."""
from pathlib import Path

ROWS = [('0.6B · Lead', 0, 0, 216, 72), ('0.6B · Blind', 0, 0, 216, 72), ('0.6B · Visible', 0, 0, 216, 72), ('1.7B · Lead', 29, 47, 140, 72), ('1.7B · Blind', 0, 0, 216, 72), ('1.7B · Visible', 28, 45, 143, 72)]


def render(rows):
    ink, blue, green, red, grey = "#162d46", "#315c89", "#087268", "#a84324", "#516885"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="674" viewBox="0 0 1000 674" role="img" aria-labelledby="t d">',
        '<title id="t">What happened when the team should choose a plan?</title>',
        '<desc id="d">Bars show the 216 decisions per role with a valid plan. The separate right column counts correct holds on conflicting evidence.</desc>',
        '<rect width="1000" height="674" rx="22" fill="#f4f7fb"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def text(x, y, value, size=18, color=ink, weight=400, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{value}</text>')

    text(36,44,"ENERGYPILOT    /    V10     •     GRAVITON4     /     QWEN3",17,blue,700)
    text(36,98,"When should a reviewer act?",42,weight=700)
    text(36,139,"Each role saw 216 requests with a valid plan and 72 with conflicting evidence.",21)
    for x, name, color in zip([36,278,493],["Correct plan","Wrong plan","Unnecessary hold"],[green,red,grey]):
        out.append(f'<rect x="{x}" y="174" width="16" height="16" rx="3" fill="{color}"/>')
        text(x+26,189,name,18,color,700)
    text(36,243,"Model / role",18,blue,700)
    text(281,243,"Valid plan available  ·  216",18,blue,700)
    text(965,243,"Correct holds",18,blue,700,"end")
    for j,(name,correct,wrong,held,conflict) in enumerate(rows):
        assert correct+wrong+held == 216 and min(correct,wrong,held,conflict)>=0 and conflict<=72
        y = 271 + j*51 + (24 if j>=3 else 0)
        text(36,y+22,name,18,weight=700 if j%3==0 else 400)
        left=281
        for value,color in zip([correct,wrong,held],[green,red,grey]):
            width=value*2.4
            if value:
                out.append(f'<rect x="{left:.2f}" y="{y}" width="{width:.2f}" height="30" fill="{color}"/>')
                if width>=35:
                    text(left+width/2,y+21,value,17,"#ffffff",700,"middle")
                left+=width
        text(961,y+22,f"{conflict} / 72",19,ink,700,"end")
    text(36,626,"Blind reviewers saw no lead vote. Visible reviewers saw the actual lead vote.",18,weight=700)
    text(36,654,"Counts include repeated presentations of 16 decision states. Exact totals appear in the table.",17)
    return "\n".join(out+['</g></svg>',""])


if __name__=="__main__":
    dest=Path(__file__).resolve().parents[1]/"docs/figures/graviton-v10.svg"
    dest.write_text(render(ROWS),encoding="utf8")
