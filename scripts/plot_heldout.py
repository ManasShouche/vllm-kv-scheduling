"""Draw docs/figures/heldout.svg from the public held-out records."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

ROOT = Path(__file__).resolve().parent.parent
gates = json.loads((ROOT / "results/heldout/independent-gates.json").read_text())
pairs = json.loads((ROOT / "results/heldout/independent-fairness.json").read_text())
seeds = sorted(gates)

BASE, CAND = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "svg.fonttype": "none"})
fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), facecolor="white")

w = 0.36
for i, s in enumerate(seeds):
    b, c = gates[s]["baseline_recompute"], gates[s]["candidate_recompute"]
    left.bar(i - w / 2 - 0.01, b, w, color=BASE, label="vLLM default victim" if i == 0 else None)
    left.bar(i + w / 2 + 0.01, c, w, color=CAND, label="cost-aware victim" if i == 0 else None)
    cut = 1 - c / b
    left.text(i, max(b, c) + 500, f"−{cut:.0%}" if cut > 0.005 else "no change",
              ha="center", color=INK, fontsize=9)
left.set_xticks(range(len(seeds)), [f"seed {s}" for s in seeds])
left.set_ylabel("recomputed token positions")
left.set_title("Repeated prefill work", loc="left", fontsize=11)
left.legend(frameon=False, loc="upper left")
left.set_ylim(0, 22000)
left.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))

for i, s in enumerate(seeds):
    d = [p["completion_delta_s"] for p in pairs[s]["pairs"] if not p["censored"]]
    xs = [i + ((k * 0.6180339) % 1 - 0.5) * 0.5 for k in range(len(d))]
    right.scatter(xs, d, s=14, color=CAND, alpha=0.7, linewidths=0)
    worst = max(d)
    if worst < 1:
        continue
    right.annotate(f"+{worst:.1f} s", (xs[d.index(worst)], worst), xytext=(6, 0),
                   textcoords="offset points", va="center", fontsize=9, color=INK)
right.axhline(0, color=MUTED, linewidth=1)
right.set_xticks(range(len(seeds)), [f"seed {s}" for s in seeds])
right.set_ylabel("completion time change per request (s)")
right.set_title("Per-request cost (positive = slower)", loc="left", fontsize=11)

for ax in (left, right):
    ax.set_facecolor("white")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)

fig.tight_layout()
out = ROOT / "docs/figures/heldout.svg"
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, metadata={"Date": None})
print(out)
