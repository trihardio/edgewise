"""Raw hourly bars and funding of every Binance perp that has a spot pair -> cache/<mode>_<field>.npy. Usage: load.py sealed|design
Built from data/cache/binance_vision/spot_1h and round16/p2_data/binance (perp bars, funding stamps). Spot prices are put in perp units (x1000 contracts)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
ROOT = H.parents[3]
BV, P2 = ROOT / "data/cache/binance_vision", H.parents[1] / "round16/p2_data/binance"
mode = sys.argv[1]
A, B = {"sealed": ("2023-11-01", "2026-12-01"), "design": ("2020-06-01", "2024-01-01")}[mode]
idx = pd.date_range(A, B, freq="1h", inclusive="left", tz="UTC").as_unit("ns")
MULT = {"1000000": 1e6, "1000": 1e3, "1M": 1e6}
tail = pd.read_parquet(H / "cache/spot_tail.parquet") if mode == "sealed" else None
spots = {f.stem for f in (BV / "spot_1h").glob("*.parquet")}

def grab(d):
    d.index = pd.DatetimeIndex(d.index).as_unit("ns"); d = d[~d.index.duplicated()].reindex(idx)
    d[~(d.quote_volume > 0)] = np.nan
    return d

out, syms, spot_of, info = {k: [] for k in "po ph pl pc pq so sh sl sc sq fr".split()}, [], [], []
C = ["open", "high", "low", "close", "quote_volume"]
for f in sorted((P2 / "1h").glob("*.parquet")):
    s = f.stem; sp, m = (s, 1.0) if s in spots else (None, 0)
    for p, k in MULT.items():
        if sp is None and s.startswith(p) and s[len(p):] in spots: sp, m = s[len(p):], k
    if sp is None: info.append((s, "no spot")); continue
    p = grab(pd.read_parquet(f, columns=C)); q = pd.read_parquet(BV / f"spot_1h/{sp}.parquet", columns=C)
    if tail is not None:
        z = tail[tail.sym == sp].set_index("t")[list("ohlcq")].set_axis(C, axis=1); q = pd.concat([q, z])
    q = grab(q)
    if (p.open.notna() & q.open.notna()).sum() < 24 * 7: info.append((s, "no overlap")); continue
    fr = pd.Series(np.nan, idx); g = P2 / f"funding/{s}.parquet"
    if g.exists():
        r = pd.read_parquet(g).iloc[:, 0]; r.index = pd.DatetimeIndex(r.index).as_unit("ns").floor("min").floor("h")
        fr = r.groupby(level=0).sum().reindex(idx)
    else: info.append((s, "no funding file"))
    for k, v in zip(out, [p.open, p.high, p.low, p.close, p.quote_volume, q.open * m, q.high * m, q.low * m, q.close * m, q.quote_volume, fr]): out[k].append(v.to_numpy(np.float32))
    syms.append(s); spot_of.append(sp)
for k, v in out.items(): np.save(H / f"cache/{mode}_{k}.npy", np.stack(v, 1))
pd.DataFrame(dict(sym=syms, spot=spot_of)).to_csv(H / f"cache/{mode}_syms.csv", index=False)
pd.DataFrame(info, columns=["sym", "why"]).to_csv(H / f"cache/{mode}_dropped.csv", index=False)
print(mode, len(syms), len(idx), pd.Series([w for _, w in info]).value_counts().to_dict())
