"""Generate reproducible research graphs from public evidence.

Reads tools/viz/public_evidence.json and writes PNG figures to docs/visuals/graphs/.
Every figure labels its source, units, measurement boundary, sample size and limitations.
No private data, no fabricated curves, no new measurements.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "tools/viz/public_evidence.json").read_text(encoding="utf8"))
OUT = ROOT / "docs/visuals/graphs"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1f2937"
BLUE = "#2563eb"
GREEN = "#059669"
AMBER = "#b45309"
RED = "#b91c1c"
GRAY = "#6b7280"
LIGHT = "#e5e7eb"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.edgecolor": GRAY,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.bbox": "tight",
        "savefig.dpi": 150,
    }
)


def footer(ax, text: str, y: float = -0.28):
    ax.text(
        0.0,
        y,
        text,
        transform=ax.transAxes,
        fontsize=8,
        color=GRAY,
        va="top",
        ha="left",
        wrap=True,
    )


def save(fig, name: str):
    path = OUT / name
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


def fig_ax(title: str, ylabel: str):
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ax.set_title(title, fontsize=13, fontweight="bold", color=INK, loc="left", pad=12)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    return fig, ax


# ---------------------------------------------------------------------------
# 1. RTX 3090 traffic — board joules per completed answer by schedule
# ---------------------------------------------------------------------------
def graph_rtt3090():
    m = next(x for x in DATA["measures"] if x["id"] == "rtt3090")
    labels = ["Back-to-back", "Evenly spaced", "Burst"]
    values = [m["values"]["back_to_back"], m["values"]["evenly_spaced"], m["values"]["burst"]]
    colors = [GREEN, AMBER, BLUE]
    fig, ax = fig_ax(
        "RTX 3090 — board energy per completed answer, by arrival schedule",
        "Joules per completed answer (board)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.55, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 6,
            f"{v:.1f} J",
            ha="center",
            fontsize=11,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, max(values) * 1.25)
    ax.set_xlabel("Schedule (three 18 s windows per schedule on one board)", fontsize=10)
    footer(
        ax,
        "Source: README.md 'Findings from GPU Inference Lab · RTX 3090'. "
        "Sample: 9 requests × 128 tokens per window, idle tail included. One board; completed-answer denominator; "
        "no qualification, no independent accuracy claim. Spacing raised the median by 9.1% vs back-to-back. "
        "Burst followers waited a median 612 ms to first token. Does not rank devices.",
    )
    save(fig, "graph-rtt3090-traffic.png")


# ---------------------------------------------------------------------------
# 2. MI300X throughput — code tokens per second by method
# ---------------------------------------------------------------------------
def graph_mi300x_throughput():
    m = next(x for x in DATA["measures"] if x["id"] == "mi300x_draft")
    labels = ["Target only", "GPU drafting", "GPU drafting +\nserial verification"]
    values = [
        m["throughput_target_only_tok_s"],
        m["throughput_gpu_drafting_tok_s"],
        m["throughput_serial_verification_tok_s"],
    ]
    colors = [BLUE, GREEN, RED]
    fig, ax = fig_ax(
        "MI300X — code-prompt throughput by verification method",
        "Tokens per second (median of 3 instrumented runs)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.55, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 6,
            f"{v:.1f}",
            ha="center",
            fontsize=11,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, max(values) * 1.3)
    ax.set_xlabel("Method (Qwen2.5-7B target, 0.5B drafter)", fontsize=10)
    footer(
        ax,
        "Source: README.md 'MI300X · When does speculative decoding change an answer?'. "
        "Code prompt, medians from three instrumented runs. Serial verification restored target-only scores; "
        "parallel draft verification changed a close token choice. No energy or cross-model ranking.",
    )
    save(fig, "graph-mi300x-throughput.png")


# ---------------------------------------------------------------------------
# 3. MI300X exactness — patched answers matching target-only tokens
# ---------------------------------------------------------------------------
def graph_mi300x_exactness():
    m = next(x for x in DATA["measures"] if x["id"] == "mi300x_draft")
    labels = ["Default verification", "Serial verification"]
    values = [m["exactness_default"], m["exactness_serial"]]
    colors = [RED, GREEN]
    fig, ax = fig_ax(
        "MI300X — patched answers matching all target-only tokens",
        "Answers exact (out of 12)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.5, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 0.3,
            f"{v} / 12",
            ha="center",
            fontsize=12,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, 14)
    ax.set_yticks([0, 4, 8, 12])
    ax.set_xlabel("Verification mode (two prompts, 512 tokens each)", fontsize=10)
    footer(
        ax,
        "Source: README.md 'MI300X · Decoding'. All 12 patched answers matched all 512 target-only tokens with serial checks; "
        "default matched 0 of 12. Close choices at code position 205 and prose position 133. "
        "Exactness is relative to target-only output on these two prompts.",
    )
    save(fig, "graph-mi300x-exactness.png")


# ---------------------------------------------------------------------------
# 4. CPU burst fixture — nine-request outcome breakdown
# ---------------------------------------------------------------------------
def graph_burst_qualification():
    m = next(x for x in DATA["measures"] if x["id"] == "burst")
    labels = ["Correct and timely", "Correct but late", "Wrong and late"]
    values = [m["qualified"], m["late_only"], m["wrong_and_late"]]
    colors = [GREEN, AMBER, RED]
    fig, ax = fig_ax(
        "CPU burst fixture — outcome of nine completed requests",
        "Requests (synthetic simulation)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.55, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 0.15,
            str(v),
            ha="center",
            fontsize=12,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, 7)
    ax.set_yticks(range(0, 8))
    ax.set_xlabel("Verdict against the 500 ms first-token / 1,000 ms completion deadlines", fontsize=10)
    footer(
        ax,
        "Source: README.md 'Run the CPU benchmark'. Nine synthetic requests; 3 of 9 qualify. "
        "Gross energy 180 simulated J over an 18 s window (10 W board draw) including a 48 J idle tail. "
        "180 J ÷ 3 qualified = 60 simulated J per qualified answer. Service fails even when replay passes.",
    )
    save(fig, "graph-burst-qualification.png")


# ---------------------------------------------------------------------------
# 5. Deadline sensitivity — illustrative 2 ms change moves JQA by a third
# ---------------------------------------------------------------------------
def graph_deadline_sensitivity():
    m = next(x for x in DATA["measures"] if x["id"] == "illustrative_deadline")
    labels = ["All 4 timely\n(≤ 500 ms)", "3 of 4 timely\n(one at 501 ms)"]
    values = [m["case_a_jqa"], m["case_b_jqa"]]
    colors = [GREEN, AMBER]
    fig, ax = fig_ax(
        "Illustrative — first-token deadline sensitivity of JQA",
        "Simulated joules per qualified answer (gross 100 J held fixed)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.5, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 1,
            f"{v:.2f} J",
            ha="center",
            fontsize=12,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, 40)
    ax.set_xlabel("First-token times (ms); deadline 500 ms inclusive", fontsize=10)
    footer(
        ax,
        "Source: docs/research-progress.md 'Does monitoring change the score?'. Illustrative arithmetic only. "
        "A 2 ms change in one request (499 → 501 ms) raises the ratio from 25.00 to ≈33.33 J (+1/3). "
        "Does not establish why latency changed. Gross energy held at 100 J to isolate the denominator.",
    )
    save(fig, "graph-deadline-sensitivity.png")


# ---------------------------------------------------------------------------
# 6. Inventory summary — window verdicts and energy status
# ---------------------------------------------------------------------------
def graph_inventory():
    m = next(x for x in DATA["measures"] if x["id"] == "inventory")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    fig.suptitle(
        "Audited research inventory — 70 window records, 13 December 2026 snapshot",
        fontsize=13,
        fontweight="bold",
        color=INK,
        x=0.02,
        ha="left",
        y=0.99,
    )
    v = m["window_verdicts"]
    ax1.bar(["Pass", "Fail", "Warmup"], [v["pass"], v["fail"], v["warmup"]], color=[GREEN, RED, GRAY], width=0.5, zorder=3)
    for b, val, lab in zip(
        ax1.patches,
        [v["pass"], v["fail"], v["warmup"]],
        ["Pass", "Fail", "Warmup"],
    ):
        ax1.text(b.get_x() + b.get_width() / 2, val + 1, str(val), ha="center", fontweight="bold", color=INK)
    ax1.set_ylim(0, 65)
    ax1.set_title("Window verdicts (70)", fontsize=11, color=INK)
    ax1.set_ylabel("Windows", fontsize=10)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=LIGHT, linewidth=0.8)
    ax1.set_axisbelow(True)

    e = m["energy_status"]
    ax2.bar(["Consistent", "Invalid", "Unavailable"], [e["consistent"], e["invalid"], e["unavailable"]], color=[GREEN, RED, GRAY], width=0.5, zorder=3)
    for b, val, lab in zip(
        ax2.patches,
        [e["consistent"], e["invalid"], e["unavailable"]],
        ["Consistent", "Invalid", "Unavailable"],
    ):
        ax2.text(b.get_x() + b.get_width() / 2, val + 1, str(val), ha="center", fontweight="bold", color=INK)
    ax2.set_ylim(0, 42)
    ax2.set_title("Energy status of same 70", fontsize=11, color=INK)
    ax2.set_ylabel("Windows", fontsize=10)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LIGHT, linewidth=0.8)
    ax2.set_axisbelow(True)

    fig.text(
        0.02,
        -0.10,
        "Source: docs/research-progress.md 'Counting the research subset'. "
        "Reviewed selection only: 6 leases, 3 GPU types, 2 checkpoints, 7 workload labels, 100 request rows, 72 CPU trials. "
        "Consistency is not calibration or qualification. Not a census; cannot support program-wide counts.",
        fontsize=8,
        color=GRAY,
        va="top",
    )
    plt.tight_layout(rect=[0, 0.06, 1, 0.92])
    path = OUT / "graph-inventory-summary.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("wrote", path)


# ---------------------------------------------------------------------------
# 7. GPU inventory — leases, types, checkpoints, workload labels
# ---------------------------------------------------------------------------
def graph_gpu_inventory():
    m = next(x for x in DATA["measures"] if x["id"] == "inventory")
    labels = ["GPU leases", "GPU types", "Checkpoints", "Workload labels", "Request rows", "CPU trials"]
    values = [m["leases"], m["gpu_types"], m["checkpoints"], m["workload_labels"], m["request_rows"], m["cpu_trials"]]
    fig, ax = fig_ax(
        "Audited inventory — counts by category",
        "Count (reviewed selection only)",
    )
    bars = ax.bar(labels, values, color=[BLUE, GREEN, AMBER, RED, GRAY, INK], width=0.55, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + max(values) * 0.02,
            str(v),
            ha="center",
            fontsize=11,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, max(values) * 1.18)
    ax.tick_params(axis="x", labelsize=9)
    ax.set_xlabel("Category (13 Dec 2026 snapshot)", fontsize=10)
    footer(
        ax,
        "Source: docs/research-progress.md 'Counting the research subset'. "
        "Reviewed selection only; repeated samples and separate rentals do not establish independent replication. "
        "RTX 3090, H200 and MI300X; a later lease may reuse a board.",
    )
    save(fig, "graph-gpu-inventory.png")


# ---------------------------------------------------------------------------
# 8. Owned deadline sensitivity — one millisecond moves 9/9 to 0/9
# ---------------------------------------------------------------------------
def graph_owned():
    m = next(x for x in DATA["measures"] if x["id"] == "owned")
    labels = [f"Deadline {ms} ms" for ms in m["deadline_ms"]]
    values = m["qualified"]
    colors = [GREEN, RED]
    fig, ax = fig_ax(
        "Owned synthetic fixture — qualification vs. deadline",
        "Requests qualifying (out of 9)",
    )
    bars = ax.bar(labels, values, color=colors, width=0.5, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 0.2,
            f"{v}/9",
            ha="center",
            fontsize=12,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, 10)
    ax.set_yticks(range(0, 10))
    ax.set_xlabel("Scripted completion times; no physical evidence", fontsize=10)
    footer(
        ax,
        "Source: docs/research-progress.md public claim ledger ('owned'). "
        "9/9 qualify at 400 ms; 0/9 qualify at 399 ms. Scripted times and energy, one-millisecond cliff. "
        "Illustrates why deadlines and qualification rules must be prespecified.",
    )
    save(fig, "graph-owned-deadline.png")


# ---------------------------------------------------------------------------
# 9. Public synthetic controls — JQA across runnable examples
# ---------------------------------------------------------------------------
def graph_synthetic_controls():
    labels = ["Serial traffic\n(burst fixture)", "Scheduled stepping", "Coding task (JQT)"]
    items = {row["id"]: row for row in DATA["measures"]}
    m = items["controls"]
    values = [items["burst"]["joules_per_qualified_answer"],
              m["scheduled_board_j"] / m["scheduled_qualified"], m["coding_jqt"]]
    colors = [BLUE, GREEN, AMBER]
    fig, ax = fig_ax(
        "Runnable public synthetic controls — energy per qualified unit",
        "Simulated joules per qualified unit",
    )
    bars = ax.bar(labels, values, color=colors, width=0.55, zorder=3)
    for b, v in zip(bars, values):
        ax.text(
            b.get_x() + b.get_width() / 2,
            v + 1,
            f"{v:g} J",
            ha="center",
            fontsize=12,
            fontweight="bold",
            color=INK,
        )
    ax.set_ylim(0, 70)
    ax.set_xlabel("CPU example (no GPU, model weights or credentials)", fontsize=10)
    footer(
        ax,
        "Source: README.md 'Run the CPU benchmark' and docs/research-progress.md public claim ledger. "
        "Serial: 180 J ÷ 3 = 60 JQA. Scheduled: 20 J ÷ 2 = 10 JQA. Coding: 8 JQT including 5 board J counted once. "
        "All simulated; scores cannot rank hardware.",
    )
    save(fig, "graph-synthetic-controls.png")


if __name__ == "__main__":
    graph_rtt3090()
    graph_mi300x_throughput()
    graph_mi300x_exactness()
    graph_burst_qualification()
    graph_deadline_sensitivity()
    graph_inventory()
    graph_gpu_inventory()
    graph_owned()
    graph_synthetic_controls()
    print("done: 9 graphs")
