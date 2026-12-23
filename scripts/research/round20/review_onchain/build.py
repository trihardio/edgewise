"""Raw files to small panels. One column block per day, day d = 00:00 UTC of d to 00:00 UTC of d+1.
data/px.npz: days, coins, spot close/qv, perp close (23:00 bar close), funding paid over the day (long pays), perp symbol."""
import glob, json, re
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R = H.parents[3]; B = R / "data/cache/binance_vision"; L = R / "scripts/research/round20/onchain/data"
D = pd.date_range("2022-06-01", "2026-12-21")
def day(ix): return pd.DatetimeIndex(ix).tz_localize(None).as_unit("ns") if pd.DatetimeIndex(ix).tz else pd.DatetimeIndex(ix).as_unit("ns")

perps = {f.stem: f for f in (B / "perp_1h").glob("*.parquet")}
pc, pq, fu = {}, {}, {}
for s, f in perps.items():
    x = pd.read_parquet(f, columns=["close", "quote_volume"]); x.index = day(x.index); x = x[x.index >= D[0]]
    if x.empty: continue
    last = x[x.index.hour == 23]
    c = pd.Series(last["close"].to_numpy(), last.index.normalize()); c = c[~c.index.duplicated()]
    pc[s] = c.reindex(D).astype("float64"); pq[s] = x["quote_volume"].groupby(x.index.normalize()).sum().reindex(D).astype("float32")
    for d in ("funding", "funding_archive"):
        g = B / d / f"{s}.parquet"
        if g.exists():
            y = pd.read_parquet(g); y.index = day(y.index)
            y = y["rate"][~y.index.duplicated()]
            t = y.index - pd.Timedelta("1min")          # 00:00 of d+1 belongs to the holder of day d
            z = y.groupby(t.normalize()).sum().reindex(D)
            fu[s] = z if s not in fu else fu[s].combine_first(z)
PC, PQ, FU = pd.DataFrame(pc), pd.DataFrame(pq), pd.DataFrame(fu)
print("perps", PC.shape, "last bar", PC.apply(pd.Series.last_valid_index).max(), "funding", FU.shape, FU.apply(pd.Series.last_valid_index).max())

sc, sq = {}, {}
for f in (B / "spot_1d").glob("*.parquet"):
    x = pd.read_parquet(f, columns=["close", "quote_volume"]); x.index = day(x.index); x = x[~x.index.duplicated()]
    x = x[(x["close"] > 0) & (x["quote_volume"] > 0)]
    if x.index[-1] >= D[0]: sc[f.stem], sq[f.stem] = x["close"].reindex(D), x["quote_volume"].reindex(D)
SC, SQ = pd.DataFrame(sc), pd.DataFrame(sq)
z = np.load(R / "scripts/research/round19/review_trend/data/panel.npz")   # an earlier reviewer's archive + live klines, for December only
zd = pd.DatetimeIndex(z["dates"]); k = zd >= "2026-11-20"
for n, col in (("close", SC), ("qv", SQ)):
    e = pd.DataFrame(z[n][k], index=zd[k], columns=z["names"]); e = e.T.groupby(lambda s: s.split("#")[0]).first().T
    e = e.reindex(columns=col.columns); ov = col.loc["2026-11-20":"2026-11-27"]
    if n == "close": print("overlap max diff", float((e.reindex(ov.index) / ov - 1).abs().max().max()))
    col.update(e.loc["2026-11-28":], overwrite=False)
print("spot", SC.shape, "alive at end", int(SC.iloc[-1].notna().sum()), "alive per 1 Jan", {y: int(SC.loc[f"{y}-01-02"].notna().sum()) for y in range(2023, 2027)})
SC.to_parquet(H / "data/spot_close.parquet"); SQ.astype("float32").to_parquet(H / "data/spot_qv.parquet")
PC.to_parquet(H / "data/perp_close.parquet"); PQ.to_parquet(H / "data/perp_qv.parquet"); FU.astype("float32").to_parquet(H / "data/fund.parquet")

for e in ("bitfinex", "bitget", "bybit", "crypto-com", "gate", "htx", "kucoin", "okx"):
    x = pd.read_parquet(L / f"cex/{e}.parquet"); d = pd.to_datetime(x["day"]) if "day" in x else pd.Series(day(x.index), index=x.index)
    print(e, x.shape, "syms", x["sym"].nunique(), str(d.min())[:16], str(d.max())[:16], "odd hours", int((d.dt.normalize() != d).sum()), "dup", int(pd.DataFrame({"s": x["sym"].to_numpy(), "d": d.to_numpy()}).duplicated().sum()),
          "zero qty", int((x["qty"] <= 0).sum()), "$bn end", round(float(x["usd"].to_numpy()[(d == d.max()).to_numpy()].sum()) / 1e9, 1))

out = {}
for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
    x = pd.read_parquet(B / f"perp_1h/{s}.parquet", columns=["open", "close"]); x.index = day(x.index); out[s] = x.loc["2023-12-01":]
    for d in ("funding", "funding_archive"):
        g = B / d / f"{s}.parquet"
        if g.exists(): y = pd.read_parquet(g); print(s, d, y.index[0], y.index[-1], len(y))
O = pd.concat({s: v for s, v in out.items()}, axis=1); O.columns = [f"{a}_{b}" for a, b in O.columns]
O.to_parquet(H / "data/hourly.parquet"); print("hourly", O.shape, O.index[0], O.index[-1], "missing", int(O.isna().sum().sum()))
import subprocess, sys
if len(sys.argv) < 2:
    for s in ("etf.py", "drain.py"):
        o = subprocess.run([sys.executable, "-W", "ignore", str(H / s)], capture_output=True, text=True); (H / f"data/{s[:-3]}.txt").write_text(o.stdout + o.stderr); print(s, o.returncode)
