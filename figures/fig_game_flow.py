"""How the game works: start state, the daily action loop, scoring, and who plays.

Writes figures/fig_game_flow.pdf and figures/fig_game_flow.png (dpi 300).
Mechanics follow README.md ("The task") and AppleEnv.rulesText() in index.html.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image

import palette

HERE = Path(__file__).resolve().parent
SCREENSHOT = HERE / "assets" / "game_screenshot.png"
OUT = HERE / "fig_game_flow"

palette.setup()

W, H = palette.FULL_W, 2.76          # figure size in inches; axes data units = inches
FS_TITLE, FS_BODY, FS_SMALL = 8.5, 7.5, 7

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def box(x, y, w, h, fill="none", edge=palette.PANEL_EDGE, lw=0.6, r=0.05, z=1, ls="-"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                       facecolor=fill, edgecolor=edge, linewidth=lw, zorder=z, linestyle=ls)
    ax.add_patch(p)
    return p


def text(x, y, s, size=FS_BODY, color=palette.INK, ha="left", va="center", weight="normal",
         style="normal", z=5, **kw):
    return ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, fontweight=weight,
                   fontstyle=style, zorder=z, **kw)


def arrow(p0, p1, rad=0.0, color=palette.MUTED, lw=0.8, style="-|>", z=3, ms=7):
    a = FancyArrowPatch(p0, p1, connectionstyle=f"arc3,rad={rad}", arrowstyle=style,
                        mutation_scale=ms, color=color, linewidth=lw, zorder=z,
                        shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    return a


def panel_title(x, y, num, title):
    text(x, y, f"{num}", weight="bold", size=FS_TITLE)
    text(x + 0.11, y, title, weight="bold", size=FS_TITLE)


def button_crop(x0, x1):
    """Colour crop of one action button from the game screenshot."""
    img = Image.open(SCREENSHOT).convert("RGB")
    crop = img.crop((x0, 858, x1, 1002))
    return np.asarray(crop)


# ---------------------------------------------------------------------------
# layout (inches)
TOP_Y0, TOP_Y1 = 0.68, H - 0.02     # top row of panels
BOT_Y0, BOT_Y1 = 0.02, 0.62         # "who plays" strip
TITLE_Y = TOP_Y1 - 0.13

P1 = (0.02, 1.22)                   # x0, x1 of panel 1
P2 = (1.36, 5.62)
P3 = (5.76, W - 0.02)

for x0, x1 in (P1, P2, P3):
    box(x0, TOP_Y0, x1 - x0, TOP_Y1 - TOP_Y0)

# ---------------------------------------------------------------------------
# 1 Start
x = P1[0] + 0.08
panel_title(x, TITLE_Y, 1, "Start")
text(x, TITLE_Y - 0.25, "20 apples", size=FS_BODY + 0.5, weight="bold", color=palette.ACTION_COLOR["defend"])
text(x, TITLE_Y - 0.42, "seen by the player", size=FS_SMALL, color=palette.MUTED, style="italic")

hx0, hx1 = P1[0] + 0.06, P1[1] - 0.06
hy0, hy1 = TOP_Y0 + 0.07, TITLE_Y - 0.58
box(hx0, hy0, hx1 - hx0, hy1 - hy0, fill=palette.GAME_PAPER, edge=palette.GAME_WOOD, lw=0.7, r=0.04)
# "hidden" tag on the box's top edge
tag_w = 0.40
box(hx1 - tag_w - 0.05, hy1 - 0.07, tag_w, 0.14, fill=palette.GAME_WOOD, edge=palette.GAME_WOOD, r=0.03, z=4)
text(hx1 - tag_w / 2 - 0.05, hy1, "hidden", size=6.5, color="white", ha="center", z=6)

lx = hx0 + 0.06
rows = [
    ("skill", r"$k_0 \in \{0,\ldots,0.5\}$"),
    ("learning rate", r"$\mathit{lr} \in \{0.025,\ldots,0.2\}$"),
    ("demo boost", r"$b \in \{1.5{\times},\, 3{\times}\}$"),
]
yy = hy1 - 0.20
for label, val in rows:
    text(lx, yy, label, size=FS_SMALL, color=palette.MUTED)
    text(lx, yy - 0.135, val, size=FS_BODY)
    yy -= 0.29
text(lx, hy0 + 0.11, r"$k$ = P(a cut is clean)", size=FS_SMALL)

# ---------------------------------------------------------------------------
# 2 Each day
x = P2[0] + 0.08
panel_title(x, TITLE_Y, 2, "Each day, choose one action")

actions = [
    dict(key="practice", name="Practice", btn=(10, 285),
         cost="1 apple", skill=r"$k \leftarrow \min(1,\, k{+}\mathit{lr})$", obs="nothing"),
    dict(key="review", name="Mock review ($m$)", btn=(303, 578),
         cost=r"$m$ apples", skill="unchanged",
         obs=r"# clean of $m$" + "\n" + r"$\sim \mathrm{Bin}(m, k)$"),
    dict(key="demo", name="Ask for a demo", btn=(596, 871),
         cost="2 apples", skill=r"$k \leftarrow \min(1,\, k{+}b\,\mathit{lr})$", obs="nothing"),
    dict(key="defend", name="Defend thesis", btn=(888, 1163),
         cost="all left", skill="game ends", obs="# clean cuts\n(the score)"),
]

LAB_W = 0.50                       # row-label column
gap = 0.06
bx0 = P2[0] + 0.06 + LAB_W
bw = (P2[1] - 0.06 - bx0 - 3 * gap) / 4
btn_h = bw * 144 / 275             # keep the crop's aspect ratio
btn_y1 = TITLE_Y - 0.13
btn_y0 = btn_y1 - btn_h
ob_y1 = btn_y0 - 0.05              # option box
ob_y0 = TOP_Y0 + 0.26

row_y = {"name": ob_y1 - 0.10, "cost": ob_y1 - 0.27, "skill": ob_y1 - 0.43, "obs": ob_y1 - 0.60}
for key, lab in (("cost", "uses"), ("skill", "skill"), ("obs", "observe")):
    text(bx0 - 0.05, row_y[key], lab, size=FS_SMALL, color=palette.MUTED, ha="right", style="italic")

centers = []
for i, a in enumerate(actions):
    x0 = bx0 + i * (bw + gap)
    cx = x0 + bw / 2
    centers.append(cx)
    ax.imshow(button_crop(*a["btn"]),
              extent=(x0, x0 + bw, btn_y0, btn_y1), zorder=2, interpolation="lanczos")
    box(x0, btn_y0, bw, btn_h, edge=palette.PANEL_EDGE, lw=0.4, r=0.0, z=3)
    is_review = i == 1
    col = palette.ACTION_COLOR[a["key"]]
    box(x0, ob_y0, bw, ob_y1 - ob_y0, fill=palette.ACTION_TINT[a["key"]],
        edge=col, lw=1.3 if is_review else 0.8)
    text(cx, row_y["name"], a["name"], weight="bold", ha="center", color=col)
    ax.plot([x0 + 0.05, x0 + bw - 0.05], [row_y["name"] - 0.09] * 2, color=col, lw=0.4, zorder=4)
    text(cx, row_y["cost"], a["cost"], ha="center", size=FS_SMALL + 0.3)
    text(cx, row_y["skill"], a["skill"], ha="center", size=FS_SMALL + 0.3)
    text(cx, row_y["obs"], a["obs"], ha="center", size=FS_SMALL + 0.3, linespacing=1.0)

# review: the only informative action
text(centers[1], ob_y0 + 0.11, "the only action that\ngives information", size=6.5, va="center", linespacing=1.05, ha="center",
     style="italic", color=palette.ACTION_COLOR["review"])

# loop: practice / review / demo -> next day
loop_y = TOP_Y0 + 0.12
for cx in centers[:3]:
    ax.plot([cx, cx], [ob_y0, loop_y], color=palette.MUTED, lw=0.8, zorder=3)
ax.plot([centers[2], P2[0] + 0.07], [loop_y, loop_y], color=palette.MUTED, lw=0.8, zorder=3)
loop_x = P2[0] + 0.07
ax.plot([loop_x, loop_x], [loop_y, row_y["name"] - 0.02], color=palette.MUTED, lw=0.8, zorder=3)
arrow((loop_x, row_y["name"]), (bx0 - 0.02, row_y["name"] + 0.0), lw=0.8)
text((centers[0] + centers[1]) / 2, loop_y + 0.065, "next day",
     size=FS_SMALL, color=palette.MUTED, ha="center", style="italic")
# panel 1 -> panel 2
arrow((P1[1] + 0.005, row_y["name"]), (P2[0] - 0.005, row_y["name"]), color=palette.INK, lw=0.9)
# defend -> panel 3
dx = centers[3]
arrow((dx, ob_y0), (dx, loop_y), color=palette.ACTION_COLOR["defend"], lw=0.9, style="-")
arrow((dx, loop_y), (P3[0] - 0.005, loop_y), color=palette.ACTION_COLOR["defend"], lw=0.9)

# ---------------------------------------------------------------------------
# 3 Score
x = P3[0] + 0.08
panel_title(x, TITLE_Y, 3, "Score")
text(x, TITLE_Y - 0.17, "score = clean cuts on the\napples left at the defense", size=FS_BODY,
     va="top", linespacing=1.15)
text(x, TITLE_Y - 0.62, "expected score if you\ndefend now:", size=FS_SMALL, color=palette.MUTED,
     va="top", style="italic", linespacing=1.15)
text(x + 0.04, TITLE_Y - 0.98, r"apples left $\times\ k$", size=FS_BODY + 0.5, va="center")
ax.plot([x, P3[1] - 0.08], [TITLE_Y - 1.17] * 2, color=palette.PANEL_EDGE, lw=0.4)
text(x, TITLE_Y - 1.25, "Trade-off: practice raises $k$\nbut leaves fewer apples to\nscore with.",
     size=FS_SMALL, va="top", linespacing=1.15)

# ---------------------------------------------------------------------------
# 4 Who plays, and how moves are scored
box(0.02, BOT_Y0, W - 0.04, BOT_Y1 - BOT_Y0)
x = 0.10
yt = BOT_Y1 - 0.11
DESC_DY = 0.075                     # gap from a cell's bold name to its description
panel_title(x, yt, 4, "Who plays")
text(x, yt - DESC_DY, "same rules,\nsame seeds", size=FS_SMALL, color=palette.MUTED, style="italic",
     va="top", linespacing=1.1)
players = [
    ("Humans", palette.HUMAN, "play the browser game\n(shown above)"),
    ("LLM only", palette.LLM_OPUS, "one model call per day;\nsame rules text and\nnotebook lines"),
    ("Coding agent", palette.AGENT, "Claude Code acting\nthrough play.py;\ncan write code"),
]
cx0 = 0.98
for name, col, desc in players:
    text(cx0, yt, name, weight="bold", color=col)
    t = text(cx0, yt - DESC_DY, desc, size=FS_SMALL, va="top", linespacing=1.1)
    fig.canvas.draw()
    cx0 = t.get_window_extent().transformed(ax.transData.inverted()).x1 + 0.18
sx = cx0 - 0.06
ax.plot([sx, sx], [BOT_Y0 + 0.07, BOT_Y1 - 0.07], color=palette.PANEL_EDGE, lw=0.5)
sx += 0.10
text(sx, yt, "Bayes-optimal reference", weight="bold")
text(sx, yt - DESC_DY, "Same seeds, same apple luck (common random numbers).\n"
     "Each move is scored against a POMDP solver that sees\nonly what the player saw: expected points lost.",
     size=FS_SMALL, va="top", linespacing=1.1)

fig.savefig(f"{OUT}.pdf")
fig.savefig(f"{OUT}.png", dpi=300)
print(f"wrote {OUT}.pdf and {OUT}.png")
