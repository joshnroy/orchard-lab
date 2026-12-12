"""Load the Dec 11 Blueprint results (human-human games and AI pairs on the same boards).

Reads the committed logs in Sam's repo (cos597b-pedagogical-assistance/results/2026-12-11).
Set BLUEPRINT_REPO to point elsewhere. Never re-runs games.

Board set: the 12 rounds played by Abhay/Kartik and Minseo/Robin (both directions, 3 rounds
each). Games with David, Antonio or Sam are excluded, as in the results README (Antonio's
rounds were flagged as low effort; Sam is an author).
Score = 300 - 5*asks - 10*misses. Always ask scores 300 - 5*N on a board with N cells.
"""
import json
import os

REPO = os.environ.get(
    "BLUEPRINT_REPO",
    os.path.expanduser("~/Documents/repos/research/cos597b-pedagogical-assistance"))
RES = os.path.join(REPO, "results", "2026-12-11")

GAMES = [  # (teacher, learner, room code, short tag)
    ("Abhay", "Kartik", "VI2GJ", "AK"),
    ("Kartik", "Abhay", "SHC0P", "KA"),
    ("Minseo", "Robin", "SBRXP", "MR"),
    ("Robin", "Minseo", "W5QNS", "RM"),
]
ROUNDS = (1, 2, 3)

# method key -> (label for figures/tables, file pattern under selfplay/ or None for humans)
METHODS = {
    "always_ask": ("Always ask", "always_ask/always_ask__{g}_round{r}.jsonl"),
    "human": ("Human → human", None),
    "opus": ("Opus → Opus", "claude_opus-5-5_high__{g}_round{r}.jsonl"),
    "fable": ("Fable → Fable", "claude_fable-5-2_high__{g}_round{r}.jsonl"),
    "opus_astra": ("Opus → Astra", "opus_astra/opus-5-5_high__to__gpt-6-astra_high__{g}_round{r}.jsonl"),
    "astra_opus": ("Astra → Opus", "opus_astra/gpt-6-astra_high__to__opus-5-5_high__{g}_round{r}.jsonl"),
}
ORDER = ["human", "opus", "fable", "opus_astra", "astra_opus"]


def _summarise(events, trial_index=None):
    def mine(x):
        return trial_index is None or x.get("trial_index") == trial_index
    start = next(x for x in events if x["event"] == "trial_start" and mine(x))
    end = next(x for x in events if x["event"] == "trial_end" and mine(x))
    moves = [x["move"] for x in events if x["event"] == "move" and mine(x)]
    guesses = [m for m in moves if m["actor"] == "learner" and m["action_type"] == "solo_place"]
    hits = sum(bool(m["is_hit"]) for m in guesses)
    n = len(start["target_cells"])
    return dict(
        n_cells=n,
        score=float(end.get("score", end.get("final_score"))),
        asks=int(end["num_asks"]),
        misses=int(end["num_errors"]),
        hits=hits,
        guesses=len(guesses),
        finished=bool(end.get("succeeded")),
        always_ask=300.0 - 5 * n,
    )


def load():
    """Return a list of dicts, one per (method, board)."""
    rows = []
    for t, l, code, tag in GAMES:
        g = f"{t}_vs_{l}_{code}"
        human = [json.loads(x) for x in open(os.path.join(RES, f"game_{g}.jsonl"))]
        for r in ROUNDS:
            board = f"{tag}{r}"
            for key, (label, pat) in METHODS.items():
                if pat is None:
                    rec = _summarise(human, trial_index=r)
                else:
                    path = os.path.join(RES, "selfplay", pat.format(g=g, r=r))
                    rec = _summarise([json.loads(x) for x in open(path)])
                rec.update(method=key, label=label, board=board, teacher=t, learner=l, round=r)
                rows.append(rec)
    # sanity: every method saw the same board size
    for b in {x["board"] for x in rows}:
        assert len({x["n_cells"] for x in rows if x["board"] == b}) == 1, b
    return rows
