"""Figure 1 (teaser): the game, and how each player spends its apples.

Left: a screenshot of Orchard Lab after the Bayes-optimal opening (practice x3, demo).
Middle: each game's path through (apples left, hidden skill). Practice and demo
move up and left; a mock review moves straight left (it uses apples but doesn't
change skill). Contours are the expected score of defending at that point
(apples x skill). Right: the action sequences of the same games.

Games are real games on Kartik's seed (381892). For each player we draw the game
whose loss is closest to that player's median loss on this seed, so the path is
typical rather than cherry-picked. Reads analysis/games.csv and data/*.json.

  python3 figures/fig_teaser.py
"""
import csv
import json
import statistics as st
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.image import imread

import palette as P

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
SEED = "381892"
N, K0, LR, BOOST = 20, 0.1, 0.1, 1.5


def path_of(actions):
    """(apples, k) after each action, starting at (N, K0), plus the defend point."""
    A, k = N, K0
    pts = [(A, k)]
    for act, m in actions:
        if act == "practice":
            A, k = A - 1, min(1, k + LR)
        elif act == "demo":
            A, k = A - 2, min(1, k + BOOST * LR)
        elif act == "review":
            A = A - m
        pts.append((A, k))
    return pts


def actions_of(file):
    d = json.load(open(ROOT / "data" / file))
    return [(s["action"], s["m"]) for s in d["rounds"][0]["steps"] if s["action"] != "defend"]


def typical_game(rows, player):
    g = [r for r in rows if r["player"] == player and r["seed"] == SEED]
    med = st.median(float(r["loss"]) for r in g)
    return min(g, key=lambda r: abs(float(r["loss"]) - med)), len(g)


def seq_text(actions):
    out, prev, cnt = [], None, 0
    names = {"practice": "P", "demo": "D"}
    for act, m in actions + [(None, 0)]:
        tok = f"R{m}" if act == "review" else names.get(act)
        if tok == prev and act == "practice":
            cnt += 1
            continue
        if prev is not None:
            out.append(prev + (f"×{cnt}" if cnt > 1 else ""))
        prev, cnt = tok, 1
    return ", ".join(out)


def main():
    P.setup()
    rows = list(csv.DictReader(open(ROOT / "analysis" / "games.csv")))
    games = []  # (label, color, style, actions, expected, loss)
    opt = [("practice", 1)] * 3 + [("demo", 2)]
    games.append(("Bayes-optimal", P.REFERENCE, ":", opt, 8.25, 0.0))
    for player in ["LLM only (claude-fable-5-2, effort high)", "LLM only", "Coding agent"]:
        r, n = typical_game(rows, player)
        games.append((P.PLAYER_LABEL[player], P.PLAYER_COLOR[player], "-", actions_of(r["file"]),
                      float(r["expected"]), float(r["loss"])))
    hr = next(r for r in rows if r["player"] == "Human" and r["seed"] == SEED)
    games.append(("Human (Kartik)", P.HUMAN, "-", actions_of(hr["file"]), float(hr["expected"]), float(hr["loss"])))

    fig = plt.figure(figsize=(P.FULL_W, 2.45))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.1, 0.78], wspace=0.3,
                          left=0.0, right=1.0, bottom=0.16, top=0.9)

    # --- (a) screenshot -------------------------------------------------------
    ax = fig.add_subplot(gs[0])
    ax.imshow(imread(OUT / "assets" / "game_screenshot.png"), interpolation="lanczos")
    ax.set_axis_off()
    ax.set_title("The game", loc="left", fontweight="bold")

    # --- (b) paths -------------------------------------------------------------
    ax = fig.add_subplot(gs[1])
    A, K = np.meshgrid(np.linspace(0, 21, 200), np.linspace(0, 1.05, 200))
    levels = [4, 6, 8, 10]
    cs = ax.contour(A, K, A * K, levels=levels, colors=P.PANEL_EDGE, linewidths=0.5, zorder=1)
    for lv in levels:  # label each contour where it leaves the top of the axes (k = 1)
        ax.text(lv, 1.01, f"{lv}", ha="center", va="bottom", fontsize=6, color=P.MUTED)
    offsets = np.linspace(-0.012, 0.012, len(games))  # small vertical offsets so shared segments stay visible
    for (label, c, ls, acts, exp, loss), off in zip(games, offsets):
        pts = np.array(path_of(acts)) + [0, off]
        lw = 1.6 if ls == ":" else 1.4
        ax.plot(pts[:, 0], pts[:, 1], color=c, linestyle=ls, linewidth=lw, zorder=3)
        ax.plot(pts[1:, 0], pts[1:, 1], "o", color=c, markersize=2.2, zorder=3)
        ax.plot(*pts[-1], marker="*", color=c, markersize=8, markeredgecolor="white",
                markeredgewidth=0.5, zorder=4)
    ax.plot(N, K0, "o", color=P.INK, markersize=3.5, zorder=5)
    ax.annotate("start", (N, K0), xytext=(-2, 7), textcoords="offset points", ha="right", fontsize=6.5,
                color=P.INK)
    ax.annotate("review: uses apples,\nskill unchanged", xy=(18.5, 0.095), xytext=(15.6, 0.02),
                fontsize=6.2, color=P.MUTED, ha="left", va="bottom",
                arrowprops=dict(arrowstyle="-", color=P.MUTED, linewidth=0.5))
    ax.set_xlim(21, 3.5)
    ax.set_xticks([20, 15, 10, 5])
    ax.set_ylim(0, 1.0)
    ax.set_xlabel("apples left")
    ax.set_ylabel("hidden skill $k$")
    ax.set_title("Paths to the defense ($\\bigstar$)", loc="left", fontweight="bold", pad=9)
    ax.text(0.98, 0.03, "grey contours: expected\nscore of defending =\napples left \u00d7 $k$",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=6.2, color=P.MUTED)

    # --- (c) sequences ---------------------------------------------------------
    ax = fig.add_subplot(gs[2])
    ax.set_axis_off()
    ax.set_title("Moves (Kartik's seed)", loc="left", fontweight="bold")
    y = 0.95
    for label, c, ls, acts, exp, loss in games:
        ax.plot([0.0, 0.1], [y, y], color=c, linestyle=ls, linewidth=1.8,
                transform=ax.transAxes, clip_on=False)
        ax.text(0.13, y, label, transform=ax.transAxes, fontsize=7, fontweight="bold", color=P.INK,
                va="center")
        defended = path_of(acts)[-1][0]
        ax.text(0.13, y - 0.075, f"{seq_text(acts)}, defend {defended}", transform=ax.transAxes,
                fontsize=6.5, color=P.INK, va="center")
        ax.text(0.13, y - 0.145, f"expected {exp:.2f}, loss {loss:.2f}", transform=ax.transAxes,
                fontsize=6.3, color=P.MUTED, va="center")
        y -= 0.215
    ax.text(0.0, -0.13, "P practice, D demo, R$m$ review $m$ apples", transform=ax.transAxes,
            fontsize=6.2, color=P.MUTED)

    fig.savefig(OUT / "fig_teaser.pdf")
    fig.savefig(OUT / "fig_teaser.png", dpi=300)
    for g in games:
        print(g[0], seq_text(g[3]), g[4], g[5])


if __name__ == "__main__":
    main()
