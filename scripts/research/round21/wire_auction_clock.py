"""Auction Clock for the paper account: the yearly choices (config/round21/auction_clock.json) and the test's fixture, with the reviewer's own
code (`review_calendar_money/rebuild.py`) on his saved prices plus the app's newest TLT bars. Run it again in the last days of December 2027,
after `review_calendar_money/fetch.py` and `build_auctions.py`, with 2028 added to YEARS."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(HERE / "review_calendar_money")]
import rebuild as rb

from lemma.forwardtest import auction_clock as ac
from lemma.forwardtest import stock_book as sb

YEARS = (2026, 2027)
p, r, old, cal, au = rb.load()
bars = sb.yahoo([ac.SYM], old[-1])[ac.SYM]
new = bars[bars.index > old[-1]]
r = pd.concat([r, (new["close"] + new["div"]) / new["prev"] - 1])
idx = r.index
assert cal[:len(idx)].equals(idx), "the new bars are not the sessions the review expected"
rf = rb.rf_daily(idx)
S = rb.signals(cal, au)
V = rb.ver_ret(S[:len(idx)], r.to_numpy(), rf.to_numpy())
e = pd.DataFrame(V, index=idx).sub(rf, axis=0)
e = e[e.index >= "2002-08-01"]
P = {y: (e[e.index.year < y].mean() / e[e.index.year < y].std()).sort_values(ascending=False).index[:20].tolist()
     for y in range(2008, max(YEARS) + 1)}
picks = {str(y): sorted([int(x) for x in rb.GRID[i]] for i in P[y]) for y in YEARS}
note = ("20 of 216 versions [sessions before, sessions after, month-end sessions, refunding months only, inflation-linked too], by Sharpe "
        f"over bills on all earlier years from August 2002, reviewer's accounting. 2027 was chosen on data to {idx[-1].date()}.")
out = ROOT / "config/round21/auction_clock.json"
out.parent.mkdir(parents=True, exist_ok=True)
rows = ",\n".join(f'  "{y}": {json.dumps(v)}' for y, v in picks.items())
out.write_text(f'{{"note": {json.dumps(note)},\n "picks": {{\n{rows}\n }}}}\n', encoding="utf-8")
print(out.read_text(encoding="utf-8"))

# every session since 2010 through the paper module against the reviewer's weights, each year with that year's own choice
W = rb.target(S, {y: P[y] for y in range(2008, 2027)}, idx)
sold = [[str(a.ann.date()), str(a.auc.date()), round(a.y), bool(a.tips)] for a in au.itertuples()]


def paper(d: pd.Timestamp) -> float:
    month = d.to_period("M")
    days = cal[(cal >= (month - 1).start_time) & (cal < (month + 2).start_time)]
    return float(ac.weights(days, sold, [rb.GRID[j] for j in P[d.year]])[:, days.get_loc(d)].mean())


off = [(str(d.date()), round(float(W[i]), 2)) for i, d in enumerate(idx) if d.year >= 2010 and abs(paper(d) - W[i]) > 1e-9]
print("sessions since 2010:", int((idx.year >= 2010).sum()), "weights that differ:", len(off), off[:10])

m = (idx.year == 2026) & (idx <= old[-1])
x, _ = rb.account(W[m], r.to_numpy()[m], rf.to_numpy()[m])
close = p["Close"].reindex(idx)
prev = close.shift(1)
f = pd.DataFrame({"close": close[m].round(4), "div": (prev * (1 + r) - close)[m].round(6), "prev": prev[m].round(4), "bill": rf[m].round(9),
                  "weight": W[m].round(4), "ret": np.round(x, 9)})  # `div` is what the adjusted close says was paid, so both sides use the same total return
f.index = f.index.strftime("%Y-%m-%d")
fix = ROOT / "tests/fixtures/round21/auction_clock.json"
fix.parent.mkdir(parents=True, exist_ok=True)
near = [a for a in sold if "2025-11-01" <= a[1] <= "2027-04-30"]
fix.write_text(json.dumps({"auctions": near, "days": {"date": list(f.index), **{c: f[c].tolist() for c in f}}}), encoding="utf-8")
print("fixture", fix.stat().st_size, "bytes; 2026", f"{np.prod(1 + x) - 1:.2%}")
