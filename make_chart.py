#!/usr/bin/env python3
"""Render docs/benchmark.png from docs/benchmark-results.json.

Bar chart: public-example runtimes + max-size synthetic vs the 0.5 s
winner-bar. Run after benchmark.py.
"""

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "docs", "benchmark-results.json")) as f:
    res = json.load(f)

labels = []
times = []
colors = []
for case, r in res["examples"].items():
    labels.append(case)
    times.append(r["seconds"])
    colors.append("#2f7d32" if r["pass"] else "#c62828")
labels.append("max-synthetic\n25k/60k/50k")
times.append(res["synthetic"]["max_size"]["seconds"])
colors.append("#2f7d32" if res["synthetic"]["max_size"]["pass"] else "#c62828")

fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=110)
bars = ax.bar(labels, times, color=colors, width=0.62)
ax.axhline(0.5, color="#c62828", linestyle="--", linewidth=1.2,
           label="winner-bar 0.5 s (max-size test)")
for b, t in zip(bars, times):
    ax.text(b.get_x() + b.get_width() / 2, t + 0.012, f"{t:.3f} s",
            ha="center", va="bottom", fontsize=9)
ax.set_ylabel("seconds (wall, incl. Python start)")
ax.set_title("Shortest Path Blitz — local benchmark (this VM, CPython 3.12)")
ax.set_ylim(0, max(times + [0.5]) * 1.25)
ax.legend(loc="upper right", fontsize=9)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
out = os.path.join(HERE, "docs", "benchmark.png")
fig.savefig(out)
print("wrote", out, os.path.getsize(out), "bytes")
