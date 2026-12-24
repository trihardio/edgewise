"""My own hourly store of Binance USDT perps (dead ones in) and daily panels. data/h.npy columns: open high low close qv funding."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; D = H / "data"
T0 = pd.Timestamp("2020-01-01", tz="UTC"); T1 = pd.Timestamp("2026-12-21 23:00", tz="UTC"); HR = pd.Timedelta("1h")
dh = dict(list(pd.read_parquet(RS / "round19/ml_crypto/data/dec_h.parquet").reset_index().groupby("sym")))
df = dict(list(pd.read_parquet(RS / "round19/ml_crypto/data/dec_f.parquet").reset_index().groupby("sym")))
files = sorted((RS / "round16/p2_data/binance/1h").glob("*.parquet"))
days = pd.date_range(T0, T1.floor("D"), freq="D")
rows, parts, a = [], [], 0
P = {k: np.full((len(days), len(files)), np.nan, "float32") for k in ("open", "high", "low", "close", "qv", "tbuy", "fund", "nh")}
out = open(D / "h.tmp", "wb")
for j, p in enumerate(files):
    s = p.stem
    b = pd.read_parquet(p, columns=["open", "high", "low", "close", "quote_volume", "taker"]).rename(columns={"quote_volume": "qv"})
    b["tb"] = (b.taker * b.qv).fillna(0); b = b.drop(columns="taker")
    if s in dh:
        e = dh[s].set_index("t")[["open", "high", "low", "close", "qv", "tb"]]; b = pd.concat([b[b.index < e.index[0]], e])
    live = np.flatnonzero(b.qv.to_numpy() > 0); b = b.iloc[live[0]:live[-1] + 1]
    ix = pd.date_range(b.index[0], b.index[-1], freq="h"); miss = len(ix) - len(b)
    b = b.reindex(ix); c = b.close.ffill()
    for k in ("open", "high", "low", "close"): b[k] = b[k].fillna(c)
    b[["qv", "tb"]] = b[["qv", "tb"]].fillna(0)
    fp = RS / f"round16/p2_data/binance/funding/{s}.parquet"; f = pd.Series(dtype=float)
    if fp.exists():
        f = pd.read_parquet(fp).rate
    if s in df:
        e = df[s].set_index("t").f; f = pd.concat([f[f.index < pd.Timestamp("2026-12-01", tz="UTC")], e[e.index >= pd.Timestamp("2026-12-01", tz="UTC")]])
    f = f.groupby(f.index.round("h")).sum() if len(f) else f
    nf = len(f); fh = f.reindex(ix).fillna(0).to_numpy() if nf else np.zeros(len(ix))
    M = np.column_stack([b.open, b.high, b.low, b.close, b.qv, fh]).astype("float32"); M.tofile(out)
    rows.append(dict(sym=s, a=a, n=len(ix), h0=int((ix[0] - T0) / HR), miss=miss, nfund=nf, zero=int((b.qv == 0).sum()), end=ix[-1])); a += len(ix)
    d = ix.floor("D"); g = b.groupby(d); di = days.get_indexer(sorted(set(d)))
    for k, v in dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), close=g.close.last(), qv=g.qv.sum(), tbuy=g.tb.sum(), fund=pd.Series(fh, ix).groupby(d).sum(), nh=(b.qv > 0).groupby(d).sum()).items():
        P[k][di, j] = v.to_numpy()
out.close(); (D / "h.tmp").rename(D / "h.bin")
C = pd.DataFrame(rows); C.to_parquet(D / "coins.parquet"); np.savez_compressed(D / "panel.npz", days=days.values.astype("datetime64[D]"), **P)
print(len(C), "coins", a, "hours; no funding file:", C[C.nfund == 0].sym.tolist()); print("ended before Dec:", int((C.end < pd.Timestamp("2026-11-30", tz="UTC")).sum()), "ended 30 Nov:", int((C.end.dt.date == pd.Timestamp("2026-11-30").date()).sum()))
yr = days.year; print(pd.DataFrame({"coins": [int(np.isfinite(P["close"][yr == y]).any(0).sum()) for y in range(2020, 2027)], "fund/day": [float(np.nanmean(P["fund"][yr == y])) for y in range(2020, 2027)], "zero-vol days": [int((P["qv"][yr == y] == 0).sum()) for y in range(2020, 2027)]}, index=range(2020, 2027)))
