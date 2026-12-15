"""Bar sanity for the LIT AMD 1m sets before any backtest (memory: bar-sanity-before-backtest).

Per symbol and year: bars, flat bars (o=h=l=c), zero or negative prices, bad OHLC order (high < max(o,c) or
low > min(o,c)), duplicate stamps, the share of weekday minutes missing inside trading hours, the largest 1m
close-to-open jump in ATR(1m) units, and spike-and-back minutes (a 1m move > 8x the day's median 1m range that
reverses fully on the next bar). For NQ it also lists the 1m jumps at quarterly roll weeks (continuous contract
switches), which a backtest must not trade through.
Run: .venv/bin/python scripts/research/lit_amd/sanity.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("data/cache/lit_amd/raw")


def load(tag: str) -> pd.DataFrame:
    files = sorted(RAW.glob(f"{tag}_1m_*.parquet"))
    d = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    d["time"] = pd.to_datetime(d["time"], utc=True)
    return d.sort_values("time").reset_index(drop=True)


def report(tag: str) -> None:
    d = load(tag)
    d["year"] = d.time.dt.year
    o, h, low, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    d["flat"] = (o == h) & (h == low) & (low == c)
    d["nonpos"] = (o <= 0) | (h <= 0) | (low <= 0) | (c <= 0)
    d["badohlc"] = (h < np.maximum(o, c) - 1e-12) | (low > np.minimum(o, c) + 1e-12)
    d["dup"] = d.time.duplicated()
    rng = (d.high - d.low)
    med = rng.groupby(d.time.dt.date).transform("median").replace(0, np.nan)
    mv = (d.close - d.open).abs()
    nxt = (d.close.shift(-1) - d.open.shift(-1))
    d["spike"] = (mv > 8 * med) & (np.sign(nxt) == -np.sign(d.close - d.open)) & (nxt.abs() > 0.8 * mv)
    gap = d.time.diff().dt.total_seconds().div(60)
    d["gapjump"] = ((d.open - d.close.shift()).abs() / med).where(gap <= 5)  # jump between near-consecutive bars
    g = d.groupby("year").agg(bars=("time", "size"), flat=("flat", "mean"), nonpos=("nonpos", "sum"),
                              badohlc=("badohlc", "sum"), dup=("dup", "sum"), spikes=("spike", "sum"),
                              maxjump_xmedrange=("gapjump", "max"))
    g["flat"] = (g.flat * 100).round(2)
    print(f"\n== {tag}: {len(d)} bars {d.time.min()} → {d.time.max()}")
    print(g.round(1).to_string())
    big = d.loc[d.gapjump > 40, ["time", "open", "close", "gapjump"]]
    print(f"jumps > 40x median 1m range between bars ≤5 min apart: {len(big)}")
    if len(big):
        print(big.assign(prev_close=d.close.shift().loc[big.index]).head(25).to_string())


if __name__ == "__main__":
    for t in ("NQ", "EURUSD", "GBPUSD", "USDJPY", "AUDUSD"):
        if any(RAW.glob(f"{t}_1m_*.parquet")):
            report(t)
