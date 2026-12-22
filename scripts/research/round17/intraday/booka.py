"""R-A hourly long/short book (top 40, fifths, equal weight, S-hour overlapping tranches, a tranche every 4h) and R-G the hour to trade a once-a-day version.
`lead` = the lead's own idea (7-day flow + 3-day funding, 7-day tranches) rebuilt on this panel, only to measure overlap. Design only."""
import warnings

import hx
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
P = hx.load(fields=("open", "high", "low", "close", "quote_volume", "taker", "fund"))
r, beta, resid, sig = hx.base(P)
U = hx.universe(P, 40)
U.loc[U.index < hx.START] = False
qv, net = P["quote_volume"], (2 * P["taker"] - 1) * P["quote_volume"]
hi, lo = P["high"].rolling(24, min_periods=20).max(), P["low"].rolling(24, min_periods=20).min()
X = {"tk168": hx.rsum(net, 168) / hx.rsum(qv, 168), "tk24": hx.rsum(net, 24) / hx.rsum(qv, 24), "res168": hx.rsum(resid, 168), "fund72": -P["fund"].fillna(0).rolling(72).sum(),
     "clv24": (P["close"] - lo) / (hi - lo)}
X["absorb24"] = X["tk24"].rank(axis=1, pct=True) - hx.rsum(resid, 24).rank(axis=1, pct=True)
R = {k: v.where(U).rank(axis=1, pct=True).to_numpy(np.float32) for k, v in X.items()}
T = r.index
o, c = P["open"], P["close"]
ret = ((o.shift(-1) / o - 1).fillna(c / o - 1) - P["fund"].fillna(0)).fillna(0).to_numpy(np.float64)
side = np.where(np.isin(r.columns, hx.MAJ), 7e-4, 15e-4)
del P, X, hi, lo, qv, net, resid, sig, beta


def book(facs, S, hours, k=1.0):
    s = sum(R[f] for f in facs)
    rk = pd.DataFrame(s).rank(axis=1, pct=True).to_numpy(np.float32)
    L, K = (rk > .8).astype(np.float64), (rk <= .2).astype(np.float64)
    ok = np.isfinite(s).sum(1) >= 15
    W = .5 * L / np.maximum(L.sum(1, keepdims=True), 1) - .5 * K / np.maximum(K.sum(1, keepdims=True), 1)
    on = ok & np.isin(T.hour, hours)
    W[~on] = 0
    W = pd.DataFrame(W).rolling(S, min_periods=1).sum().shift(1).fillna(0).to_numpy() / (S / 24 * len(hours))
    dW = np.abs(np.diff(W, axis=0, prepend=0))
    p = pd.Series((W * ret).sum(1), T), pd.Series((dW * side).sum(1), T)
    return p[0].resample("D").sum()["2020-09":], p[1].resample("D").sum()["2020-09":]


def line(g, c):
    f = lambda x: x.mean() / x.std() * np.sqrt(365)  # noqa: E731
    x, x2 = g - c, g - 2 * c
    d = hx.odd(x.index)
    return f(g), f(x), f(x[d]), f(x[~d]), f(x2), x.mean() * 36500, c.mean() * 36500, " ".join(f"{v * 100:+.0f}" for v in x.groupby(x.index.year).sum())


lead = book(["tk168", "fund72"], 168, [23])
lx = lead[0] - lead[1]
every4 = list(range(3, 24, 4))
rows = [("lead's idea 7d", *line(*lead), 1.0)]
for nm, fs in {"flow+mom+fund": ["tk168", "res168", "fund72"], "flow+mom": ["tk168", "res168"], "mom": ["res168"], "fast tk24+clv24": ["tk24", "clv24"], "absorb24": ["absorb24"],
               "all fast+slow": ["tk168", "res168", "fund72", "tk24", "clv24"]}.items():
    for S in (24, 72):
        b = book(fs, S, every4)
        rows.append((f"{nm} {S}h", *line(*b), np.corrcoef(b[0] - b[1], lx)[0, 1]))
t = pd.DataFrame(rows, columns="book sr_gross sr odd even sr_2x yr% cost%yr by_year corr_lead".split())
t.to_csv(hx.HERE / "out/booka.csv", index=False)
print(t.round(2).to_csv(index=False, sep=";"))
g = pd.DataFrame([(h + 1, *line(*book(["tk168", "fund72"], 72, [h]))[1:4]) for h in range(24)], columns=["hour", "sr", "odd", "even"])
g["hour"] %= 24
g.to_csv(hx.HERE / "out/hour.csv", index=False)
print("R-G hours by odd-quarter Sharpe:", " ".join(f"{int(a.hour)}h({a.odd:.2f}/{a.even:.2f})" for a in g.sort_values("odd", ascending=False).itertuples()))
print("rank corr odd vs even", round(g.odd.corr(g.even, method="spearman"), 2))
