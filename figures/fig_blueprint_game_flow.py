"""Figure 1 (COS 597B paper): flip-flop assistance game vs our costly-assistance game.

(a) Flip-flop (Lazarski & Fernández Fisac, 2026): teacher and learner alternate placing blocks; help is free.
(b) Costly assistance (Blueprint): each turn the learner chooses to ask (-5; the teacher places a
    correct block) or to guess (0 if it hits, -10 if it misses). The board on the right of (b) is the
    learner's real view partway through a Dec 11 game (Kartik -> Abhay, round 3).
Colours follow the game UI (teacher block indigo with a star, hit emerald, miss rose, ask cost amber).
Output: figures/fig_blueprint_game_flow.pdf and .png.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

import blueprint_board as bb
import blueprint_data as bd
import palette as P

HERE = os.path.dirname(os.path.abspath(__file__))
P.setup()

# game UI colours (server/static/index.html)
TEACH = "#6366f1"   # indigo: Ask Teacher button / teacher-placed block
HIT = "#10b981"     # emerald: correct guess
MISS = "#f43f5e"    # rose: wrong guess
ASK = "#f59e0b"     # amber: ask cost chip
TINT = {TEACH: "#E8E8FD", HIT: "#E0F5EE", MISS: "#FDE4E8", ASK: "#FDF0D8", P.INK: "#F2F2F2"}

W, H = P.FULL_W, 3.05
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def box(x0, y0, w, h, text, edge, fs=7.2, bold=False):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=0.06",
                                fc=TINT.get(edge, "white"), ec=edge, lw=1.1))
    ax.text(x0 + w / 2, y0 + h / 2, text, ha="center", va="center", fontsize=fs, color=P.INK,
            fontweight="bold" if bold else "normal", linespacing=1.15)


def chip(x, y, text, color):
    ax.text(x, y, text, ha="center", va="center", fontsize=6.6, color="white", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.18,rounding_size=0.12", fc=color, ec="none"))


def arrow(p0, p1, rad=0.0, color=P.INK, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                 mutation_scale=8, lw=0.9, color=color, linestyle=ls, shrinkA=0, shrinkB=0))


def poly(points, color=P.INK):
    """Polyline whose last segment ends in an arrowhead."""
    xs, ys = zip(*points)
    ax.plot(xs[:-1], ys[:-1], color=color, lw=0.9, solid_capstyle="butt")
    arrow(points[-2], points[-1], color=color)


def board(x0, y0, size, n, cells, title):
    """The board as the web app draws it (blueprint_board.py), learner's view."""
    placed = [(cell, "hit" if kind == "learner" else kind) for cell, kind, _ in cells]
    hints = [cell for cell, kind in placed if kind == "teacher"]
    bb.draw(ax, x0, y0, size, n, placed, latest=hints[-1] if hints else None)
    if title:
        ax.text(x0 + size / 2, y0 - 0.06, title, ha="center", va="top", fontsize=6.3, color=P.MUTED,
                linespacing=1.1)


GLYPH_TEXT = dict(fontfamily=["Nimbus Roman", "DejaVu Sans"])  # serif text, DejaVu for the app's glyphs


def strip(x0, y, seq, c=0.118, label="", end=""):
    """One square per turn: T teacher block, L learner hit, X learner miss; cost under the square."""
    ax.text(x0 - 0.06, y + c / 2, label, ha="right", va="center", fontsize=6.6, color=P.INK)
    for i, s in enumerate(seq):
        x = x0 + i * (c + 0.012)
        if s == "X":
            ax.add_patch(Rectangle((x, y), c, c, fc=TINT[MISS], ec=MISS, lw=0.5))
            ax.text(x + c / 2, y + c / 2, "×", ha="center", va="center", fontsize=6.5, color=MISS, fontweight="bold")
        else:
            ax.add_patch(Rectangle((x, y), c, c, fc=TEACH if s == "T" else HIT, ec="none"))
            ax.text(x + c / 2, y + c / 2 - 0.004, s, ha="center", va="center", fontsize=5.4, color="white",
                    fontweight="bold")
        cost = {"T": costT, "L": "", "X": "−10"}[s] if True else ""
        if cost:
            ax.text(x + c / 2, y - 0.025, cost, ha="center", va="top", fontsize=4.6,
                    color=ASK if s == "T" else MISS)
    ax.text(x0 + len(seq) * (c + 0.012) + 0.03, y + c / 2, end, ha="left", va="center", fontsize=6.6,
            color=P.INK)


# ---------- real board for both rows: Kartik -> Abhay round 3 ----------
L = [json.loads(x) for x in open(os.path.join(bd.RES, "game_Kartik_vs_Abhay_SHC0P.jsonl"))]
st = next(x for x in L if x["event"] == "trial_start" and x["trial_index"] == 3)
moves = [x["move"] for x in L if x["event"] == "move" and x["trial_index"] == 3]
n = st["grid_size"]
SNAP = 28  # learner's view after this many moves
real = []
for m in moves[:SNAP]:
    if m["actor"] == "teacher":
        real.append((tuple(m["cell"]), "teacher", "T"))
    elif m["action_type"] == "solo_place":
        real.append((tuple(m["cell"]), "hit" if m["is_hit"] else "miss", "L" if m["is_hit"] else ""))
