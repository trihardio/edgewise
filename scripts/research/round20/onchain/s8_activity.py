"""Coins whose own chain is getting busier: long the busiest third, short the quietest, every version, then a rolling choice. Also as a gate on each coin's own trend."""
import numpy as np, pandas as pd, sys
from lib import st, yr, log, ex_best
from coins import spot, rets, perp, chain, L
import warnings; warnings.filterwarnings("ignore")
import pyarrow.parquet as pq
from coins import T
have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); F = chain(have); U = sorted(F); o, c, q = spot(U); r = rets(o, c); liq = q.rolling(30, min_periods=20).median().shift(1); live = (liq > 5e5) & r.notna() & (c.rolling(60).count().shift(1) >= 55)
g = lambda m: pd.DataFrame({k: f[m].where(f[m] > 0) for k, f in F.items() if m in f and f[m].notna().sum() > 300}).reindex(c.index)  # noqa: E731
M = {"tx": g("TxCnt"), "adr": g("AdrActCnt"), "tfr": g("TxTfrCnt"), "fee": g("FeeTotNtv")}; print("coins", len(U), {k: v.shape[1] for k, v in M.items()}, "live a day", live.sum(axis=1).groupby(live.index.year).mean().round(0).to_dict())
late = pd.concat({k: (pd.to_datetime(f.AssetEODCompletionTime, unit="s") - f.index - pd.Timedelta("2D")).dt.total_seconds() / 3600 for k, f in F.items() if "AssetEODCompletionTime" in f}, axis=1)["2022":]; lt = (late > 0).where(late.notna()); print("share of coin days published over 24h after day end", lt.groupby(lt.index.year).mean().mean(axis=1).round(3).to_dict(), "worst", lt.mean().sort_values().tail(5).round(2).to_dict())
pr, fu = perp(U); pr = pr.reindex(index=r.index, columns=U); fu = fu.reindex(index=r.index, columns=U).fillna(0)
def book(s, hold, frac, lag=2, cost=.0020, u=live, short="spot"):
    s = s.reindex(columns=U).shift(lag).where(u); k = s.rank(axis=1, pct=True); n = s.notna().sum(axis=1); hi, lo = (k > 1 - frac) * 1., (k <= frac) * 1.
    if short == "perp": lo = lo.where(pr.notna() & s.notna(), 0)
    w = hi.div(hi.sum(axis=1), axis=0).fillna(0); v = lo.div(lo.sum(axis=1), axis=0).fillna(0); w[n < 9] = 0; v[n < 9] = 0; w, v = w.rolling(hold).mean(), v.rolling(hold).mean()
    a = (w * r.fillna(0)).sum(axis=1) - cost * w.diff().abs().sum(axis=1); y = r if short == "spot" else pr - fu; b = -(v * y.fillna(0)).sum(axis=1) - cost * v.diff().abs().sum(axis=1); return a, b
ew = live.div(live.sum(axis=1), axis=0).fillna(0); ew = (ew * r.fillna(0)).sum(axis=1); print("equal weight", st(ew["2018-06":]), yr(ew["2018-06":])); rows, R = [], {}
for m, x in M.items():
    for a, b in ((7, 30), (7, 90), (30, 90), (30, 365), (7, 365), (90, 365)):
        s = L(x.rolling(a, min_periods=a * 2 // 3).mean() / x.rolling(b, min_periods=b * 2 // 3).mean())
        for hold in (7, 21):
            for fr in (1 / 3, 1 / 5):
                A, B = book(s, hold, fr); z = ((A + B) / 2)["2018-06":]; n = f"{m}_{a}_{b}_h{hold}_{fr:.2f}"; R[n] = z; h = z.index[len(z) // 2]; rows.append(dict(name=n, **st(z), h1=st(z[:h])["sh"], h2=st(z[h:])["sh"], since22=st(z["2022":])["sh"], long=st((A - ew)["2018-06":])["sh"], short=st((B + ew)["2018-06":])["sh"], note=yr(z)))
t = pd.DataFrame(rows).sort_values("sh"); print(len(t), "median sharpe", t.sh.median(), "by figure", t.groupby(t.name.str.split("_").str[0]).sh.median().to_dict()); print(t.iloc[[0, 1, -8, -7, -6, -5, -4, -3, -2, -1]].drop(columns="note").to_string(index=False)); print(t.iloc[-1].note); log("activity picks", rows)
R = pd.DataFrame(R)
for K in (1, 5, 15):
    out = []
    for Y in range(2020, 2027): p = R[R.index.year < Y]; k = (p.mean() / p.std()).nlargest(K).index; out.append(R.loc[R.index.year == Y, k].mean(axis=1))
    z = pd.concat(out); print("rolling best", K, st(z), yr(z), "without best year", ex_best(z))
s = L(M["tx"].rolling(7, min_periods=5).mean() / M["tx"].rolling(90, min_periods=60).mean())
for lb, k in (("lag 3", dict(lag=3)), ("lag 1", dict(lag=1)), ("2x cost", dict(cost=.004)), ("liq > $5M", dict(u=live & (liq > 5e6))), ("perp shorts", dict(short="perp"))): A, B = book(s, 7, 1 / 3, **k); z = ((A + B) / 2)["2018-06":]; print("tx 7/90", lb, st(z), yr(z))
btc = c["BTCUSDT"]; up = (c > c.rolling(100, min_periods=100).mean()) & live; bt = (btc > btc.rolling(100).mean()); base = up.mul(bt, axis=0); rows = []                                                        # own trend and BTC trend
def eq(gate, cap=10):
    w = gate.shift(1).fillna(False) * 1.; n = w.sum(axis=1).clip(lower=cap); w = w.div(n, axis=0); return (w * r.fillna(0)).sum(axis=1) - .002 * w.diff().abs().sum(axis=1)
z0 = eq(base)["2018-06":]; print("own trend, no gate", st(z0), yr(z0))
for m, x in M.items():
    for a, b in ((7, 90), (30, 365)):
        s = L(x.rolling(a, min_periods=a * 2 // 3).mean() / x.rolling(b, min_periods=b * 2 // 3).mean()).reindex(columns=U).shift(1)
        for sg, gt in (("busier", s > 0), ("quieter", s <= 0)): z = eq(base & gt)["2018-06":]; rows.append(dict(name=f"trend+{m}_{a}_{b} {sg}", **st(z), note=yr(z))); print(rows[-1]["name"], st(z), yr(z))
log("activity trend gate", rows)
