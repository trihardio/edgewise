"""Basis search: daily feature panel from the app's own DSL evaluator (every indicator is the DSL's; `basis(n)` is the
research copy in lib.py), cut at 2024-07-01. One row per daily spot bar of every listing of every coin that has a
USDT-M perp with premium data, plus BTCUSDT. Output: OUT/panel.parquet.

  .venv/bin/python -I scripts/research/crypto_round7/basis/features.py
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

KEEP_FROM = pd.Timestamp("2019-09-01", tz="UTC")
EXPR: dict[str, str] = {
    "cl": "(close - low) / (high - low)", "rsi14": "rsi(close, 14)", "rsi3": "rsi(close, 3)", "rvol20": "rvol(20)",
    "z20": "zscore(close, 20)", "z50": "zscore(close, 50)",
    "dd30": "close / highest(high, 30) - 1", "dd90": "close / highest(high, 90) - 1",
    "up30": "close / lowest(low, 30) - 1", "up90": "close / lowest(low, 90) - 1",
    "sma50r": "close / sma(close, 50) - 1", "sma200r": "close / sma(close, 200) - 1",
    "hi20": "close > prev(highest(high, 20), 1)", "hi55": "close > prev(highest(high, 55), 1)",
    "lo20": "close < prev(lowest(low, 20), 1)", "lo55": "close < prev(lowest(low, 55), 1)",
    # perp premium (research copy of basis(n)) and funding, both DSL
    "bas_h": "basis(1 / 24)", "bas1": "basis(1)", "bas3": "basis(3)", "bas7": "basis(7)",
    "zb30": "zscore(basis(1), 30)", "zb90": "zscore(basis(1), 90)", "zb3_90": "zscore(basis(3), 90)",
    "rb90": "pct_rank(basis(1), 90)", "rb180": "pct_rank(basis(1), 180)", "rb3_180": "pct_rank(basis(3), 180)",
    "db7": "basis(1) - prev(basis(1), 7)", "db1": "basis(1) - prev(basis(1), 1)",
    "zdb7_90": "zscore(basis(1) - prev(basis(1), 7), 90)",
    "f1": "funding(1)", "f3": "funding(3)", "f7": "funding(7)",
    "zf90": "zscore(funding(1), 90)", "rf180": "pct_rank(funding(3), 180)", "rf1_180": "pct_rank(funding(1), 180)",
    # BTC market context (btc() reads BTCUSDT bars; basis inside btc() reads BTCUSDT's perp)
    "b_up200": "btc('close > sma(close, 200)')", "b_up50": "btc('close > sma(close, 50)')",
    "b_roc7": "btc('roc(close, 7)')", "b_bas1": "btc('basis(1)')", "b_zb90": "btc('zscore(basis(1), 90)')",
    "b_rb180": "btc('pct_rank(basis(1), 180)')",
}
for k in (1, 3, 7, 14, 30):
    EXPR[f"roc{k}"] = f"roc(close, {k})"


def _gap(sym: str, idx: pd.DatetimeIndex, spot_close: np.ndarray) -> np.ndarray:
    """Perp-spot gap in % at each daily close: the perp's last 1h close of the day vs the spot daily close."""
    p = lib.perp_of(sym)
    d = lib.perp_1h(p) if p else None
    if d is None or d.empty:
        return np.full(len(idx), np.nan)
    c = d["close"].astype(float)
    c = c[(c.index + pd.Timedelta("1h")).floor("1D") > c.index.floor("1D")]  # the 23:00 bar: closes with the day
    c.index = c.index.floor("1D")
    pc = c.reindex(idx).to_numpy() / lib.mult_of(p, sym)
    return 100 * (pc / spot_close - 1)


def listing_frame(args: tuple[str, int, pd.DataFrame]) -> pd.DataFrame:
    sym, k, seg = args
    seg = seg.copy()
    seg.attrs["symbol"] = f"BINANCE:{sym}"
    ev = Evaluator(seg[["open", "high", "low", "close", "volume"]])
    ev.df.attrs["symbol"] = f"BINANCE:{sym}"
    out = pd.DataFrame(index=seg.index)
    for c in ("open", "high", "low", "close", "volume", "quote_volume"):
        out[c] = seg[c].to_numpy(float)
    out["atr14"] = atr_fn(seg[["open", "high", "low", "close", "volume"]], 14).to_numpy()
    for name, e in EXPR.items():
        v = ev.eval(e)
        out[name] = (v if isinstance(v, pd.Series) else pd.Series(v, index=seg.index)).to_numpy(float)
    out["gap"] = _gap(sym, seg.index, seg["close"].to_numpy(float))
    out["zgap30"] = ((out["gap"] - out["gap"].rolling(30).mean()) / out["gap"].rolling(30).std()).to_numpy()
    out["sym"], out["listing"], out["bar"] = sym, k, np.arange(len(out))
    return out[out.index >= KEEP_FROM]


def coins() -> list[str]:
    out = []
    for s in lib.pit.symbols():
        p = lib.perp_of(s)
        if p and (lib.PREM / f"{p}.parquet").exists():
            out.append(s)
    return sorted(set(out) | {"BTCUSDT"})


def build() -> pd.DataFrame:
    f = lib.OUT / "panel.parquet"
    jobs = []
    syms = coins()
    for s in syms:
        d = lib.load(s)
        if d is None or d.empty:
            continue
        for k, seg in enumerate(lib.r2.segments(d[["open", "high", "low", "close", "volume"]].join(d["quote_volume"]), "1d")):
            if seg.index[-1] >= KEEP_FROM:
                jobs.append((s, k, seg))
    print(len(syms), "coins,", len(jobs), "listings", flush=True)
    t0 = time.time()
    with mp.get_context("fork").Pool(4) as p:
        parts = p.map(listing_frame, jobs, chunksize=4)
    panel = pd.concat([x for x in parts if len(x)])
    panel.index.name = "time"
    assert panel.index.max() < lib.CUT
    month = panel.index.strftime("%Y-%m")
    for name in ("top40", "top100", "top250"):
        mem = {m: set(v) for m, v in lib.members(name).items()}
        panel[name] = [s in mem.get(m, ()) for s, m in zip(panel["sym"], month, strict=True)]
    panel = panel.sort_values(["sym", "listing", "bar"], kind="stable")
    panel.to_parquet(f)
    print(f"panel {panel.shape} in {time.time() - t0:.0f}s -> {f}", flush=True)
    return panel


if __name__ == "__main__":
    build()
