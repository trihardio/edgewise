"""Fixed numbers for Lock-up Fade and Insider Scorecard, made with the us_factory lab's own code on data to 2026-12-21.

-> config/round19/lockup_fade.json (the five versions of each January) and insider_score.json (ridge weights, scaling, cut-offs, the
reviewer's spread for a stock without highs and lows, and the state on the evening of 2026-12-18 that the live book continues from).
Run: ../../../.venv/bin/python ../heavy.py ../../../.venv/bin/python fit_filings.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "us_factory"))
OUT = HERE.parents[3] / "config/round19"

import lockroll as lr
import numpy as np
import pandas as pd

B, picks = np.load(lr.D / "lock_B.npy"), {}
for y in (2026, 2027):
    p = B[lr.ys < y]
    q = np.argsort(-(p.mean(0) / (p.std(0) + 1e-9)))[:5]
    picks[str(y)] = [dict(zip(("back", "out", "filter", "turnover"), lr.V[i], strict=True)) for i in q]
    print(y, picks[str(y)])
was = OUT / "lockup_fade.json"  # its list of IPOs comes from backfill_ipos.py and stays
was.write_text(json.dumps((json.loads(was.read_text(encoding="utf-8")) if was.exists() else {}) | {"picks": picks}, indent=1), encoding="utf-8")

import ridge2 as r2

f, F, days, T, Q = r2.f, r2.F, r2.days, r2.T, np.load(r2.D / "Q.npz")
model = {"facts": r2.names, "years": {}}
for y in (2026, 2027):
    s, m = np.flatnonzero(r2.yr == y)[0] if y == 2026 else T, {}
    for h in r2.H:
        gain = np.asarray(f[f"a{h}"].clip(-.3, .5) - r2.cost)
        tr = np.asarray((f[f"x{h}"] < s) & (f[f"x{h}"] > 0)) & np.isfinite(gain)
        mu, sd = F[tr].mean(0), F[tr].std(0) + 1e-9
        Z = (F[tr] - mu) / sd
        b = np.linalg.solve(Z.T @ Z + .02 * len(Z) * np.eye(Z.shape[1]), Z.T @ (gain[tr] - gain[tr].mean()))
        pt = np.sort(Z @ b)
        cut = {str(t): float(pt[int(np.ceil(t * len(pt) - 1e-9)) - 1]) for t in r2.TOP}  # a score above it has q >= t
        m[str(h)] = {"mean": mu.tolist(), "sd": sd.tolist(), "w": b.tolist(), "cut": cut, "rows": int(tr.sum())}
        if y == 2026:
            te = np.asarray(f.y == y)
            sc = (F[te] - mu) / sd @ b
            for t in r2.TOP:
                assert ((sc > cut[str(t)]) == (Q[str(h)][te] >= t)).all()
            print(h, "2026 picks equal the lab's", te.sum(), "events")
    model["years"][str(y)] = m
q = pd.cut(f.mc, [0, 1e8, 3e8, 1e9, np.inf], labels=False)
model["no_high_low"] = {"caps": [1e8, 3e8, 1e9], "half": f.hs.groupby(q).median().round(6).tolist()}

day = lambda k: str(days[k])
e = pd.read_parquet(r2.D / "ev.parquet")
e["ins"] = [x if isinstance(x, str) else None for x in e.ins]  # a joint filing names nobody
e["ins"] = e.ins.astype(object).where(e.ins.notna(), None)
near = e[e.k >= T - 22]
ok = e[(e.p >= 1) & (e.trd60 > .3) & (e.k >= T - 260)].sort_values("k")
kept = {}
for h in r2.H:
    for t in r2.TOP:
        last = {}
        for j, k in zip(f.j[Q[str(h)] >= t], f.k[Q[str(h)] >= t], strict=True):
            if k - last.get(j, -999) >= 10:
                last[j] = k
        kept[f"{h}|{t}"] = {str(r2.ciks[j]): day(k) for j, k in last.items() if k >= T - 12}
n = pd.Series(1, f.k).groupby(level=0).sum().reindex(range(T)).fillna(0).astype(int)
model["state"] = {
    "through": "2026-12-18",
    "recent": [[day(r.k), r.cik, r.ins, round(r.val, 2), bool(r.off), bool(r.ten), bool(r.dir)] for r in near.itertuples()],
    "bought": {f"{r.cik}|{r.ins}": day(r.k) for r in ok.itertuples()},
    "events": {day(k): int(n[k]) for k in range(T - 262, T)}, "kept": kept}
(OUT / "insider_score.json").write_text(json.dumps(model, separators=(",", ":")), encoding="utf-8")
print({k: len(v) for k, v in model["state"].items()}, model["no_high_low"], (OUT / "insider_score.json").stat().st_size)
