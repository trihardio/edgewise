"""Rebound search: per-listing feature panel from the app's own DSL evaluator (so every indicator is the DSL's), cut at
2024-07-01. One row per daily bar of every listing (segment) of every coin ever in the point-in-time top 250 or with a
perp flag before 2024-07. Output: OUT/panel.parquet.

  .venv/bin/python -I scripts/research/crypto_round6/rebound/features.py
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.strategies.expr import Evaluator  # noqa: E402
from edgewise.ta.indicators import atr as atr_fn  # noqa: E402

EXPR: dict[str, str] = {"cl": "(close - low) / (high - low)",
                        "wick": "(min(open, close) - low) / (high - low)",
                        "rvol20": "rvol(20)", "rvol10": "rvol(10)", "rvol50": "rvol(50)",
                        "rsi14": "rsi(close, 14)", "rsi7": "rsi(close, 7)", "rsi3": "rsi(close, 3)",
                        "rng_atr": "(high - low) / atr(14)", "vz20": "zscore(volume, 20)",
                        "dvol30": "prev(sma(close * volume, 30), 1)"}
for n in (5, 10, 20, 30, 50, 100, 200):
    EXPR[f"sma{n}"] = f"sma(close, {n})"
for n in (10, 20, 30, 50):
    EXPR[f"z{n}"] = f"zscore(close, {n})"
for k in (1, 2, 3, 5, 7, 10, 14, 21, 30):
    EXPR[f"roc{k}"] = f"roc(close, {k})"
for n in (10, 20, 30, 60, 90):
    EXPR[f"dd{n}"] = f"close / highest(high, {n}) - 1"
for k in (1, 3, 7, 14, 30):
    EXPR[f"b_roc{k}"] = f"btc('roc(close, {k})')"
EXPR.update({"b_up200": "btc('close > sma(close, 200)')", "b_up50": "btc('close > sma(close, 50)')",
             "b_rsi14": "btc('rsi(close, 14)')", "b_z20": "btc('zscore(close, 20)')",
             "b_dd30": "btc('close / highest(high, 30) - 1')", "b_dd60": "btc('close / highest(high, 60) - 1')",
             "b_rvol20": "btc('rvol(20)')"})


def listing_frame(args: tuple[str, int, pd.DataFrame]) -> pd.DataFrame:
    sym, k, seg = args
    seg = seg.copy()
    seg.attrs["symbol"] = f"BINANCE:{sym}"
    ev = Evaluator(seg)
    out = pd.DataFrame(index=seg.index)
    for c in ("open", "high", "low", "close", "volume", "quote_volume"):
        out[c] = seg[c].to_numpy(float)
    out["atr14"] = atr_fn(seg[["open", "high", "low", "close", "volume"]], 14).to_numpy()
    for name, e in EXPR.items():
        v = ev.eval(e)
        out[name] = (v if isinstance(v, pd.Series) else pd.Series(v, index=seg.index)).to_numpy(float)
    out["qv30"] = out["quote_volume"].shift(1).rolling(30, min_periods=20).mean()  # mean daily USDT volume, prior 30 bars
    out["sym"], out["listing"], out["bar"] = sym, k, np.arange(len(out))
    out["n_bars"] = len(out)
    return out


def build() -> pd.DataFrame:
    f = lib.OUT / "panel.parquet"
    syms = sorted({s for n in ("top250",) for v in lib.members(n).values() for s in v}
                  | {s for v in lib.perp_flags().values() for s in v if lib.load(s) is not None} | {"BTCUSDT"})
    jobs = []
    for s in syms:
        d = lib.load(s)
        if d is None or d.empty:
            continue
        for k, seg in enumerate(lib.r2.segments(d[["open", "high", "low", "close", "volume"]].join(d["quote_volume"]), "1d")):
            jobs.append((s, k, seg))
    print(len(syms), "coins,", len(jobs), "listings", flush=True)
    t0 = time.time()
    with mp.get_context("fork").Pool(3) as p:
        parts = p.map(listing_frame, jobs, chunksize=4)
    panel = pd.concat(parts)
    panel.index.name = "time"
    assert panel.index.max() < lib.CUT
    # membership flags by the row's own month (entry bars are looked up on their own row)
    month = panel.index.strftime("%Y-%m")
    for name in ("top40", "top100", "top150", "top250"):
        mem = {m: set(v) for m, v in lib.members(name).items()}
        panel[name] = [s in mem.get(m, ()) for s, m in zip(panel["sym"], month, strict=True)]
    pf = lib.perp_flags()
    panel["perp"] = [s in pf.get(m, ()) for s, m in zip(panel["sym"], month, strict=True)]
    # market breadth from the point-in-time top 100 of the row's month: share of coins with close < sma20 / roc7 < -15%
    base = panel[panel["top100"] & panel["sma20"].notna()].copy()
    base["below20"] = (base["close"] < base["sma20"]).astype(float)
    base["crash7"] = (base["roc7"] < -15).astype(float)
    base["crash7_25"] = (base["roc7"] < -25).astype(float)
    g = base.groupby(level=0)
    br = pd.DataFrame({"br_below20": g["below20"].mean(), "br_crash15": g["crash7"].mean(), "br_crash25": g["crash7_25"].mean(),
                       "br_med_roc7": g["roc7"].median(), "br_n": g.size()})
    panel = panel.join(br, how="left")
    panel.to_parquet(f)
    print(f"panel {panel.shape} in {time.time() - t0:.0f}s -> {f}")
    return panel


if __name__ == "__main__":
    build()
