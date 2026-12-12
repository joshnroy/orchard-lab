"""Draw a Blueprint board the way the game's web app does (server/static/index.html in Sam's repo).

Dark rounded board panel with rounded cells: the learner's correct guesses are emerald tiles with a
check mark, the teacher's blocks are a deeper emerald with a star, the most recent teacher block gets
the app's amber ring, a miss is a faint rose cell with a faint cross, and (teacher's view only) the
rest of the hidden target is a dashed amber cell. Coordinates are in inches, y up.
"""
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyBboxPatch

BOARD_BG = "#0b1220"
BOARD_EDGE = "#334155"
CELL_BG, CELL_EDGE = "#172133", "#2b3a52"
SOLO_BG, SOLO_EDGE = "#10b981", "#34d399"
TEACH_BG, TEACH_EDGE = "#0ea87a", "#6ee7b7"
LATEST_EDGE = "#fbbf24"
RECENT_EDGE = "#38bdf8"  # sky ring the app puts on the learner's most recent guess
TARGET_BG, AMBER = "#1e293b", "#f59e0b"
ROSE = "#f43f5e"
GLYPH_FONT = "DejaVu Sans"


def _over(color, alpha, base):
    c, b = to_rgb(color), to_rgb(base)
    return tuple(alpha * x + (1 - alpha) * y for x, y in zip(c, b))


# The app's resting miss style (8% rose fill, 34% glyph) nearly vanishes in print, so misses use its
# stronger "recent move" fill (22%) and a brighter cross.
MISS_BG = _over(ROSE, 0.22, CELL_BG)
MISS_EDGE = _over(ROSE, 0.45, CELL_BG)
MISS_GLYPH = _over("#fecdd3", 0.85, MISS_BG)
SOLO_GLYPH = _over("#ecfdf5", 0.75, SOLO_BG)
TEACH_GLYPH = _over("#ecfdf5", 0.92, TEACH_BG)


def draw(ax, x0, y0, size, n, cells, latest=None, targets=(), glyphs=True, recent=None):
    """cells: iterable of ((row, col), kind) with kind in {"hit", "teacher", "miss"}.
    latest: (row, col) of the most recent teacher block, or None. targets: cells drawn as dashed amber.
    recent: (row, col) of the learner's most recent guess (hit or miss), ringed in sky blue, or None."""
    pad = size * 0.035
    ax.add_patch(FancyBboxPatch((x0, y0), size, size, boxstyle=f"round,pad=0,rounding_size={size * 0.04}",
                                fc=BOARD_BG, ec=BOARD_EDGE, lw=0.5, zorder=1))
    pitch = (size - 2 * pad) / n
    cs = pitch * 0.86
    rad = cs * 0.17
    fs = pitch * 72 * 0.55  # glyph size in points
    kinds = dict(cells)
    tset = set(targets)

    def tile(r, c, fc, ec, lw=0.25, ls="-", z=2):
        x = x0 + pad + c * pitch + (pitch - cs) / 2
        y = y0 + size - pad - (r + 1) * pitch + (pitch - cs) / 2
        ax.add_patch(FancyBboxPatch((x, y), cs, cs, boxstyle=f"round,pad=0,rounding_size={rad}",
                                    fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
        return x + cs / 2, y + cs / 2

    for r in range(n):
        for c in range(n):
            k = kinds.get((r, c))
            if k is None and (r, c) in tset:
                tile(r, c, TARGET_BG, AMBER, lw=0.45, ls=(0, (1.6, 1.0)))
            elif k is None:
                tile(r, c, CELL_BG, CELL_EDGE)
            elif k == "miss":
                rec = (r, c) == recent
                cx, cy = tile(r, c, MISS_BG, RECENT_EDGE if rec else MISS_EDGE, lw=0.9 if rec else 0.25,
                              z=4 if rec else 2)
                if glyphs:
                    ax.text(cx, cy, "✕", ha="center", va="center", fontsize=fs * 0.8, color=MISS_GLYPH,
                            fontfamily=GLYPH_FONT, zorder=5)
            elif k == "hit":
                rec = (r, c) == recent
                cx, cy = tile(r, c, SOLO_BG, RECENT_EDGE if rec else SOLO_EDGE, lw=0.9 if rec else 0.25,
                              z=4 if rec else 2)
                if glyphs:
                    ax.text(cx, cy, "✓", ha="center", va="center", fontsize=fs, color="#ffffff" if rec else SOLO_GLYPH,
                            fontfamily=GLYPH_FONT, fontweight="bold", zorder=5)
            else:  # teacher
                is_latest = (r, c) == latest
                cx, cy = tile(r, c, SOLO_BG if is_latest else TEACH_BG,
                              LATEST_EDGE if is_latest else TEACH_EDGE, lw=0.9 if is_latest else 0.25,
                              z=4 if is_latest else 2)
                if glyphs:
                    ax.text(cx, cy, "★", ha="center", va="center", fontsize=fs,
                            color="#fef3c7" if is_latest else TEACH_GLYPH, fontfamily=GLYPH_FONT, zorder=5)