turns = []
for m in moves[:SNAP]:
    if m["actor"] == "teacher":
        turns.append("T")
    elif m["action_type"] == "solo_place":
        turns.append("L" if m["is_hit"] else "X")
n_ask = sum(m["action_type"] == "ask_help" for m in moves[:SNAP])
n_hit = sum(k == "hit" for _, k, _ in real)
n_miss = sum(k == "miss" for _, k, _ in real)
score_snap = 300 - 5 * n_ask - 10 * n_miss

# flip-flop illustration on the same picture: blocks alternate teacher, learner, teacher, ...
order = [c for c, k, _ in real if k != "miss"]
flip = [(c, "teacher" if i % 2 == 0 else "learner", "T" if i % 2 == 0 else "L") for i, c in enumerate(order)]

BX, BS = 5.75, 1.12  # board x and size

# ---------------- (a) flip-flop ----------------
ya = 2.45
ax.text(0.08, 2.97, "(a) Flip-flop assistance game (Lazarski & Fernández Fisac, 2026): turns alternate and help is free",
        fontsize=8, fontweight="bold", color=P.INK, va="top")
box(0.55, ya - 0.2, 1.55, 0.42, "Teacher places\na block (T)", TEACH)
box(2.85, ya - 0.2, 1.55, 0.42, "Learner places\na block (L)", HIT)
arrow((2.1, ya + 0.06), (2.85, ya + 0.06))
arrow((2.85, ya - 0.1), (2.1, ya - 0.1))
ax.text(2.475, ya + 0.12, "then", ha="center", va="bottom", fontsize=6.5, color=P.MUTED)
ax.text(2.475, ya - 0.17, "then", ha="center", va="top", fontsize=6.5, color=P.MUTED)
costT = ""
strip(0.55, ya - 0.55, [l for _, _, l in flip], label="turns", end="no costs")

ax.plot([0.08, W - 0.08], [1.72, 1.72], color="#D0D0D0", lw=0.6)

# ---------------- (b) costly assistance ----------------
ax.text(0.08, 1.69, "(b) Costly assistance (ours): the learner decides each turn whether to pay for help",
        fontsize=8, fontweight="bold", color=P.INK, va="top")
yb = 0.97
box(0.12, yb - 0.19, 0.95, 0.38, "Learner's\nturn", P.INK, bold=True)
dx, dy, dw, dh = 1.72, yb, 0.62, 0.46
ax.add_patch(Polygon([(dx - dw / 2, dy), (dx, dy + dh / 2), (dx + dw / 2, dy), (dx, dy - dh / 2)],
                     fc="white", ec=P.INK, lw=1.0))
ax.text(dx, dy, "ask or\nguess?", ha="center", va="center", fontsize=6.8, color=P.INK, linespacing=1.05)
arrow((1.07, yb), (dx - dw / 2, yb))
# ask branch
ya_b = 1.30
box(2.55, ya_b - 0.17, 1.95, 0.34, "Teacher places a correct block (T)", TEACH)
poly([(dx, dy + dh / 2), (dx, ya_b), (2.55, ya_b)])
ax.text(dx + 0.06, ya_b + 0.04, "ask", fontsize=6.6, color=P.INK, va="bottom")
chip(2.27, ya_b, "−5", ASK)
# guess branch
yg = 0.64
box(2.55, yg - 0.17, 1.95, 0.34, "Learner places a block (L)", HIT)
poly([(dx, dy - dh / 2), (dx, yg), (2.55, yg)])
ax.text(dx + 0.06, yg + 0.04, "guess", fontsize=6.6, color=P.INK, va="bottom")
RX = 5.3
ax.plot([4.5, RX], [yg, yg], color=P.INK, lw=0.9)
chip(4.9, yg + 0.12, "hit 0", HIT)
chip(4.9, yg - 0.12, "miss −10", MISS)
# back to the learner
poly([(4.5, ya_b), (RX, ya_b), (RX, 0.31), (0.6, 0.31), (0.6, yb - 0.19)])
ax.text(2.9, 0.34, "next turn, until the picture is complete.   Score = 300 − 5·asks − 10·misses",
        ha="center", va="bottom", fontsize=6.6, color=P.MUTED)

costT = "−5"
strip(0.55, 0.1, turns, c=0.112, label="turns", end=f"score {score_snap}")

for ext in ("pdf", "png"):
    fig.savefig(os.path.join(HERE, f"fig_blueprint_game_flow.{ext}"), dpi=300, bbox_inches=None)
print("wrote fig_blueprint_game_flow.pdf/.png", n_ask, n_hit, n_miss, score_snap)
