#!/usr/bin/env python3
"""Derive comparison metrics from the values reported in Tables I and II.

Reads data/results.csv (values transcribed from the project report) and prints /
writes the power and delay change of each stacked circuit relative to its baseline.
Pure standard library, so it runs anywhere.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "results.csv"
OUT = ROOT / "data" / "derived_metrics.json"

LABELS = {
    "conventional": "Conventional (CLS)",
    "single_supply": "Single supply (SSLS)",
    "contention_mitigated": "Contention mitigated (CMLS)",
}


def load():
    table = {}
    with SRC.open() as f:
        for row in csv.DictReader(f):
            table.setdefault(row["topology"], {})[row["variant"]] = {
                "power_pW": float(row["power_pW"]),
                "delay_ns": float(row["delay_ns"]),
            }
    return table


def main():
    table = load()
    derived = {}
    print(f"{'Topology':30s} {'P base (pW)':>12s} {'P stack (pW)':>13s} "
          f"{'P saving':>9s} {'t base (ns)':>12s} {'t stack (ns)':>13s} {'delay chg':>10s}")
    for topo, v in table.items():
        b, s = v["baseline"], v["stacked"]
        saving = 1 - s["power_pW"] / b["power_pW"]
        factor = b["power_pW"] / s["power_pW"]
        delay_change = s["delay_ns"] / b["delay_ns"] - 1
        derived[topo] = {
            "label": LABELS[topo],
            "baseline": b,
            "stacked": s,
            "power_saving_pct": round(saving * 100, 2),
            "power_reduction_factor": round(factor, 2),
            "delay_change_pct": round(delay_change * 100, 2),
        }
        print(f"{LABELS[topo]:30s} {b['power_pW']:12.3f} {s['power_pW']:13.3f} "
              f"{saving*100:8.2f}% {b['delay_ns']:12.5f} {s['delay_ns']:13.5f} "
              f"{delay_change*100:+9.2f}%")
    OUT.write_text(json.dumps(derived, indent=2) + "\n")
    print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
