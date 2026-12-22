"""Frozen items of finalist B with each version's own exit times (stops.py booked both on the touch version's exit day). Same trades, same rule."""
import sys
import numpy as np
import pandas as pd
import stops as S
mode = sys.argv[1]; t = S.trades(mode); rec = []
for r in t.itertuples():
    x = S.pp.load(r.sym, "15m", r.exchange)
    if mode == "design": x = x[x.index < S.CUT]
    y = x.iloc[x.index.searchsorted(r.time):][: 96 * 61]; dn = y.index.floor("D")
    d = (*(y[k].to_numpy(float) for k in ("open", "high", "low", "close")), (dn - dn[0]).days.to_numpy(), (y.index.hour * 4 + y.index.minute // 15).to_numpy(), y.index.as_unit("ns").asi8); fu = S.funding(r.exchange, r.sym)
    z = dict(sym=r.sym, time=r.time, ex=r.exchange, cls=r.cls, dist_pct=r.dist / r.entry * 100)
    for k, nm in (("a", "touch, mid fill"), ("b", "close 4h")):
        R, i, why = S.walk(d, r.dist, S.FEE[r.exchange], S.SLIP[r.cls], S.VERS[nm], fund=fu); z |= {k: R, k + "_exit": y.index[i], k + "_why": why}
    rec.append(z)
T = pd.DataFrame(rec); T.to_parquet(S.H / f"cache/judge_{mode}.parquet"); L = []; rng = np.random.default_rng(1)
for k, nm in (("a", "touch"), ("b", "close 4h")):
    v = T[k]; s = (v * .25).groupby(T[k + "_exit"]).sum().sort_index(); c = s.cumsum(); dd = (c.cummax().clip(lower=0) - c).max()
    mo = {n: (lambda m: m.mean() / m.std() * 12 ** .5)(v.groupby(g.dt.tz_localize(None).dt.to_period("M")).sum()) for n, g in (("exit", T[k + "_exit"]), ("entry", T.time))}
    mc = [(lambda q: (np.maximum.accumulate(np.r_[0, q])[1:] - q).max())(np.cumsum(rng.permutation(v.to_numpy()) * .25)) for _ in range(1000)]
    L.append(f"{mode} {nm:9} n {len(v)} R {v.mean():+.3f} dd {dd:.2f}% (0.25% a trade, closed trades) | Sharpe of monthly R by exit month {mo['exit']:.2f}, by entry month {mo['entry']:.2f} | without best 10 trades {v.drop(v.nlargest(10).index).mean():+.3f}R | shuffle dd95 {np.percentile(mc, 95):.1f}% | worst {', '.join(f'{x:.2f}' for x in v.nsmallest(5))} | below -1.5R: {(v < -1.5).sum()}")
g = T.b - T.a
L.append("gain by exchange " + " ".join(f"{k} {v:+.3f} (n {n})" for k, v, n in zip(*(lambda q: (q.index, q["mean"], q["count"]))(g.groupby(T.ex).agg(["mean", "count"])))) + " | by class " + " ".join(f"{k} {v:+.3f}" for k, v in g.groupby(T.cls).mean().items()))
w = T.a_why == "stop"; L.append(f"touch stops {w.sum()}; the 4h version ends better in {(g[w] > .01).sum()}, worse in {(g[w] < -.01).sum()}; mean of better {g[w][g[w] > .01].mean():+.2f}R, of worse {g[w][g[w] < -.01].mean():+.2f}R")
print("\n".join(L)); (S.H / f"out/judge_stops_{mode}.txt").write_text("\n".join(L) + "\n")
