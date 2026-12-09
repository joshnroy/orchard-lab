"""Main results figure: figures/fig_results.pdf and .png.

(a) expected score per game, (b) expected points lost against the Bayes-optimal
policy, (c) apples spent on reviews, for each player. Faint dots are games, the
bold point and bar are the mean and its 95% CI (t-based), and the small open
markers joined by thin grey lines are per-seed means (the three LLM players
played the same three seeds, so the lines show the pairing by seed). Humans
played once per seed, so they are shown as single games with no mean or
inference.

Statistics (printed to stdout): Welch's two-sample t-test (unequal variances)
on per-game loss for Fable 5.2 vs Opus 5.5 (both LLM only) and for Opus 5.5
LLM only vs the Opus 5.5 coding agent. As a seed-stratified check, the script
also prints the difference per seed (Welch per seed) and an OLS regression
loss ~ player + seed fixed effects fitted on the two players' games.

Reads analysis/games.csv and data/*.json via make_table.load_games(); never
re-runs games.

Run: python3 figures/fig_results.py
"""
import os

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from scipy import stats

import palette
from make_table import (BAYES, FULL_INFO_EXPECTED, LLM_PLAYERS, SEED_HUMAN, SEEDS,
                        col, human_game, load_games, mean_ci95)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fig_results")

FABLE, OPUS, AGENT = LLM_PLAYERS
SEED_MARKER = {381892: "o", 513651: "s", 220085: "^"}
TICK = {
    FABLE: "Fable 5.2\nLLM only",
    OPUS: "Opus 5.5\nLLM only",
    AGENT: "Opus 5.5\nagent",
    "Human": "Human",
}

# horizontal layout inside each player's column
X_DOTS = -0.17     # faint per-game dots (jittered)
X_SEED = 0.0       # per-seed means, joined across players
X_MEAN = 0.20      # bold overall mean +/- 95% CI


# --- statistics -----------------------------------------------------------------
def welch(a, b):
    t, p = stats.ttest_ind(a, b, equal_var=False)
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    return t, df, p


def ols_seed_fe(games, p_ref, p_other, key="loss"):
    """OLS of `key` on an indicator for p_other plus seed fixed effects, using only
    the games of the two players. Returns (coef, se, t, df, p) for the indicator."""
    rows = [g for g in games if g["player"] in (p_ref, p_other)]
    y = np.array([g[key] for g in rows])
    X = [np.ones(len(rows)), np.array([g["player"] == p_other for g in rows], float)]
    for s in SEEDS[1:]:
        X.append(np.array([g["seed"] == s for g in rows], float))
    X = np.column_stack(X)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    df = len(y) - X.shape[1]
    sigma2 = resid @ resid / df
    cov = sigma2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(cov[1, 1])
    t = beta[1] / se
    p = 2 * stats.t.sf(abs(t), df)
    return beta[1], se, t, df, p


def report_tests(games):
    results = {}
    print("Tests on per-game loss (expected points lost vs the Bayes-optimal policy)")
    print("Welch's two-sample t-test, unequal variances, two-sided.\n")
    for a, b in [(FABLE, OPUS), (OPUS, AGENT)]:
        xa, xb = col(games, a, "loss"), col(games, b, "loss")
        t, df, p = welch(xa, xb)
        results[(a, b)] = p
        la, lb = palette.PLAYER_LABEL[a], palette.PLAYER_LABEL[b]
        print(f"{la} (n={len(xa)}, mean {xa.mean():.2f}) vs {lb} (n={len(xb)}, mean {xb.mean():.2f})")
        print(f"  Welch: diff {xa.mean() - xb.mean():+.2f}, t({df:.1f}) = {t:.2f}, p = {p:.2g}")
        print("  seed-stratified check:")
        for s in SEEDS:
            sa, sb = col(games, a, "loss", s), col(games, b, "loss", s)
            ts, dfs, ps = welch(sa, sb)
            print(f"    seed {s} ({SEED_HUMAN[s]}): n={len(sa)} vs {len(sb)}, "
                  f"means {sa.mean():.2f} vs {sb.mean():.2f}, diff {sa.mean() - sb.mean():+.2f}, "
                  f"Welch t({dfs:.1f}) = {ts:.2f}, p = {ps:.2g}")
        coef, se, tt, dff, pp = ols_seed_fe(games, a, b)
        print(f"    OLS loss ~ player + seed FE: effect of {lb} vs {la} = {coef:+.2f} "
              f"(SE {se:.2f}), t({dff}) = {tt:.2f}, p = {pp:.2g}\n")
    print("Humans: n=3 (one game per seed), so no inference is supported; "
          "their games are shown as raw points only.")
    return results


def p_text(p):
    if p < 0.001:
        return r"$p < 0.001$"
    return rf"$p = {p:.2g}$"


