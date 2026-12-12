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

# --- Blueprint (COS 597B) methods ------------------------------------------------
# Human and Claude self-play reuse the colours above. The mixed Claude/GPT pairs are
# shades of purple: dark when Opus teaches, light when Astra teaches.
MIXED_OPUS_ASTRA = "#5B3A9B"   # Opus 5.5 teacher -> GPT-6-Astra learner
MIXED_ASTRA_OPUS = "#9B7FD4"   # GPT-6-Astra teacher -> Opus 5.5 learner
BLUEPRINT_COLOR = {
    "human": HUMAN,
    "opus": LLM_OPUS,
    "fable": "#5B9BD5",   # a more saturated light blue than LLM_FABLE (validator chroma floor)
    "opus_astra": MIXED_OPUS_ASTRA,
    "astra_opus": MIXED_ASTRA_OPUS,
    "always_ask": REFERENCE,
}

# Blueprint game actions (the game's own button colours; also used in fig_blueprint_game_flow.py)
BLUEPRINT_ACTION = {
    "teacher": "#6366f1",   # indigo: Ask Teacher button / teacher-placed block
    "hit": "#10b981",       # emerald: correct guess
    "miss": "#f43f5e",      # rose: wrong guess
    "ask": "#f59e0b",       # amber: ask cost
}

# --- line styles ---------------------------------------------------------------
REF_STYLE = dict(color=REFERENCE, linestyle=":", linewidth=1.4)
DASHED = (0, (4, 2))

# --- neutral ink for diagrams (never a player colour) ---------------------------
INK = "#222222"
MUTED = "#666666"
PANEL_EDGE = "#9A9A9A"
PANEL_FILL = "#F7F7F7"
HIDDEN_FILL = "#E6E6E6"   # hidden quantities (like shaded nodes in a graphical model)

# --- game colours, for diagrams of the game only --------------------------------
# The game's own button colours (index.html). Used to colour the four actions in
# the flowchart so it matches the screenshot; never used for players in plots.
ACTION_COLOR = {
    "practice": "#8B5A2B",   # wood
    "review": "#3A6EA8",
    "demo": "#7A55A8",
    "defend": "#B03A26",
}
ACTION_TINT = {              # light fills behind each action's box
    "practice": "#F3E6D6",
    "review": "#E3ECF6",
    "demo": "#EEE7F6",
    "defend": "#F7E3DF",
}
GAME_PAPER = "#FBEFCB"       # the game's notebook paper, for the hidden-settings box
GAME_WOOD = "#8B5A2B"
GAME_GRASS = "#3F8F4A"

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
