"""Random twins of every flag: another stock, same date, close in one-year momentum rank and in turnover rank, never flagged that way itself. data/idx_placebo.npz: codes[event, draw]."""
import sys, pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(ME.parents[1] / "round20/idx_links")); sys.dont_write_bytecode = True
from ln import load
p = load("2019-01-01", keep=("Cf", "v20", "tr")); idx, cols, pos = p["idx"], p["cols"], p["pos"]; F = pd.read_parquet(ME / "data/idx_flags.parquet"); rng = np.random.default_rng(21); K = 200
Cf = p["Cf"].astype(float); T, N = Cf.shape; own = {k: g.groupby("code").d0.apply(lambda s: s.values).to_dict() for k, g in F.groupby("kind")}
rk = lambda x: pd.Series(x).rank(pct=True).to_numpy(); out = np.full((len(F), K), "", dtype="U4"); miss = 0; cache = {}
for n, q in enumerate(F.itertuples()):
    t = min(idx.searchsorted(q.d0), T - 1); j = pos.get(q.code)
    if j is None or q.d0 < pd.Timestamp("2020-06-01"): miss += 1; continue
    if t not in cache: ok = p["v20"][t] > 2e8; m = np.where(ok, Cf[t] / Cf[max(0, t - 252)] - 1, np.nan); cache = {t: (rk(m), rk(np.where(ok, p["v20"][t], np.nan)))}
    M, V = cache[t]
    if not np.isfinite(M[j] + V[j]): miss += 1; continue
    for a, b in ((.04, .12), (.08, .2), (.15, .4)):
        w = np.flatnonzero((abs(M - M[j]) < a) & (abs(V - V[j]) < b)); w = [i for i in w if i != j and not any(abs((x - np.datetime64(q.d0)) / np.timedelta64(1, "D")) < 90 for x in own[q.kind].get(cols[i], ()))]
        if len(w) >= 6: break
    if w: out[n] = cols[rng.choice(w, K)]
    else: miss += 1
np.savez(ME / "data/idx_placebo.npz", codes=out); print("events", len(F), "without a twin (too illiquid for any book or before 2020-06)", miss)
print({k: round(float((out[(F.kind == k).values & (F.d0 >= "2020-06-01").values, 0] != "").mean()), 2) for k in F.kind.unique()})
