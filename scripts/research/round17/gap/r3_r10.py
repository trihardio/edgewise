"""R3a BETH against ETH perp, R10 stablecoins under a dollar. Hourly, next open, design only."""
import io
import urllib.error
import urllib.request
import zipfile
import numpy as np
import pandas as pd
from common import H, lib

SEAL = pd.Timestamp("2024-01-01", tz="UTC")
ROOT = H.parents[3]


def ix(d):
    d.index = pd.DatetimeIndex(d.index).as_unit("ns")
    return d[~d.index.duplicated() & (d.index < SEAL)]


b = ix(pd.read_parquet(ROOT / "data/cache/binance_vision/spot_1h/BETHUSDT.parquet", columns=["open", "close", "quote_volume"]))
e = ix(pd.read_parquet(lib.P2D / "binance/1h/ETHUSDT.parquet", columns=["open", "close"])).reindex(b.index)
fr = lib.funding("binance", "ETHUSDT")
fr.index = fr.index.round("h")
cf = fr.groupby(level=0).sum().reindex(b.index).fillna(0).cumsum().to_numpy()
r = b.close / e.close - 1
print("BETH", b.index[0].date(), b.index[-1].date(), "gap percentiles", np.nanpercentile(r * 100, [1, 10, 50, 90, 99]).round(2), "median hourly quote volume", b.quote_volume.median().round())
med = r.rolling(24 * 14, min_periods=24 * 7).median()
cost = 2 * (.001 + .0005 + .001 + .0002)
for x in (.005, .01):
    out, t = [], 0
    z = (r - med).to_numpy()
    while t < len(b) - 80:
        if z[t] < -x:
            u = t + 1
            w = np.flatnonzero(z[u:u + 72] > 0)
            v = u + (w[0] + 1 if len(w) else 72)
            v = min(v, len(b) - 1)
            out.append((b.open.iloc[v] / b.open.iloc[u] - e.open.iloc[v] / e.open.iloc[u] + cf[v] - cf[u] - cost, b.index[u]))
            t = v
        t += 1
    n = pd.DataFrame(out, columns=["net", "t"]).dropna()
    print(f"  BETH {x*100:.1f}% under its 14-day median: n {len(n)} net {n.net.mean()*100:.2f}% win {(n.net > 0).mean()*100:.0f}% | by year", n.groupby(n.t.dt.year).net.agg(["size", "mean"]).round(4).to_dict("index"))

f = H / "cache/stables.parquet"
if not f.exists():
    X = []
    for s in ("USDCUSDT", "TUSDUSDT", "BUSDUSDT", "USDPUSDT", "PAXUSDT", "FDUSDUSDT", "DAIUSDT", "USTUSDT", "USTCUSDT", "SUSDUSDT", "USDSUSDT", "AEURUSDT"):
        for m in pd.period_range("2018-01", "2023-12", freq="M"):
            try:
                z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{m}.zip", timeout=30).read()))
            except urllib.error.HTTPError:
                continue
            d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 7])
            d.columns = ["t", "open", "high", "low", "close", "qv"]
            X.append(d.assign(sym=s, t=pd.to_datetime(d.t, unit="ms", utc=True)))
    pd.concat(X).to_parquet(f)
d = pd.read_parquet(f)
d = d[d.t < SEAL]
print("stables", d.groupby("sym").t.agg(["min", "max", "size"]).assign(low=d.groupby("sym").low.min()).to_string())
for x, y in ((.003, .001), (.005, .001), (.01, .002), (.02, .003)):
    out = []
    for s, g in d.groupby("sym"):
        c, o, t = g.close.to_numpy(), g.open.to_numpy(), 24
        while t < len(g) - 2:
            if c[t] < 1 - x:
                w = np.flatnonzero(c[t + 1:t + 1 + 24 * 14] > 1 - y)
                v = min(t + 1 + (w[0] + 1 if len(w) else 24 * 14), len(g) - 1)
                out.append((s, g.t.iloc[t + 1], (v - t - 1), o[v] / o[t + 1] - 1 - 2 * (.001 + .0002)))
                t = v
            t += 1
    n = pd.DataFrame(out, columns="s t h net".split())
    q = n.groupby("s").net.agg(["size", "mean"])
    print(f"below 1-{x*100:.1f}%: n {len(n)} net {n.net.mean()*100:.2f}% win {(n.net > 0).mean()*100:.0f}% hold {n.h.mean():.0f}h | without UST {n[~n.s.str.startswith('UST')].net.mean()*100:.2f}% n {(~n.s.str.startswith('UST')).sum()} |", " ".join(f"{a}:{int(r['size'])}/{r['mean']*100:.1f}%" for a, r in q.iterrows()), "|", n[~n.s.str.startswith('UST')].groupby(n.t.dt.year).net.agg(["size", "mean"]).round(4).to_dict("index"))
