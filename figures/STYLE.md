# Figure style for the CogSci paper

Every figure script imports `figures/palette.py` and calls `palette.setup()`. Never hard-code a hex value in a plot script. Output goes to `figures/<name>.pdf` (for LaTeX) and `figures/<name>.png` (dpi 300, to check by eye). Each figure is written by `figures/<name>.py`, which reads saved results and never re-runs games.

The paper uses the CogSci two-column template (Times, 10 pt). A column is 3.33 in wide and the full text width is 7.0 in (`palette.COL_W`, `palette.FULL_W`). Text in figures should be 7–9 pt at the final printed size, so build the figure at its final size and don't rescale it in LaTeX.

## Encoding
- **Colour means player (method) and nothing else.** Human, LLM only, coding agent. A model varied within "LLM only" (Opus 5.5 vs Fable 5.2) is a shade of the same blue; the model goes in the legend.
- Figures are in colour. In diagrams of the game, the four actions use the game's own button colours (`ACTION_COLOR`, `ACTION_TINT`, `GAME_*` in `palette.py`) so they match the screenshot. Those colours are for the game's actions only and never stand for a player in a plot.
- **Line style shows a condition**: solid when available, dashed `(0, (4, 2))` when not.
- **Reference arms (Bayes-optimal, full information) are grey `#7F7F7F`, dotted, and flat horizontal lines.** Never draw them as a curve.
- **Mark a crashed or failed run with an `✕`** in its player's colour.

## Spread, not just means
- Plot per-game results (faint), then the mean on top (bold). A mean over a bimodal population describes none of its games.
- **Paired designs** (players sharing seeds): show the pairing, for example per-seed means joined across players. Report a paired test where one applies.
- **Don't claim an effect without a p-value.** If no test applies (e.g. n = 1 human per seed), show the raw numbers and say that no inference is supported.

## Labels and counts
- Report counts as `x/y`, never a bare percentage. `27/30 (90%)` is fine; `90%` alone is not.
- Axis labels are the bare quantity (`expected score`). The denominator goes in the panel title (`apples (of 20)`), not the axis label.
- Legend entries carry the exact n, such as `LLM only, Opus 5.5, n=30`.
- Write "null result" in full.

## Check before sharing
Open the rendered PNG yourself and look at it. Check for clipped labels, overlapping legends, wrong colours and empty panels.
