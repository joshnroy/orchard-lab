"""Blueprint per-trial score bars (COS 597B paper), paper-sized version of the Dec 11 bar chart.

One group of bars per board (12 boards: Abhay/Kartik and Minseo/Robin, 3 rounds each), with the
board's target sprite drawn under its group. Bars: human pair, always ask, Opus, Fable,
Opus -> Astra, Astra -> Opus. A last group
shows each pair's mean over the 12 boards with SD error bars. Output: figures/fig_blueprint_scores.pdf and .png.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

import blueprint_data as bd
import palette as P

HERE = os.path.dirname(os.path.abspath(__file__))
P.setup()
C = P.BLUEPRINT_COLOR
SERIES = ["human", "always_ask", "opus", "fable", "opus_astra", "astra_opus"]
LABEL = {"human": "Human → human", "always_ask": "Always ask (baseline)", "opus": "Opus → Opus",
         "fable": "Fable → Fable", "opus_astra": "Opus → Astra", "astra_opus": "Astra → Opus"}

rows = bd.load()
by = {(r["method"], r["board"]): r for r in rows}
boards = [f"{tag}{r}" for _, _, _, tag in bd.GAMES for r in bd.ROUNDS]  # in game order
# bars (and legend) ordered by mean score over the boards, lowest first
SERIES.sort(key=lambda m: np.mean([by[m, b]["score"] for b in boards]))


def sprites():
    out = {}
    for t, l, code, tag in bd.GAMES:
        L = [json.loads(x) for x in open(os.path.join(bd.RES, f"game_{t}_vs_{l}_{code}.jsonl"))]
        for r in bd.ROUNDS:
            st = next(x for x in L if x["event"] == "trial_start" and x["trial_index"] == r)
            out[f"{tag}{r}"] = (st["grid_size"], {tuple(c) for c in st["target_cells"]},
                                st["category"].split(" &")[0])
    return out


SPR = sprites()
n_b = len(boards)
GAP = 0.35  # extra space before the summary group
x_mean = n_b + GAP  # summary group: mean +- SD over the 12 boards
fig = plt.figure(figsize=(P.FULL_W, 2.75))
ax = fig.add_axes([0.075, 0.34, 0.915, 0.63])
x = np.arange(n_b)
w = 0.135
for i, m in enumerate(SERIES):
    v = np.array([by[m, b]["score"] for b in boards])
    off = (i - (len(SERIES) - 1) / 2) * w
    ax.bar(x + off, v, w * 0.9, color=C[m], zorder=2, label=LABEL[m])
    for j in np.where(v == 0)[0]:  # make zero-height bars visible
        ax.plot([x[j] + off - w * 0.45, x[j] + off + w * 0.45], [0, 0], color=C[m], lw=1.6, zorder=3)
    ax.bar(x_mean + off, v.mean(), w * 0.9, color=C[m], zorder=2)
    ax.errorbar(x_mean + off, v.mean(), yerr=v.std(ddof=1), fmt="none", ecolor="#333333",
                elinewidth=0.7, capsize=1.6, capthick=0.7, zorder=4)
ax.axhline(0, color=P.MUTED, lw=0.6, zorder=1)
ax.set_xlim(-0.5, x_mean + 0.5)
ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
ax.set_ylabel("final score")
ax.set_ylim(-100, 305)
ax.set_yticks([-100, 0, 100, 200, 300])
ax.set_yticklabels(["\u2212100", "0", "100", "200", "300"])
ax.grid(axis="y", color="#E6E6E6", lw=0.5, zorder=0)
ax.set_facecolor("none")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.33), ncol=3, frameon=False, fontsize=7,
          handlelength=1.2, columnspacing=1.6)

# dividers between boards (darker between human pairs) and sprites under each group
fig.canvas.draw()
inv = fig.transFigure.inverted()
pos = ax.get_position()
spr_w = 0.058
spr_h = spr_w * P.FULL_W / 2.75
spr_y = pos.y0 - spr_h - 0.012
for k in range(1, n_b + 1):
    xk = k - 0.5 if k < n_b else n_b - 0.5 + GAP / 2
    xf = inv.transform(ax.transData.transform((xk, 0)))[0]
    major = k % len(bd.ROUNDS) == 0
    fig.add_artist(Line2D([xf, xf], [spr_y - 0.05, pos.y1], transform=fig.transFigure,
                          color="#B0B0B0" if major else "#E2E2E2", lw=0.8 if major else 0.5, zorder=0))
for j, b in enumerate(boards):
    n, cells, cat = SPR[b]
    xf = inv.transform(ax.transData.transform((x[j], 0)))[0]
    sa = fig.add_axes([xf - spr_w / 2, spr_y, spr_w, spr_h])
    img = np.ones((n, n, 3)) * 0.95
    for (r, c) in cells:
        img[r, c] = (0.1, 0.1, 0.1)
    sa.imshow(img, interpolation="nearest")
    sa.set_xticks([])
    sa.set_yticks([])
    for s in sa.spines.values():
        s.set_color("#C8C8C8")
        s.set_linewidth(0.5)
    sa.set_xlabel(f"{cat}, {len(cells)}", fontsize=6, color=P.MUTED, labelpad=1.5)
xf = inv.transform(ax.transData.transform((x_mean, 0)))[0]
fig.text(xf, spr_y + spr_h / 2, "Mean\n± SD", ha="center", va="center", fontsize=7,
         color="#333333", fontweight="bold")

for ext in ("pdf", "png"):
    fig.savefig(os.path.join(HERE, f"fig_blueprint_scores.{ext}"), dpi=300, bbox_inches=None)
print("wrote fig_blueprint_scores.pdf/.png")
