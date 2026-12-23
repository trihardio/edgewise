"""ETF flow of US day d against ETH, BTC and ETH minus BTC over the 24 hours that start 0, 4, ... 28 hours after midnight UTC following d. When does the lead die?"""
import json, numpy as np, pandas as pd
from lib import D, H, log
T = H.parents[1] / "round19/trend/data"; o = pd.read_parquet(T / "p4_open.parquet", columns=["binance:BTCUSDT", "binance:ETHUSDT"]).astype(float); o.columns = ["btc", "eth"]; o.index = o.index.tz_localize(None).astype("datetime64[ns]")
j = json.load(open(D / "bg_etf.json")); f = pd.Series({pd.Timestamp(x["d"]): float(x["etfFlow"] or 0) for x in j}); f.index = f.index.astype("datetime64[ns]")
z = f.rolling(120, min_periods=40).rank(pct=True) - .5; p1 = np.log(o.btc).reindex(f.index + pd.Timedelta("1D")).set_axis(f.index).diff(); S = {"flow1>0": f, "flow1_z": z, "price of the ETF day": p1, "flow2": f.rolling(2).sum(), "flow5_z": f.rolling(5).sum().rolling(120, min_periods=40).rank(pct=True) - .5}
b = (f.rolling(120, min_periods=40).cov(p1) / p1.rolling(120, min_periods=40).var()); e = f - b * p1; S["flow beyond price"] = e - e.rolling(120, min_periods=40).mean(); rows = []
for k, s in S.items():
    for a in ("eth", "btc", "eth-btc"):
        out = []
        for h in (0, 4, 8, 12, 16, 24, 28):
            t0 = s.index + pd.Timedelta(days=1, hours=h); g = lambda c: (o[c].reindex(t0 + pd.Timedelta("1D")).to_numpy() / o[c].reindex(t0).to_numpy() - 1)  # noqa: E731
            r = pd.Series(g("eth") - g("btc") if a == "eth-btc" else g(a), s.index); m = s.notna() & r.notna(); u, d = r[m & (s > 0)], r[m & (s <= 0)]; t = (u.mean() - d.mean()) / np.sqrt(u.var() / len(u) + d.var() / len(d)); c = s.index[len(s) // 2 + 20]
            out.append(f"{h}h {(u.mean() - d.mean()) * 1e4:+.0f}bp t{t:+.1f} ({(u[:c].mean() - d[:c].mean()) * 1e4:+.0f},{(u[c:].mean() - d[c:].mean()) * 1e4:+.0f})"); rows.append(dict(name=f"{k}|{a}|{h}h", note=f"t {t:.1f}"))
        if a != "btc" or k == "flow1_z": print(f"{k:20s} {a:8s}", " ".join(out))
log("etf flow hours", rows)
