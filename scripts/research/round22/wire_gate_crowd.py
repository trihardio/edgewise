"""gate_crowd on paper: the January choice of ten facts, the check against the reviewer's weights, and the test's fixture.
Run from the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round22/wire_gate_crowd.py
January 2028: bring the reviewer's panel up to date first (build.py, join.py, with Gate's daily rows read again), then this with 2028 in YEARS.
A zsum fact needs 134 days of Gate's hours: data/cache/gate_crowd/ keeps 150, a new computer has only 80."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round22/review_crypto_new")]
import exact as x

from lemma.forwardtest import gate_crowd as gc

YEARS = (2024, 2025, 2026, 2027)
END = "2026-12-22"   # the last whole day of his panel


def daily(v, U):
    """His round.py, the headline: the lab's rounding of a fifth, (rank - 0.5) / n above 0.8."""
    v = np.where(U & np.isfinite(v), v, np.nan)
    n = np.isfinite(v).sum(1, keepdims=True)
    q = (pd.DataFrame(v).rank(axis=1).values - .5) / np.maximum(n, 1)
    w = np.nan_to_num(np.where(np.isfinite(v), np.where(q > .8, 1., 0) - np.where(q < .2, 1., 0), 0))
    w[(n < 10).ravel()] = 0
    lo, sh = np.maximum(w, 0), np.minimum(w, 0)
    return .5 * lo / np.maximum(lo.sum(1, keepdims=True), 1) + .5 * sh / np.maximum(-sh.sum(1, keepdims=True), 1)


x.daily, U = daily, x.uni()
facts, R = x.pool118(), {}
for k, v in facts.items():
    w = x.smooth(daily(v, U)).astype("float32")
    R["+" + k], R["-" + k] = x.sim(w, drift=True, a="2023-11-01"), x.sim(-w, drift=True, a="2023-11-01")
R = pd.DataFrame(R)[:END]
picks = x.choose(R, years=YEARS)
for y, p in picks.items():
    past = R[:f"{y - 1}-12-31"]
    s = (past.mean() / past.std() * 365**.5).sort_values(ascending=False)
    print(y, p, "| 9th to 12th", s.iloc[8:12].round(2).to_dict(), "days to", past.index[-1].date())
his = x.weights(facts, U, {y: p for y, p in picks.items() if y < 2027})
print("his headline", x.st(x.sim(his, drift=True)), "| 2x costs", x.st(x.sim(his, 2, drift=True)))
path = ROOT / "config/round22/gate_crowd.json"
path.write_text(json.dumps({"about": "Gate Crowd Book: the ten facts of each year, best Sharpe since 2023-11-01 of 118 (the reviewer's round.py). "
                                     "Made by scripts/research/round22/wire_gate_crowd.py", "last_day": END,
                            "picks": {str(y): picks[y] for y in (2026, 2027)}}, indent=1) + "\n", encoding="utf-8")

# parity: all 59 facts and the books. His row t holds what day t-1 closed with
D = dict(zip(gc.KEYS, (pd.DataFrame(v) for v in (x.L, x.S, x.OI, x.LU, x.SU)), strict=True))
D |= {"qv": pd.DataFrame(np.where(x.alive, x.q, np.nan)), "med": pd.DataFrame(x.med).shift(-1)}
worst = {}
for k, v in facts.items():
    d = np.abs(daily(x.lag(gc.fact(k, D).to_numpy()), U) - daily(v, U)).sum(1)
    worst[k] = d[1:].max()
print("59 facts, largest gap of a daily book:", {k: round(float(v), 6) for k, v in worst.items() if v > 1e-9} or "none")
member = np.vstack([U[1:], U[-1:]])
for y in (2024, 2025, 2026):
    mine = x.lag(gc.weights(D, member, picks[y]))
    on = x.idx.year == y
    print(y, "my weights less his, largest day", np.abs(mine - his)[on].sum(1).max())

# fixture: his inputs of 90 days, the coins that were members in them, and his weights for three years' picks on the last day
a, b = x.T - 91, x.T - 1
c = np.flatnonzero(U[a:b + 1].any(0))
cut = {k: v.iloc[a:b, c].to_numpy("float32") for k, v in D.items()}
f = {k: x.lag(gc.fact(k, D).to_numpy()) for k in {p[1:] for y in (2024, 2025, 2026, 2027) for p in picks[y]}}
want = {str(y): x.weights(facts, U, {2026: picks[y]})[b][c].astype("float32") for y in (2025, 2026, 2027)}
out = ROOT / "tests/fixtures/round22/gate_crowd.npz"
np.savez_compressed(out, coins=x.cols[c], day=str(x.idx[b - 1].date()), member=member[a:b][:, c], picks=json.dumps({str(y): picks[y] for y in (2025, 2026, 2027)}),
                    **cut, **{f"w{y}": w for y, w in want.items()})
print("fixture", out.stat().st_size, "bytes", len(c), "coins, gross", {y: round(float(np.abs(w).sum()), 3) for y, w in want.items()})
