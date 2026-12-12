"""Blueprint rollout (COS 597B paper): one real human -> human game, shown as the board after
selected moves.

A human teacher and a human learner: the same game as Figure 1's boards (Kartik teaches Abhay,
Dec 11, round 3: the House board). Each panel is the board after that move as the teacher sees it in the
web app (blueprint_board.py): dashed amber cells are the rest of the hidden target. The score so far
is underneath.
Output: figures/fig_blueprint_rollout.pdf and .png.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import blueprint_board as bb
import blueprint_data as bd
import palette as P

HERE = os.path.dirname(os.path.abspath(__file__))
P.setup()
A = P.BLUEPRINT_ACTION
GAME, ROUND = "game_Kartik_vs_Abhay_SHC0P.jsonl", 3
SNAPS = [1, 2, 5, 9, 23, 50]  # board shown after these moves

# ---------- load the round ----------
L = [json.loads(x) for x in open(os.path.join(bd.RES, GAME))]
st = next(x for x in L if x["event"] == "trial_start" and x["trial_index"] == ROUND)
n = st["grid_size"]
raw = st["target_cells"]
target = {tuple(c) for c in (json.loads(raw) if isinstance(raw, str) else raw)}

moves = []  # one entry per placed block
for x in L:
    if x["event"] != "move" or x["trial_index"] != ROUND or x["move"]["action_type"] == "ask_help":
        continue
    m = x["move"]
    kind = "teacher" if m["actor"] == "teacher" else ("hit" if m["is_hit"] else "miss")
    moves.append(dict(kind=kind, cell=tuple(m["cell"]), score=x["score"]))
assert all((mv["cell"] in target) == (mv["kind"] != "miss") for mv in moves)


def title(k):
    what = {"teacher": "ask", "miss": "miss", "hit": "hit"}[moves[k - 1]["kind"]]
    return f"Move {k}: {what}" + (" (done)" if k == len(moves) else "")


W, H = P.FULL_W, 1.42
bw, x_start, x_end, by = 0.98, 0.06, 6.94, 0.22
gap = (x_end - x_start - len(SNAPS) * bw) / (len(SNAPS) - 1)
fig = plt.figure(figsize=(W, H))
for i, k in enumerate(SNAPS):
    x0 = x_start + i * (bw + gap)
    ax = fig.add_axes([x0 / W, by / H, bw / W, bw / H])
    ax.set_xlim(0, bw); ax.set_ylim(0, bw); ax.axis("off")
    placed = [(mv["cell"], mv["kind"]) for mv in moves[:k]]
    this = moves[k - 1]  # ring only the block placed on this move: amber for a hint, sky for a guess
    bb.draw(ax, 0, 0, bw, n, placed, targets=target - {c for c, _ in placed},
            latest=this["cell"] if this["kind"] == "teacher" else None,
            recent=this["cell"] if this["kind"] != "teacher" else None)
    fig.text((x0 + bw / 2) / W, (by + bw + 0.06) / H, title(k), ha="center", va="bottom",
             fontsize=7, color=P.INK, fontweight="bold")
    fig.text((x0 + bw / 2) / W, (by - 0.05) / H, f"score {moves[k-1]['score']:.0f}",
             ha="center", va="top", fontsize=6.5, color=P.MUTED)

for ext in ("pdf", "png"):
    fig.savefig(os.path.join(HERE, f"fig_blueprint_rollout.{ext}"), dpi=300, bbox_inches=None)
print(f"wrote fig_blueprint_rollout.pdf/.png: {len(moves)} moves, final {moves[-1]['score']:.0f}")
