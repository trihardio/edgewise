"""Bitcoin ETF flows (BTC a day, BGeometrics, January 2024 on): does money in or out lead BTC, ETH and alts, beyond the price move that caused it?
Flow of US day d is complete during the night; it trades at 00:00 UTC of d+2 (LAG 2), and once at d+1 to see how fast it decays."""
import json, numpy as np, pandas as pd
from lib import D, st, yr, log
from sig import load
j = json.load(open(D / "bg_etf.json")); f = pd.Series({pd.Timestamp(x["d"]): float(x["etfFlow"] or 0) for x in j}); print("days", len(f), f.index[0].date(), f.index[-1].date(), "zero", int((f == 0).sum()), "gaps>4d", int((f.index.to_series().diff().dt.days > 4).sum()), "sum BTC by year", f.groupby(f.index.year).sum().round(0).to_dict())
P = {k: load(k).PriceUSD for k in ("btc", "eth")}; alt = pd.read_parquet(D / "alt50.parquet").alt50; R = {"btc": P["btc"].pct_change(), "eth": P["eth"].pct_change(), "alt50": alt}
cal = pd.date_range(f.index[0], "2026-12-22"); g = f.reindex(cal).fillna(0); us = f.index; rb = np.log(P["btc"]).reindex(us).diff()
sup = 19.9e6; S = {}
for n in (1, 2, 3, 5, 10, 20, 40): S[f"flow{n}"] = f.rolling(n).sum()
for n in (1, 5, 10, 20): S[f"flow{n}_z"] = f.rolling(n).sum().rolling(120, min_periods=40).rank(pct=True) - .5
x, y = rb.rolling(5).sum(), f.rolling(5).sum(); b = (y.rolling(120, min_periods=40).cov(x) / x.rolling(120, min_periods=40).var()); S["resid5"] = y - b * x - (y - b * x).rolling(120, min_periods=40).mean()
x, y = rb, f; b = (y.rolling(120, min_periods=40).cov(x) / x.rolling(120, min_periods=40).var()); S["resid1"] = y - b * x - (y - b * x).rolling(120, min_periods=40).mean()
S["accel"] = f.rolling(5).mean() - f.rolling(20).mean(); S["px5"] = rb.rolling(5).sum(); S["px1"] = rb; S["div20"] = np.sign(f.rolling(20).sum()) - np.sign(rb.rolling(20).sum())
S = pd.DataFrame(S).reindex(cal).ffill(); rows = []
tr = {k: ((p > p.rolling(100).mean()) * 1.).shift(1) for k, p in P.items()}; tr["alt50"] = tr["btc"]
for a, r in R.items():
    r = r.reindex(cal)["2024-03-15":]; print(a, "hold", st(r), "| trend100", st((r * tr[a].reindex(r.index)).fillna(0)))
    for k in S:
        for lag in (1, 2):
            s = S[k].shift(lag).reindex(r.index); m = s.notna() & r.notna(); on, off = m & (s > 0), m & (s <= 0)
            if on.sum() < 40 or off.sum() < 40: continue
            t = (r[on].mean() - r[off].mean()) / np.sqrt(r[on].var() / on.sum() + r[off].var() / off.sum()); w = on * 1.; x = w * r.fillna(0) - .0012 * w.diff().abs().fillna(0); h = r.index[len(r) // 2]
            z = lambda q: ((r[on & q].mean() - r[off & q].mean()) * 36500)  # noqa: E731
            rows.append(dict(name=f"{a} {k} lag{lag}", **st(x), t=round(float(t), 1), h1=round(z(r.index < h)), h2=round(z(r.index >= h)), a=a, lag=lag))
o = pd.DataFrame(rows); log("etf flows", [dict(name=x["name"], cagr=x["cagr"], sh=x["sh"], dd=x["dd"], note=f"t {x['t']}") for x in rows]); print(len(o), "share |t|>2", round((o.t.abs() > 2).mean(), 2))
for a, x in o[o.lag == 2].groupby("a"): print(x.sort_values("t")[["name", "cagr", "sh", "dd", "t", "h1", "h2"]].iloc[[0, 1, 2, -4, -3, -2, -1]].to_string(index=False, header=False))
print("lag 1 best", o[o.lag == 1].sort_values("t")[["name", "t", "h1", "h2"]].iloc[[0, 1, -2, -1]].to_string(index=False, header=False))
