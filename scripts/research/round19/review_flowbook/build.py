"""Reviewer's own daily panel from the raw round 16 archive bars (Binance coins only, dead ones in)."""
import glob, os
import numpy as np, pandas as pd
R = "./"
B = R + "scripts/research/round16/p2_data/binance/"
u = pd.read_csv(R + "scripts/research/round16/p2_data/universe.csv")
u = u[(u.exchange == "binance")].set_index("symbol")
out = {k: {} for k in "open open1 high low close qv taker fsig fpnl".split()}
for p in sorted(glob.glob(B + "1h/*.parquet")):
    s = os.path.basename(p)[:-8]
    h = pd.read_parquet(p, columns=["open", "high", "low", "close", "quote_volume", "taker"])
    t = h.index[h.quote_volume > 0]
    h = h.loc[t[0]:t[-1]]                       # flat bars after a delisting are not trading
    d = h.index.floor("D"); g = h.groupby(d)
    at = lambda hr: h.open[h.index.hour == hr].pipe(lambda x: x.set_axis(x.index.floor("D")))
    out["open"][s], out["open1"][s] = at(0), at(1)
    out["high"][s], out["low"][s], out["close"][s] = g.high.max(), g.low.min(), g.close.last()
    out["qv"][s] = g.quote_volume.sum()
    out["taker"][s] = (h.taker * h.quote_volume).groupby(d).sum() / g.quote_volume.sum().replace(0, np.nan)
    fp = B + f"funding/{s}.parquet"
    if os.path.exists(fp):
        f = pd.read_parquet(fp); f = f.iloc[:, 0] if f.shape[1] == 1 else f[[c for c in f if "rate" in c.lower()][0]]
        i = pd.DatetimeIndex(f.index).round("min"); v = f.to_numpy(float)
        i = i.tz_localize("UTC") if i.tz is None else i
        out["fsig"][s] = pd.Series(v, i).groupby(i.floor("D")).sum()
        j = (i - pd.Timedelta(minutes=1)).floor("D")   # a stamp at 00:00 is paid by who held the day before
        out["fpnl"][s] = pd.Series(v, j).groupby(j).sum()
days = pd.date_range("2020-01-01", "2026-11-30", tz="UTC")
for k, d in out.items():
    pd.DataFrame(d).reindex(days).astype("float32").to_parquet(f"data/{k}.parquet")
m = {k: {} for k in ("oiv", "ls", "tta")}
for p in glob.glob(R + "data/cache/round11_positioning/binance_daily/*.parquet"):
    s = os.path.basename(p)[:-8]; x = pd.read_parquet(p, columns=["day", "oiv_mean", "ls_mean", "tta_mean"])
    x = x.set_index(pd.to_datetime(x.day, utc=True))
    for k in m: m[k][s] = x[k + "_mean"]
for k, d in m.items():
    pd.DataFrame(d).reindex(days).astype("float32").to_parquet(f"data/{k}.parquet")
c = pd.read_parquet("data/close.parquet"); print(c.shape, int((c.count() < 30).sum()))
for k in ("close", "open", "qv", "taker", "fund", "fund_pnl"):      # against the round 17 panel
    a = pd.read_parquet(R + f"scripts/research/round17/data/{k}.parquet"); a = a[[x for x in a if x.startswith("binance:")]]
    a.columns = [x[8:] for x in a]; b = pd.read_parquet("data/" + {"fund": "fsig", "fund_pnl": "fpnl"}.get(k, k) + ".parquet")
    a = a.reindex(index=b.index, columns=b.columns)
    print(k, "max abs rel gap", float(((a - b).abs() / b.abs().clip(lower=1e-6)).max().max()), "only one side", int((a.isna() != b.isna()).to_numpy().sum()))
