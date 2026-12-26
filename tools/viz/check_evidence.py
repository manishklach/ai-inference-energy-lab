"""Check figure inputs against the public ledger with the standard library."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[2]
source = (root / "docs/research-progress.md").read_text(encoding="utf8")
ledger = {row.split(chr(96))[1]: row.split("|")[1] for row in source.splitlines()
          if row.startswith("| `") and row.count("`") >= 2}
rows = json.loads((root / "tools/viz/public_evidence.json").read_bytes())["measures"]
data = {row["id"]: row for row in rows}


def check(condition, label):
    if not condition:
        raise ValueError(f"Review public figure evidence: {label}")


def numbers(key, values):
    actual = re.findall(r"\d+(?:\.\d+)?", ledger[key])
    check([float(v) for v in actual] == list(values), key)


m = data["rtt3090"]
numbers("traffic", [3090, *[m["values"][k] for k in ("back_to_back", "evenly_spaced", "burst")],
                    m["spacing_increase_percent"], m["burst_follower_median_first_token_ms"]])
m = data["mi300x_draft"]
numbers("throughput", [300, m["throughput_target_only_tok_s"], m["throughput_gpu_drafting_tok_s"],
                       m["throughput_serial_verification_tok_s"]])
numbers("draft", [300, m["exactness_default"], m["exactness_default_out_of"], m["exactness_serial"],
                  m["exactness_serial_out_of"], 512, 205, 133])
m = data["burst"]
numbers("burst", [m["qualified"], m["qualified"] + m["late_only"] + m["wrong_and_late"],
                  m["late_only"], m["wrong_and_late"], m["gross_joules"], m["qualified"],
                  m["joules_per_qualified_answer"]])
check(m["gross_joules"] == m["board_draw_w"] * m["window_seconds"] ==
      m["qualified"] * m["joules_per_qualified_answer"], "burst energy")
m = data["inventory"]
numbers("inventory", [m[k] for k in ("leases", "gpu_types", "checkpoints", "workload_labels", "request_rows", "cpu_trials")])
numbers("windows", [m["window_records"], *[m["window_verdicts"][k] for k in ("pass", "fail", "warmup")],
                    *[m["energy_status"][k] for k in ("consistent", "invalid", "unavailable")]])
m = data["owned"]
numbers("owned", [v for n, ms in zip(m["qualified"], m["deadline_ms"]) for v in (n, m["offered"], ms)])
m = data["controls"]
numbers("scheduled", [m["scheduled_qualified"], 4, m["scheduled_board_j"], m["scheduled_board_j"] / m["scheduled_qualified"]])
numbers("repair", [m["coding_jqt"], m["coding_board_j"]])
m = data["illustrative_deadline"]
for case in ("a", "b"):
    times = m[f"first_token_times_ms_case_{case}"]
    n = sum(t <= m["first_token_deadline_ms"] for t in times)
    check(", ".join(map(str, times)) in source and n == m[f"case_{case}_timely_correct"] and
          round(m["gross_joules"] / n, 2) == m[f"case_{case}_jqa"], case)
for path in (root / "docs/visuals").glob("*.svg"):
    svg = ElementTree.parse(path).getroot()
    _, _, width, height = map(float, svg.attrib["viewBox"].split())
    for node in svg.iter():
        check("transform" not in node.attrib, f"{path} requires absolute coordinates")
        if node.tag.endswith("}text"):
            check(0 <= float(node.get("x")) < width and 0 < float(node.get("y")) < height, path)
