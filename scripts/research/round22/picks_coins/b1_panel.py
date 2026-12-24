"""One hourly store for every perpetual that ever traded (dead ones included), Binance and Bybit-only, to 21 Dec 2026
(December: the 420 most traded Binance coins only; Bybit-only coins stop on 30 Nov).

data/hourly.npy  (rows, 6) float32: open, high, low, close, quote volume, funding paid in that hour (rate, longs pay +)
data/coins.parquet  one row a coin: exchange, symbol, a, b (slice of the store), t0 (first hour, unix), cls, side cost
data/daily_<field>.parquet  day x coin: open high low close qv taker (UTC days)
Missing hours keep the last close as a flat bar with zero volume, so a dead stretch never hits a stop by itself.
"""
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
RS = H.parents[1]
P2 = RS / "round16/p2_data"
OUT = H / "data"
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
cls = pd.read_csv(RS / "round20/statarb/data/coins.csv").set_index(["exchange", "symbol"]).cls.to_dict()

# December 1-21 bars and funding of the 420 most traded coins, pulled from Binance's API by round 19
L = RS / "round19/ml_crypto/data"
dh = {k: g.set_index("t") for k, g in pd.read_parquet(L / "dec_h.parquet").reset_index().sort_values("t").groupby("sym")}
df_ = {k: g.set_index("t").f for k, g in pd.read_parquet(L / "dec_f.parquet").reset_index().sort_values("t").groupby("sym")}
END = pd.Timestamp("2026-11-30 23:00", tz="UTC")


def bars(ex, p, cols):
    d = pd.read_parquet(p, columns=["open", "high", "low", "close", "quote_volume", "taker"] if len(cols) > 1 else cols)
    if ex == "binance" and p.stem in dh and d.index[-1] == END:
        e = dh[p.stem]
        d = pd.concat([d, e.assign(quote_volume=e.qv, taker=(e.tb / e.qv).where(e.qv > 0)).reindex(columns=d.columns)])
    return d


files = [("binance", p) for p in sorted((P2 / "binance/1h").glob("*.parquet"))] + [("bybit", p) for p in sorted((P2 / "bybit/1h").glob("*.parquet"))]
rows, a = [], 0
for ex, p in files:
    q = bars(ex, p, ["quote_volume"]).quote_volume
    ix = q.index[: int(np.flatnonzero(q.to_numpy() > 0)[-1]) + 1]  # a delisted coin's file runs on flat for years after its last trade
    n = int((ix[-1] - ix[0]) / pd.Timedelta(hours=1)) + 1
    rows.append(dict(exchange=ex, symbol=p.stem, a=a, b=a + n, t0=int(ix[0].timestamp())))
    a += n
coins = pd.DataFrame(rows)
print(len(coins), "coins", a / 1e6, "million hours")
store = np.lib.format.open_memmap(OUT / "hourly.tmp.npy", mode="w+", dtype="float32", shape=(a, 6))
days = pd.date_range("2020-01-01", "2026-12-21", tz="UTC")
D = {k: np.full((len(days), len(coins)), np.nan, "float32") for k in ("open", "high", "low", "close", "qv", "taker")}
nofund = 0
for i, (ex, p) in enumerate(files):
    d = bars(ex, p, ["all", "six"])
    r = coins.iloc[i]
    d = d.iloc[: int(np.flatnonzero(d.quote_volume.to_numpy() > 0)[-1]) + 1]
    g = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="1h"))
    c = g.close.ffill()
    x = np.column_stack([g[k].fillna(c).to_numpy("float32") for k in ("open", "high", "low")] + [c.to_numpy("float32"), g.quote_volume.fillna(0).to_numpy("float32"), np.zeros(len(g), "float32")])
    f = P2 / ex / "funding" / p.name
    if f.exists():
        q = pd.read_parquet(f)
        t = q.index if isinstance(q.index, pd.DatetimeIndex) else pd.to_datetime(q["t"], utc=True)
        rate = q["rate"].to_numpy("float32")
        if ex == "binance" and p.stem in df_:
            e = df_[p.stem]
            e = e[e.index.round("h") > pd.DatetimeIndex(t)[-1].round("h")]
            t, rate = pd.DatetimeIndex(t).as_unit("ms").append(pd.DatetimeIndex(e.index).as_unit("ms")), np.r_[rate, e.to_numpy("float32")]
        # paid at the stamp: a position open during the hour that ENDS at the stamp pays it
        k = np.round((pd.DatetimeIndex(t).as_unit("s").asi8 - r.t0) / 3600).astype(int) - 1
        ok = (k >= 0) & (k < len(g))
        np.add.at(x[:, 5], k[ok], rate[ok])
    else:
        nofund += 1
    store[r.a:r.b] = x
    z = d.assign(tb=d.taker * d.quote_volume, day=d.index.floor("D")).groupby("day").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
                                                                                       qv=("quote_volume", "sum"), tb=("tb", "sum"), n=("close", "size"))
    z["taker"] = np.where((z.qv > 0) & (ex == "binance"), z.tb / z.qv, np.nan)
    j = days.get_indexer(z.index)
    for k in D:
        D[k][j[j >= 0], i] = z[k].to_numpy("float32")[j >= 0]
store.flush()
(OUT / "hourly.tmp.npy").rename(OUT / "hourly.npy")
coins["cls"] = [cls.get((e, s), "alt") for e, s in zip(coins.exchange, coins.symbol)]
coins["side"] = [5e-4 + (2e-4 if s in MAJ else 1e-2 if k == "meme" else 1e-3) for s, k in zip(coins.symbol, coins.cls)]
coins["key"] = coins.exchange + ":" + coins.symbol
coins.to_parquet(OUT / "coins.parquet")
for k, v in D.items():
    pd.DataFrame(v, index=days, columns=coins.key).to_parquet(OUT / f"daily_{k}.parquet")
print("no funding file", nofund, "| classes", coins.cls.value_counts().to_dict())
c = pd.DataFrame(D["close"], index=days)
q = pd.DataFrame({"coins": c.notna().sum(1), "flat": (pd.DataFrame(D["high"]) == pd.DataFrame(D["low"])).sum(1).to_numpy(), "zero": (c <= 0).sum(1), "jump": (c.pct_change(fill_method=None).abs() > 1).sum(1)}, index=days)
print(q.groupby(q.index.year).agg({"coins": "mean", "flat": "sum", "zero": "sum", "jump": "sum"}).round(0).to_string())
