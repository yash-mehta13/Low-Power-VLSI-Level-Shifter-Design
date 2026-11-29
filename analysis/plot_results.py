#!/usr/bin/env python3
"""Generate comparison charts from data/results.csv -> docs/images/charts/."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

NAMES = {"conventional": "Conventional", "single_supply": "Single supply",
         "contention_mitigated": "Contention\nmitigated"}
BASE, STACK = "#6b7280", "#0f766e"

data = {}
with (ROOT / "data" / "results.csv").open() as f:
    for r in csv.DictReader(f):
        data.setdefault(r["topology"], {})[r["variant"]] = (float(r["power_pW"]), float(r["delay_ns"]))
topos = list(data)
x = range(len(topos))
w = 0.36


def grouped(idx, ylabel, title, fname, log=False):
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=160)
    b = [data[t]["baseline"][idx] for t in topos]
    s = [data[t]["stacked"][idx] for t in topos]
    r1 = ax.bar([i - w / 2 for i in x], b, w, label="Existing (no stacking)", color=BASE)
    r2 = ax.bar([i + w / 2 for i in x], s, w, label="Proposed (stacked)", color=STACK)
    for rects in (r1, r2):
        for r in rects:
            ax.annotate(f"{r.get_height():g}", (r.get_x() + r.get_width() / 2, r.get_height()),
                        ha="center", va="bottom", fontsize=7, xytext=(0, 2), textcoords="offset points")
    ax.set_xticks(list(x))
    ax.set_xticklabels([NAMES[t] for t in topos])
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if log:
        ax.set_yscale("log")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / fname)
    plt.close(fig)


grouped(0, "Average power (pW, log scale)", "Power consumption: existing vs. stacked level shifters",
        "power_comparison.png", log=True)
grouped(1, "Propagation delay (ns)", "Delay: existing vs. stacked level shifters", "delay_comparison.png")
print("charts written to", OUT.relative_to(ROOT))
