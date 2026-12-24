"""Venue Fade luck checks: (A) other liquid coins on the same days, (B) the same coins on other days. 20 stand-ins an event, 1,000 draws.
Each event's profit by day is averaged over the 128 versions and added up without the ten-coin limit; the real events are scored the same way."""
import warnings; warnings.filterwarnings("ignore")
import vf_sim as V, numpy as np, pandas as pd
from vf_sim import *
rng = np.random.default_rng(22); Ev = E[E.t >= "2022-01-01"]; Q = P / "binance"
days = pd.DatetimeIndex(sorted(Ev.t.unique())); want = {}; K = 20
elig = {}
for s in S:                                                     # which days each coin could have been shorted: 21 days old, $3m in three days
    d = pd.read_parquet(Q / f"1h/{s}.parquet", columns=["quote_volume"]).quote_volume; tr = d.index[d > 0]; d = d.loc[tr[0]:tr[-1]]
    q = d.resample("D").sum().rolling(3).sum().shift(1); q = q[(q >= 3e6) & (q.index >= tr[0] + pd.Timedelta(days=21)) & (q.index >= "2022-01-01") & (q.index <= "2026-11-28")]; elig[s] = q.index
near = {s: g.t.tolist() for s, g in E.groupby("sym")}; clean = {s: x[np.array([all(abs((d - t).days) > 30 for t in near.get(s, [])) for d in x], bool)] for s, x in elig.items()}
sets = {s: set(x) for s, x in clean.items()}; A = {}; Bk = {}
for k, r in Ev.iterrows():
    c = [s for s in S if r.t in sets[s]]; A[k] = list(rng.choice(c, K)) if c else []; Bk[k] = list(clean[r.sym][rng.integers(len(clean[r.sym]), size=K)]) if len(clean[r.sym]) >= 10 else []
jobs = [("A", k, i, s, Ev.t[k]) for k, v in A.items() for i, s in enumerate(v)] + [("B", k, i, Ev.sym[k], t) for k, v in Bk.items() for i, t in enumerate(v)] + [("R", k, 0, Ev.sym[k], Ev.t[k]) for k in Ev.index]
J_ = pd.DataFrame(jobs, columns="w k i s t".split()); out = {}
for s, g in J_.groupby("s"):
    d = pd.read_parquet(Q / f"1h/{s}.parquet", columns=["open", "high", "close", "quote_volume"]); tr = d.index[d.quote_volume > 0]; d = d.loc[tr[0]:tr[-1]]
    f = Q / f"funding/{s}.parquet"; fu = pd.read_parquet(f).rate if f.exists() else pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC")); fu.index = fu.index.round("s").floor("h"); fu = fu.groupby(level=0).sum()
    for r in g.itertuples():
        x = d.loc[r.t: r.t + pd.Timedelta(days=30)].reindex(pd.date_range(r.t, periods=721, freq="h")); j = d.close.get(r.t - pd.Timedelta(hours=1), np.nan) / d.open.get(r.t - pd.Timedelta(hours=72), np.nan) - 1
        V.PATH = {0: np.vstack([x.open, x.high, x.close, fu.reindex(x.index).fillna(0)]).astype(float)}; V.E = pd.DataFrame({"t": [r.t]}); day = np.zeros(31)
        if not np.isfinite(V.PATH[0][0][0]): continue
        for h in (3, 7, 14, 30):
            for he in (0, 1):
                for st_ in (0, 1): v = V.path(0, h, he, st_); m = v[np.minimum(np.arange(0, 721, 24), len(v) - 1)]; day[:30] += np.diff(m) + np.r_[m[0], np.zeros(29)]
        day /= 16; wt = {"U": .75, "B": .75, "C": .25}[Ev.ven[r.k]] * .1
        out[r.w, r.k, r.i] = (wt * day * (1 if r.w != "R" and Ev.jump[r.k] > .1 or r.w == "R" and j > .1 else .5), int((r.t - DAYS[0]).days))
def series(keys):
    y = np.zeros(N + 40)
    for q in keys:
        if q in out: v, d = out[q]; y[d:d + 31] += v
    return pd.Series(y[:N], DAYS)
real = stat(series([("R", k, 0) for k in Ev.index])); print("real events, same scoring:", {a: float(b) for a, b in real.items()})
for w, n in (("A", "other coins, same days"), ("B", "same coins, other days")):
    z = np.array([(lambda s: (s["cagr"], s["sharpe"]))(stat(series([(w, k, int(rng.integers(K))) for k in Ev.index]))) for _ in range(1000)]).astype(float)
    print(n, "| a year: median %.1f, 95th %.1f, best %.1f | Sharpe median %.2f best %.2f | as good as the real one: %d of 1000" % (np.median(z[:, 0]), np.percentile(z[:, 0], 95), z[:, 0].max(), np.median(z[:, 1]), z[:, 1].max(), (z[:, 1] >= real["sharpe"]).sum()))
