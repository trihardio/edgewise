"""Cache the hourly spot-perp panel as float32 matrices. Usage: build.py design | sealed
design: every bar before 2024-01-01 (later bars are dropped at read). sealed: from 2023-11-01 (warm-up) on, only after FREEZE.md exists."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "round16/p2_crypto"))
import lib  # noqa: E402

BV = HERE.parents[3] / "data/cache/binance_vision"
SEAL = pd.Timestamp("2024-01-01", tz="UTC")
MODE = sys.argv[1]
if MODE == "sealed":
    assert (HERE / "FREEZE.md").exists(), "freeze first"
A, B = (pd.Timestamp("2020-01-01", tz="UTC"), SEAL) if MODE == "design" else (pd.Timestamp("2023-11-01", tz="UTC"), pd.Timestamp("2026-11-28", tz="UTC"))
IDX = pd.date_range(A, B, freq="1h", inclusive="left").as_unit("ns")
PRE = {"1000000": 1e6, "10000": 1e4, "1000": 1e3, "1M": 1e6}


def spot_name(sym):
    if (BV / "spot_1h" / f"{sym}.parquet").exists():
        return sym, 1.0
    for p, m in PRE.items():
        if sym.startswith(p) and (BV / "spot_1h" / f"{sym[len(p):]}.parquet").exists():
            return sym[len(p):], m
    return None, None


def rd(path, cols):
    d = pd.read_parquet(path, columns=cols)
    d.index = pd.DatetimeIndex(d.index).as_unit("ns")
    d = d[~d.index.duplicated()]
    return d.reindex(IDX)


u = lib.universe()
u = u[(u.exchange == "binance") & u.use_series & ~u.not_a_coin].copy()
KEEP = "po pc ph pl pq so sc sh sl sq pr prh fr" if MODE == "design" else "po pc pq so sc sq pr fr"   # sealed: only what the finalists read (memory)
out, syms, rows = {k: [] for k in KEEP.split()}, [], []
for r in u.itertuples():
    f0, f1 = lib._ts(r.first_traded_bar), lib._ts(r.last_traded_bar)
    s, m = spot_name(r.symbol)
    if s is None:
        rows.append((r.symbol, "", "no Binance spot pair in the archive"))
        continue
    if f0 >= B or f1 < A:
        continue
    p = rd(lib.P2D / "binance/1h" / f"{r.symbol}.parquet", ["open", "high", "low", "close", "quote_volume"])
    p[(p.index < f0.floor("h")) | (p.index > f1.floor("h"))] = np.nan
    p[p.quote_volume <= 0] = np.nan                     # no trade in the hour: no price to trade at
    q = rd(BV / "spot_1h" / f"{s}.parquet", ["open", "high", "low", "close", "quote_volume"])
    q[q.quote_volume <= 0] = np.nan
    if (p.open.notna() & q.open.notna()).sum() < 24 * 14:
        rows.append((r.symbol, s, "under 14 days with both legs in this window"))
        continue
    f = lib.funding("binance", r.symbol)
    fr = pd.Series(0.0, IDX)
    if f is not None:
        f.index = f.index.round("h")                     # stamps arrive some ms late
        f = f.groupby(level=0).sum()
        fr = f.reindex(IDX)
    pp = BV / "premium_1h" / f"{r.symbol}.parquet"
    pr = rd(pp, ["p_close", "p_high"]) if pp.exists() else pd.DataFrame(np.nan, IDX, ["p_close", "p_high"])
    for k, v in dict(po=p.open, pc=p.close, ph=p.high, pl=p.low, pq=p.quote_volume, so=q.open * m, sc=q.close * m, sh=q.high * m, sl=q.low * m, sq=q.quote_volume,
                     pr=pr.p_close, prh=pr.p_high, fr=fr).items():
        if k in out:
            out[k].append(v.to_numpy(np.float32))
    syms.append(r.symbol)
np.savez(HERE / f"cache/{MODE}.npz", syms=np.array(syms), idx=IDX.asi8, **{k: np.stack(v, 1) for k, v in out.items()})
pd.DataFrame(rows, columns=["perp", "spot", "why"]).to_csv(HERE / f"excluded_{MODE}.csv", index=False)
print(MODE, len(syms), "coins", len(IDX), "hours;", pd.Series([x[2] for x in rows]).value_counts().to_dict())
