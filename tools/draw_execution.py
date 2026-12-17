"""Rebuild the two conceptual diagrams from the repository root. No data inputs."""
from pathlib import Path
from xml.sax.saxutils import escape

DOCS = Path(__file__).resolve().parents[1] / "docs"
INK, BLUE, GREEN, RUST = "#102945", "#245da0", "#086459", "#993e1c"


def diagram(name, title, desc, body):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 480" width="1000" height="480" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(desc)}</desc>
<rect width="1000" height="480" fill="#f4f7fb" rx="18"/>
<g font-family="Arial, sans-serif" fill="{INK}">
{label(36, 48, title, 28, 700)}
{label(962, 46, 'ILLUSTRATIVE', 16, 700, RUST, 'end')}
{body}
</g>
</svg>
"""
    (DOCS / (name + ".svg")).write_bytes(svg.encode())


def label(x, y, text, size=19, weight=400, color=INK, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(text)}</text>\n')


def box(x, y, width, text, color):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="44" rx="7" fill="{color}"/>\n'
            + label(x+width/2, y+29, text, 18, 600, "white", "middle"))


def line(x, y, end, bottom):
    return f'<path d="M{x} {y} L{end} {bottom}" stroke="#a5b6c8" stroke-width="2"/>\n'


def timeline():
    parts = [line(206, 78, 206, 390), line(600, 78, 600, 390), line(958, 78, 958, 390)]
    for i, heading in enumerate(["Application", "Host", "GPU compute", "Copy engine", "Board sensor"]):
        parts.append(label(36, 111+i*64, heading, 19, 600))
    parts.extend([box(212, 82, 382, "Prefill", INK), box(606, 82, 346, "Decode", INK),
                  box(217, 146, 119, "Submit", BLUE), box(438, 146, 156, "Wait", RUST),
                  box(608, 146, 111, "Submit", BLUE), box(814, 146, 138, "Wait", RUST),
                  box(264, 210, 142, "Kernel A", GREEN), box(426, 210, 153, "Kernel B", GREEN),
                  box(674, 210, 128, "Kernel C", GREEN), box(824, 210, 119, "Kernel D", GREEN),
                  box(347, 274, 171, "Transfer", BLUE)])
    for x in range(247, 955, 135):
        parts.append(f'<circle cx="{x}" cy="360" r="8" fill="{RUST}"/>\n')
    parts.extend([line(36, 402, 960, 402), label(36, 445, "Time runs left to right. Dots mark reads, not watts. Overlap cannot assign joules.", 20)])
    diagram("cuda-timeline", "What happened before the first token?",
            "A transfer overlaps two kernels during prefill. Device work continues during host waits.",
            "".join(parts))


def layouts():
    parts = [label(36, 87, "Same arrivals, two workers, one deadline policy and one drain rule.", 20),
             line(500, 110, 500, 381)]
    for x, title in [(36, "Shared pool"), (531, "Split pool")]:
        parts.append(label(x, 140, title, 23, 700))
    for y, worker in [(163, "A"), (304, "B")]:
        parts.extend([label(36, y+29, worker, 20, 700), box(68, y, 174, "Prefill", BLUE),
                      box(249, y, 210, "Decode", GREEN)])
    parts.extend([label(68, 261, "KV state stays on the worker.", 19),
                  label(531, 192, "A", 20, 700), box(562, 163, 393, "Prefill", BLUE),
                  line(585, 207, 585, 300), '<path d="M576 292 L585 304 L594 292" fill="#476584"/>',
                  label(610, 261, "KV state crosses the link", 19, 700, RUST),
                  label(531, 333, "B", 20, 700), box(562, 304, 393, "Decode", GREEN),
                  line(36, 392, 960, 392),
                  label(36, 427, "System boundary", 19, 700),
                  label(36, 456, "Cover both workers, host, transport and idle time. Count each energy domain once.", 19)])
    diagram("serving-layouts", "Where does the KV cache travel?",
            "Shared workers each handle both phases. Split workers exchange key and value state.",
            "".join(parts))


if __name__ == "__main__":
    timeline()
    layouts()
