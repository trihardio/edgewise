"""Fresh venue: the same 243 follow forms on OKX's own ratios, June to December 2026, nothing refitted. Traded on Binance perps at the 04:00 UTC open.

Clock: OKX stamps a day with its START; the value equals the 23:00 hourly value of that day (checked on SOL), so it is used from the next day.
"""
import itertools

import numpy as np
import pandas as pd

from ev import D, panel
from stats import log, st, yr

x = pd.read_parquet(D / "okx_ratio.parquet")
x["t"] = x.t.dt.normalize().astype("datetime64[ns]")
o, f, q = panel()
P = o[o.index.hour == 4]
P.index = P.index.normalize()
P = P[P.index >= "2026-04-01"]
fb = f.copy()
fb.index = (fb.index - pd.Timedelta("4h")).normalize()  # funding between one 04:00 and the next
fd = fb.groupby(level=0).sum().reindex(P.index).fillna(0)
A = {c: np.log(x[(x.col == c) & (x.v > 0)].drop_duplicates(["t", "coin"]).pivot(index="t", columns="coin", values="v")) for c in ("ttp", "tta", "ls")}
cols = [c for c in A["ttp"].columns if c in P]
P, fd = P[cols], fd[cols]
R = ((P.shift(-1) / P - 1).clip(-.9, 3) - fd).fillna(0).to_numpy()
vol = q[cols].groupby(q.index.normalize()).sum().rolling(30, min_periods=10).mean().shift(1).reindex(P.index)
ok = (vol > 5e6) & P.notna()
rk = lambda z: z.rank(axis=1, pct=True) - .5
sh = lambda z: z.set_axis(z.index + pd.Timedelta("1D")).reindex(P.index)
print("coins", len(cols), "days", len(A["ttp"]), "liquid a day", round(ok[ok.index >= "2026-06-10"].sum(axis=1).mean()))
FACT = {}
for n in (1, 3, 7):
    a, b = (rk(sh(z[cols].rolling(n, min_periods=1).mean()).where(ok)) for z in (A["ttp"] - A["ls"], A["ttp"] - A["tta"]))
    FACT |= {f"lean{n}": a, f"size{n}": b, f"both{n}": rk(a + b)}


def weights(z, cut, band):
    r = z.rank(axis=1, pct=True).to_numpy()
    W = np.zeros_like(r)
    L = S = np.zeros(r.shape[1], bool)
    for i in range(len(r)):
        if np.isfinite(r[i]).sum() < 15:
            continue
        L = (r[i] > 1 - cut) | (L & (r[i] > 1 - cut - band))
        S = (r[i] <= cut) | (S & (r[i] <= cut + band))
        W[i] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
    return W


V = {}
for k, c, b, h in itertools.product(FACT, (.1, .2, .3), (0, .1, .2), (1, 3, 7)):
    w = pd.DataFrame(weights(FACT[k], c, b)).rolling(h, min_periods=1).mean().to_numpy()
    V[f"{k}|{c}|{b}|{h}"] = pd.Series((w * R).sum(1) - np.abs(np.diff(w, axis=0, prepend=0)).sum(1) * .0015, P.index)
V = pd.DataFrame(V)
V = V[(V.index >= "2026-06-15") & (V.index < "2026-12-23")]
T = pd.DataFrame({k: st(V[k]) for k in V}).T
log("okx_fresh_venue", [dict(name=k, **T.loc[k]) for k in T.index])
m = V.mean(axis=1)
print("OKX average of", V.shape[1], "follow forms:", st(m), "total %.1f%%" % (((1 + m).prod() - 1) * 100), "t %.1f" % (m.mean() / m.std() * len(m) ** .5), "| share of forms above 0:", round((T.cagr > 0).mean(), 2))
for a in ("lean", "size", "both"):
    z = V[[k for k in V if k.startswith(a)]].mean(axis=1)
    print("  ", a, st(z), "t %.1f" % (z.mean() / z.std() * len(z) ** .5))
print("by month", {str(k)[:7]: round(v * 100, 1) for k, v in ((1 + m).resample("ME").prod() - 1).items()})
b = pd.read_csv(D / "returns_lean_binance_average.csv", index_col=0, parse_dates=True).ret
z = pd.concat([m, b], axis=1, join="inner")
print("Binance version, same days", st(z.iloc[:, 1]), "daily correlation", round(z.corr().iloc[0, 1], 2))
