"""Calm in Bulls on paper: the January choice, the check against the reviewer's simulator, and the test's fixture.
Run from the project folder: .venv/bin/python scripts/heavy.py .venv/bin/python scripts/research/round21/wire_calm_bulls.py
January 2028: add 2027's days to the panel (panel.py, sim.load's `end`), run main.py again, then this, and add the year to
config/round21/calm_bulls.json."""
import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round21/review_calm_coins")]
import sim

from lemma.forwardtest import calm_bulls as cb

name = lambda v: "/".join(map(str, v))
V = pd.read_parquet(sim.R + "V_lab.parquet")
for year in cb.PICKS:
    p = V[V.index.year < int(year)]
    best = list((p.mean() / p.std()).fillna(-9).nlargest(5).index)
    print("choice", year, best, "same as the config:", set(best) == {name(v) for v in cb.PICKS[year]})

m = sim.M("all")
cols, close, qv = np.array(m.cols), m.D["close"], m.D["qv"]
print("costs that differ from his:", [(c, float(x), cb.side_cost(c)) for c, x in zip(cols, m.cost, strict=True) if abs(cb.side_cost(c) - x) > 1e-9])

# the coins of the choice, his and mine, on every 9th day the gate was open
bad = days = 0
for t in [t for t in range(m.t0, len(m.idx)) if m.bull[t]][::9]:
    now = np.flatnonzero(m.alive[t])
    c, q = close.iloc[max(0, t - 440):t, now], qv.iloc[max(0, t - 440):t, now]
    for w, u, sw, *_ in cb.PICKS["2027"]:
        L, S = m.picks(t, w, u, sw)
        a, b = cb.choose(c, q, w, u, sw)
        days, bad = days + 1, bad + (set(a) != set(cols[L]) or set(b) != set(cols[S]))
print(f"coins chosen: {bad} of {days} choices differ")
i = m.idx.get_loc(pd.Timestamp("2025-07-20", tz="UTC"))
print("broad gate share, his and mine", np.nanmean(m.ab[i][m.U[100][i]]), cb.broad(close.iloc[i - 440:i, np.flatnonzero(m.alive[i])], qv.iloc[i - 440:i, np.flatnonzero(m.alive[i])], 100))
i = len(m.idx) - 1
print(m.idx[i].date(), "broad share", np.nanmean(m.ab[i][m.U[100][i]]).round(3), "days since 26 November with the broad gate open:",
      sum(np.nanmean(m.ab[t][m.U[100][t]]) > .6 for t in range(i - 26, i + 1)))

# the account, day by day: one part of one version, his default stop fill, his costs, renewals at the close before (he skips the gap)
m.O[1:] = np.where(np.isnan(m.O[1:]), np.nan, m.Cf[:-1])
cb.side_cost = dict(zip(m.cols, m.cost, strict=True)).get
for w, u, sw, stop, gate in cb.PICKS["2027"][:2]:
    first = m.t0
    eq = m.sub(w, u, sw, stop, gate, first)
    A, mine = copy.deepcopy(cb.BLANK) | {"paid": -1.0}, np.ones(len(m.idx))
    base = cb.fb.EQUITY0 / cb.PARTS
    for t in range(first, len(m.idx)):
        o = np.where(np.isnan(m.O[t]), m.Cf[t - 1], m.O[t])
        if (t - first) % 28 == 0:
            L, S = m.picks(t, w, u, sw) if m.gate(t, u, gate) else ([], [])
            cb.renew(A, 0, [(list(cols[L]), list(cols[S]), stop)], dict(zip(m.cols, o, strict=True)))
        lots = A["parts"]["0"][0]["lots"]
        px, highs, rows, gone = {}, {}, {}, set()
        for s, (q, avg) in lots.items():
            j = m.D["close"].columns.get_loc(s)
            px[s], highs[s], line = m.Cf[t][j], np.nan_to_num(m.H[t][j]), avg * (1 + stop)
            if q < 0 and highs[s] >= line:
                px[s] = max(o[j], line) * 1.005
            if t >= m.lastbar[j] and t < len(m.idx) - 1:
                gone.add(s)
            rows[s] = [{"fundingTime": t * 1000, "fundingRate": m.F[t][j], "markPrice": A["px"][s]}]
        cb.mark(A, px, rows, t)
        cb.close_lots(A, highs, gone, t)
        mine[t] = cb.value(A["parts"]["0"][0], A["px"]) / base
    print(name((w, u, sw, stop, gate)), "his end", round(eq[-1], 6), "mine", round(mine[-1], 6), "largest gap", np.abs(mine / eq - 1).max(), "stops", A["stopped"])

# fixture: two days of closes and dollars, and the reviewer's coins
z = {}
for n, d in enumerate(("2024-11-20", "2025-07-20")):
    t = m.idx.get_loc(pd.Timestamp(d, tz="UTC"))
    now = np.flatnonzero(m.alive[t] & (m.liq[t] >= 1.5e6) & (m.age[t] >= 50))
    now = now[np.argsort(-m.liq[t][now])][:215]
    z |= {f"close{n}": close.iloc[t - 181:t, now].to_numpy("float32"), f"qv{n}": qv.iloc[t - 30:t, now].to_numpy("float32"), f"sym{n}": cols[now]}
    for k, (w, u, sw, *_) in enumerate(cb.PICKS["2027"]):
        L, S = m.picks(t, w, u, sw)
        z |= {f"long{n}{k}": np.sort(cols[L]), f"short{n}{k}": np.sort(cols[S])}
out = ROOT / "tests/fixtures/round21/calm_bulls.npz"
np.savez_compressed(out, **{k: x.astype("U") if x.dtype == object else x for k, x in z.items()})
print("fixture", out.stat().st_size, "bytes")
