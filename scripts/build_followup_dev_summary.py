"""Build a descriptive figure from the reported, audited follow-up DEV summary.

The server's scored.jsonl is the canonical source. This local summary is
transcribed from WorkBuddy's independently recomputed gate report and must be
replaced/revalidated against the archived raw batch when it is synced here.
"""
from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/followup_dev_20261210"
CSV_PATH = EVIDENCE / "paired_summary.csv"
OUT = EVIDENCE / "paired_comparison.png"

rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8", newline="")))
assert len(rows) == 16
assert sum(r["D_success"] == "true" for r in rows) == 14
assert sum(r["E_success"] == "true" for r in rows) == 14
assert sum(int(r["input_tokens_saved_by_E"]) for r in rows) == 1421
assert sum(int(r["input_tokens_saved_by_E"]) > 0 for r in rows) == 4

changed = [r for r in rows if int(r["input_tokens_saved_by_E"]) > 0]
changed.sort(key=lambda r: int(r["input_tokens_saved_by_E"]))
labels = [r["task_id"].split("/", 1)[1].replace("_", " ") for r in changed]
values = [int(r["input_tokens_saved_by_E"]) for r in changed]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
})
fig = plt.figure(figsize=(11.2, 5.5), constrained_layout=True, facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[0.9, 2.3])

ax0 = fig.add_subplot(gs[0])
ax0.set_axis_off()
ax0.text(0.00, 0.78, "PAIRED SUCCESS", fontsize=10, fontweight="bold", color="#23465D")
ax0.text(0.00, 0.28, "14", fontsize=25, fontweight="bold", color="#147D78", va="center")
ax0.text(0.095, 0.31, "both correct", fontsize=11, color="#202B35", va="center")
ax0.text(0.39, 0.28, "2", fontsize=25, fontweight="bold", color="#A54845", va="center")
ax0.text(0.465, 0.31, "both incorrect", fontsize=11, color="#202B35", va="center")
ax0.text(0.76, 0.28, "0", fontsize=25, fontweight="bold", color="#202B35", va="center")
ax0.text(0.815, 0.31, "discordant", fontsize=11, color="#202B35", va="center")
ax0.text(0, -0.10, "D and E had the same success outcome on all 16 DEV tasks.",
         fontsize=9, color="#3F4B55")

ax = fig.add_subplot(gs[1])
bars = ax.barh(np.arange(len(values)), values, color="#147D78", height=0.58)
ax.set_yticks(np.arange(len(labels)), labels)
ax.set_xlim(0, 930)
ax.set_xlabel("Input tokens saved by E relative to D  (D − E; positive = E uses fewer)")
ax.set_title("Token differences occurred on 4 of 16 tasks; the other 12 were tied", loc="left", pad=12,
             fontweight="bold", color="#23465D")
ax.grid(axis="x", color="#D5DDE3", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#82909A")
ax.tick_params(axis="y", length=0, pad=8, colors="#26323A")
ax.tick_params(axis="x", colors="#42515B")
for bar, value in zip(bars, values):
    ax.text(value + 12, bar.get_y() + bar.get_height() / 2, f"{value:,}",
            va="center", fontsize=10, color="#17242C", fontweight="bold")
fig.suptitle("Exploratory E/D full DEV · 16 paired tasks", fontsize=15, fontweight="bold",
             color="#152E40", x=0.02, ha="left")
fig.savefig(OUT, dpi=220, bbox_inches="tight")
plt.close(fig)
print(OUT)
