"""Families K and L, design years only. See PREREG.md."""
import json
import numpy as np, pandas as pd
import data as D, lib as L

d = L.Data("design")
A = "2003-01-01"
r = d.r[["SPY", "TLT"]][A:].dropna()
rs, rb = r["SPY"].to_numpy(), r["TLT"].to_numpy()
p = r.index.to_period("M"); left = pd.Series(1, r.index).groupby(p).transform("size") - pd.Series(1, r.index).groupby(p).cumcount()
def drift(rule):
    w, out = .6, np.zeros(len(r))
    for i in range(len(r)):
        w = w * (1 + rs[i]) / (1 + w * rs[i] + (1 - w) * rb[i]); out[i] = w - .6
        if rule(i, w): w = .6
    return out
me = np.r_[p[1:] != p[:-1], False]
sig = {"calendar": pd.Series(drift(lambda i, w: me[i]), r.index).where(left.between(2, 6)),   # day before each of the last 5 days
       "threshold": pd.Series(np.mean([drift(lambda i, w, b=b: abs(w - .6) >= b) for b in (.005, .01, .015, .02, .025)], axis=0), r.index)}
rows = []
def welch(a, b):
    return a.mean() - b.mean(), (a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b))
for k, s in sig.items():
    for tgt, x in (("SPY", r["SPY"]), ("SPY-TLT", r["SPY"] - r["TLT"])):
        f = x.shift(-1); ok = s.notna() & f.notna() & (s != 0)
        a, b = f[ok & (s < 0)], f[ok & (s > 0)]
        g, t = welch(a, b); z = s[ok] / s[ok].std()
        q = f[ok].index.quarter % 2 == 1
        rows.append(dict(name=f"K rebalance {k} {tgt}", n=ok.sum(), bp=1e4 * g, t=t, bp_per_sd=1e4 * np.polyfit(z, f[ok], 1)[0],
                         odd=1e4 * welch(a[a.index.quarter % 2 == 1], b[b.index.quarter % 2 == 1])[0], even=1e4 * welch(a[a.index.quarter % 2 == 0], b[b.index.quarter % 2 == 0])[0],
                         net=1e4 * g / 2 - 10 * (2 if "TLT" in tgt else 1)))      # half the spread a trade less a round trip per leg
j = pd.DataFrame(json.load(open(L.HERE / "cache/auctions_design.json"))["data"])
j["auction_date"] = pd.to_datetime(j["auction_date"])
for etf, fam in (("IEF", "10-Year"), ("TLT", "30-Year")):
    term = j["original_security_term"].str.startswith("10-Year" if fam == "10-Year" else ("30-Year", "29-Year"))
    a = pd.DatetimeIndex(sorted(set(j[term]["auction_date"])))
    x = d.x[etf][A:].dropna(); cs = x.cumsum()
    hit = pd.Series(x.index.isin(a), x.index)
    for side in ("after", "before"):
        w = (cs.shift(-5) - cs) if side == "after" else -(cs - cs.shift(5))
        near = hit[::-1].rolling(6, min_periods=1).max()[::-1] if side == "after" else hit.rolling(6, min_periods=1).max()
        ev, no = w[hit].dropna(), w[(near == 0)].dropna()
        base = no.groupby(no.index.dayofweek).mean()
        e = ev - ev.index.dayofweek.map(base).to_numpy()
        rows.append(dict(name=f"L {etf} {side} {fam} auction", n=len(e), bp=1e4 * e.mean(), t=e.mean() / e.std() * np.sqrt(len(e)), odd=1e4 * e[e.index.quarter % 2 == 1].mean(),
                         even=1e4 * e[e.index.quarter % 2 == 0].mean(), net=1e4 * e.mean() - 10))
t = pd.DataFrame(rows); t.to_csv(L.HERE / "versions_kl.csv", index=False); print(t.round(2).to_string(index=False))