# --- drawing --------------------------------------------------------------------
def draw_panel(ax, games, key, rng):
    xs = {p: i for i, p in enumerate(palette.PLAYER_ORDER)}
    # per-seed means joined across the three LLM players (pairing by seed)
    for s in SEEDS:
        ys = [col(games, p, key, s).mean() for p in LLM_PLAYERS]
        ax.plot([xs[p] + X_SEED for p in LLM_PLAYERS], ys, color=palette.MUTED,
                lw=0.6, alpha=0.7, zorder=2)
    for p in LLM_PLAYERS:
        c = palette.PLAYER_COLOR[p]
        x0 = xs[p]
        y = col(games, p, key)
        jit = rng.uniform(-0.07, 0.07, len(y))
        ax.scatter(x0 + X_DOTS + jit, y, s=7, color=c, alpha=0.35, lw=0, zorder=1)
        for s in SEEDS:
            ax.scatter(x0 + X_SEED, col(games, p, key, s).mean(), s=14,
                       marker=SEED_MARKER[s], facecolor="white", edgecolor=c,
                       lw=0.9, zorder=3)
        m, h = mean_ci95(y)
        ax.errorbar(x0 + X_MEAN, m, yerr=h, fmt="o", color=c, ms=4.5, lw=1.6,
                    capsize=0, zorder=4)
    # humans: one game per seed, no mean
    for s in SEEDS:
        g = human_game(games, s)
        ax.scatter(xs["Human"], g[key], s=20, marker=SEED_MARKER[s],
                   color=palette.HUMAN, lw=0, zorder=4)
    ax.set_xticks(range(len(palette.PLAYER_ORDER)))
    ax.set_xticklabels([TICK[p] for p in palette.PLAYER_ORDER])
    ax.set_xlim(-0.55, len(palette.PLAYER_ORDER) - 0.45)
    ax.tick_params(axis="x", length=0, pad=3)


def ref_line(ax, y, label, va="bottom", ha="right"):
    ax.axhline(y, zorder=0, **palette.REF_STYLE)
    off = 2 if va == "bottom" else -2
    xa, dx = (1.0, -1) if ha == "right" else (0.0, 2)
    ax.annotate(label, (xa, y), xycoords=("axes fraction", "data"),
                xytext=(dx, off), textcoords="offset points", ha=ha, va=va,
                fontsize=6.5, color=palette.REFERENCE)


def bracket(ax, x1, x2, y, text, h):
    ax.plot([x1, x1, x2, x2], [y - h, y, y, y - h], color=palette.INK, lw=0.6)
    ax.text((x1 + x2) / 2, y + h * 0.3, text, ha="center", va="bottom", fontsize=6.5,
            color=palette.INK)


def main():
    palette.setup()
    games = load_games()
    pvals = report_tests(games)
    rng = np.random.default_rng(0)

    fig, axes = plt.subplots(1, 3, figsize=(palette.FULL_W, 1.95))
    ax_a, ax_b, ax_c = axes
    xs = {p: i for i, p in enumerate(palette.PLAYER_ORDER)}

    # (a) expected score
    draw_panel(ax_a, games, "expected", rng)
    ref_line(ax_a, FULL_INFO_EXPECTED, f"full information {FULL_INFO_EXPECTED:.1f}", va="top")
    ref_line(ax_a, BAYES["expected"], f"Bayes-optimal {BAYES['expected']:.2f}")
    ax_a.set_ylim(0, 11.6)
    ax_a.set_ylabel("expected score")
    ax_a.set_title("(a) expected score", loc="left")

    # (b) loss vs Bayes-optimal, with Welch p-values
    draw_panel(ax_b, games, "loss", rng)
    ref_line(ax_b, BAYES["loss"], "Bayes-optimal 0", va="top", ha="left")
    ymax = max(g["loss"] for g in games)
    h = 0.25
    bracket(ax_b, xs[FABLE] + X_MEAN, xs[OPUS] + X_MEAN, ymax + 0.6,
            p_text(pvals[(FABLE, OPUS)]), h)
    bracket(ax_b, xs[OPUS] + X_MEAN, xs[AGENT] + X_MEAN, ymax + 1.6,
            p_text(pvals[(OPUS, AGENT)]), h)
    ax_b.set_ylim(-0.95, ymax + 2.6)
    ax_b.set_ylabel("expected points lost")
    ax_b.set_title("(b) loss vs Bayes-optimal", loc="left")

    # (c) apples spent on reviews, with day-1 review counts
    draw_panel(ax_c, games, "apples_review", rng)
    ref_line(ax_c, BAYES["apples_review"], "Bayes-optimal 0", va="top", ha="left")
    ymax_c = max(g["apples_review"] for g in games)
    ax_c.set_ylim(-1.45, ymax_c + 2.8)
    for p in palette.PLAYER_ORDER:
        d = col(games, p, "day1")
        ax_c.text(xs[p], ymax_c + 1.4, f"{int(d.sum())}/{len(d)}", ha="center",
                  va="bottom", fontsize=6.5, color=palette.PLAYER_COLOR[p])
    ax_c.text(-0.5, ymax_c + 2.3, "reviewed on day 1:", ha="left", va="bottom",
              fontsize=6.5, color=palette.MUTED)
    ax_c.set_yticks(range(0, int(ymax_c) + 1, 2))
    ax_c.set_ylabel("apples")
    ax_c.set_title("(c) apples spent on reviews (of 20)", loc="left")

    # legend: players with n, then seeds and encodings
    handles = []
    for p in palette.PLAYER_ORDER:
        n = len(col(games, p, "loss"))
        lab = palette.PLAYER_LABEL[p] + f", n={n}"
        if p == "Human":
            lab += " (1 per seed, no inference)"
        handles.append(Line2D([], [], marker="o", ls="none", color=palette.PLAYER_COLOR[p],
                              ms=4.5, label=lab))
    for s in SEEDS:
        handles.append(Line2D([], [], marker=SEED_MARKER[s], ls="-", lw=0.6,
                              color=palette.MUTED, mfc="white", ms=4,
                              label=f"seed mean, {SEED_HUMAN[s]}'s seed"))
    handles.append(Line2D([], [], marker="o", ls="-", lw=1.6, color=palette.MUTED, ms=4.5,
                          label="mean ± 95% CI"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.0),
               ncol=4, frameon=False, handletextpad=0.4, columnspacing=1.2,
               borderaxespad=0.1)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(OUT + ".pdf")
    fig.savefig(OUT + ".png", dpi=300)
    print(f"\nwrote {OUT}.pdf and {OUT}.png")


if __name__ == "__main__":
    main()
