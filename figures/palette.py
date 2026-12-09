"""Shared figure style for the CogSci paper. Every plot script imports from here.

Colour means player (method) and nothing else. A model varied within the
"LLM only" method is a shade of that method's colour; the shade's value is in
the legend. Reference arms (Bayes-optimal, full information) are grey, dotted,
and flat.
"""
import matplotlib as mpl

# --- players (methods) -------------------------------------------------------
HUMAN = "#D55E00"
LLM_OPUS = "#1F5FA6"     # LLM only, Opus 5.5 (dark shade)
LLM_FABLE = "#7DB4E6"    # LLM only, Fable 5.2 high effort (light shade)
AGENT = "#009E73"        # coding agent (Opus 5.5)
REFERENCE = "#7F7F7F"    # Bayes-optimal / full-information reference arms

PLAYER_COLOR = {
    "Human": HUMAN,
    "LLM only": LLM_OPUS,
    "LLM only (claude-fable-5-2, effort high)": LLM_FABLE,
    "Coding agent": AGENT,
}
PLAYER_LABEL = {
    "Human": "Human",
    "LLM only": "LLM only, Opus 5.5",
    "LLM only (claude-fable-5-2, effort high)": "LLM only, Fable 5.2",
    "Coding agent": "Coding agent, Opus 5.5",
}
PLAYER_ORDER = ["LLM only (claude-fable-5-2, effort high)", "LLM only", "Coding agent", "Human"]

# --- line styles ---------------------------------------------------------------
REF_STYLE = dict(color=REFERENCE, linestyle=":", linewidth=1.4)
DASHED = (0, (4, 2))

# --- neutral ink for diagrams (never a player colour) ---------------------------
INK = "#222222"
MUTED = "#666666"
PANEL_EDGE = "#9A9A9A"
PANEL_FILL = "#F7F7F7"
HIDDEN_FILL = "#E6E6E6"   # hidden quantities (like shaded nodes in a graphical model)

# CogSci column width is 3.33 in; full text width is 7.0 in.
COL_W = 3.33
FULL_W = 7.0


def setup():
    mpl.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Nimbus Roman", "Times New Roman", "Times", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "legend.fontsize": 7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.7,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
        "figure.dpi": 150,
    })
