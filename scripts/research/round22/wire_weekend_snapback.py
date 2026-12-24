"""The past of Weekend Snapback, late entry (config/round22/weekend_snapback_late.json) and the hours of Weekend Snapback, new exits.

The 200 results of every break from February to 21 December 2026 are worked out by the live module's own code from round 19's hourly bars and
compared with the reviewer's rebuild (`review_wildcard/`, daily beta, an hour before a listing counts as zero volume). Later breaks are added
by the account itself. Run from the project folder: `.venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_weekend_snapback.py`
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parents[2] / "src"), str(HERE / "review_wildcard")]

import c1_snapback as c1
import c2_late as c2
import c6_gaps as c6
import numpy as np
import pandas as pd

from lemma.forwardtest import weekend_snapback_late as late

# the reviewer's last version of the rule: c7_more.py builds it the same way
src = (HERE / "review_wildcard/c2_late.py").read_text(encoding="utf-8")
new = src.replace("(BO[i]/BO[ir]-1)/mo > .2", "(BO[i]/BO[ir]-1)/z > .2")
assert new != src
c2.beta = c6.beta21
exec(compile(new[new.index("def run("):new.index("GRID =")], "run", "exec"), c2.__dict__)  # noqa: S102 - the reviewer's own file
grid = c2.grid(full=True)
assert list(grid.columns) == late.GRID

first = int(c2.ix[0].timestamp() // 3600)
table = {}
for date, ref, day in late.breaks("2026-02-10", first + len(c2.ix) - 1):
    if day + max(late.OUTS) - first >= len(c2.ix):
        continue
    r, d = ref - first, day - first
    usd = np.nansum(c2.Q[max(0, r - late.VOLUME):r], 0) / 14
    busy = np.where(np.isfinite(c2.O[r]) & (usd > late.MIN_USD))[0]
    at = [i for i in range(r - late.BETA, r + 1, 24) if i >= 0]
    base = {c2.eq[j]: (c2.O[r, j], late.beta(c2.O[at, j], c2.BO[at])) for j in busy} | {late.BTC: (c2.BO[r], 1.0)}
    span = range(r, d + max(late.OUTS) + 1)
    bars = {c2.eq[j]: {i + first: (c2.O[i, j], 0.0) for i in span if np.isfinite(c2.O[i, j])} for j in busy}
    bars[late.BTC] = {i + first: (c2.BO[i], 0.0) for i in span}
    paid = {c2.eq[j]: [(i + first, c2.F[i, j]) for i in span if c2.F[i, j]] for j in busy}
    table[date] = [round(float(x), 8) for x in late.results(base, bars, paid, day)]

mine = pd.DataFrame(table).T.set_index(pd.DatetimeIndex(list(table)))
mine.columns = grid.columns
assert list(mine.index) == list(grid.index)
print(f"{len(mine)} breaks, 200 settings: largest difference to the reviewer {float((mine - grid).abs().to_numpy().max()):.1e}")
rolling = pd.Series({d: mine.iloc[i, late.choose({k: table[k] for k in list(table)[:i]})].mean() for i, d in enumerate(mine.index) if i >= 6})
print("rolling, five best of the past:", c1.stat(rolling))
print("for the next break:", [late.GRID[i] for i in late.choose(table)])
weeks = c1.weekly(c1.entries(), c1.CAND)
print("new exits, for the next weekend (hours after Saturday 00:00 UTC):", sorted((weeks.mean() / weeks.std()).nlargest(3).index))
late.CONFIG.parent.mkdir(parents=True, exist_ok=True)
late.CONFIG.write_text(json.dumps({
    "about": "What each of the 200 settings of weekend_snapback_late.GRID, in that order, made on each break of the US market, after 0.20% a side and funding. "
             "The key is the session after the break. Made by scripts/research/round22/wire_weekend_snapback.py from bars to 2026-12-22.",
    "breaks": table}, separators=(",", ":")) + "\n", encoding="utf-8")
print(late.CONFIG.stat().st_size, "bytes")
