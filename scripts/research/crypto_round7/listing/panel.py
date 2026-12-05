"""Panel of every spot listing episode (cut bars, 1d), with age, BTC context and the DSL-style features the searches use.

One row per (symbol, listing segment, day). A segment = bars between gaps longer than 2 days (a relisting under the same
symbol is a new listing, as in crypto_round2.segments); segments under MIN_SEG bars are kept (the engine's 50-bar floor
would drop exactly the coins that died young; `r2.MIN_SEG` is lowered to MIN_SEG in this search's engine runs).
Features read only bars up to the row's close; a window of n bars is NaN until the segment has n bars (the DSL does the
same), so `age >= n` is itself what a window feature of length n tests in the live scan.

  .venv/bin/python -I scripts/research/crypto_round7/listing/panel.py
"""

from __future__ import annotations

import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

from edgewise.ta.indicators import atr as atr_fn  # noqa: E402

MIN_SEG = 8
GAP = pd.Timedelta("2D")
PANEL = lib.OUT / "panel.parquet"
ROC_N = (1, 2, 3, 5, 7, 10, 14, 20, 30)


def _segments(d: pd.DataFrame):
    cut = [0, *np.flatnonzero(pd.Series(d.index).diff().gt(GAP).to_numpy()), len(d)]
    return [d.iloc[a:b] for a, b in pairwise(cut) if b - a >= MIN_SEG]


def build() -> pd.DataFrame:
    btc = lib.load("BTCUSDT", "1d")
    bc = btc["close"]
    b_up200 = (bc > bc.rolling(200).mean()).astype(float).where(bc.rolling(200).mean().notna())
    b_up50 = (bc > bc.rolling(50).mean()).astype(float).where(bc.rolling(50).mean().notna())
    b_roc20 = 100 * bc.pct_change(20)
    b_roc7 = 100 * bc.pct_change(7)
    b_ret1 = bc.pct_change(1)
    ctx = pd.DataFrame({"b_up200": b_up200, "b_up50": b_up50, "b_roc20": b_roc20, "b_roc7": b_roc7, "b_ret1": b_ret1,
                        "b_close": bc})
    L = lib.listings().set_index("sym")
    parts = []
    for s in L.index:
        d = lib.load(s, "1d")
        for k, seg in enumerate(_segments(d)):
            seg = seg[["open", "high", "low", "close", "volume", "quote_volume"]].copy()
            n = len(seg)
            c = seg["close"]
            f = pd.DataFrame(index=seg.index)
            f["sym"], f["seg"] = s, k
            f["age"] = np.arange(n)           # 0 = the first bar of the listing (partial day)
            f["o"], f["h"], f["l"], f["c"], f["qv"] = seg["open"], seg["high"], seg["low"], c, seg["quote_volume"]
            f["atr14"] = atr_fn(seg.assign(volume=seg["volume"]), 14).to_numpy()
            for m in ROC_N:
                f[f"roc{m}"] = 100 * c.pct_change(m)
            for m in (5, 10, 20, 30, 50):
                f[f"hh{m}"] = seg["high"].rolling(m).max()
                f[f"ll{m}"] = seg["low"].rolling(m).min()
                f[f"sma{m}"] = c.rolling(m).mean()
            f["rsi14"] = _rsi(c, 14)
            f["rvol10"] = seg["volume"] / seg["volume"].rolling(10).mean()
            f["first_open"] = seg["open"].iloc[0]
            f["run_high"] = seg["high"].cummax()          # highest high since the listing (known at the close)
            f["run_low"] = seg["low"].cummin()
            f["perp_first"] = L.loc[s, "perp_first"]
            f["has_perp"] = L.loc[s, "perp"] is not None and L.loc[s, "perp"] == L.loc[s, "perp"]
            parts.append(f)
    P = pd.concat(parts)
    for col in ctx.columns:                        # reindex, not join: a join with duplicate times reorders the rows
        P[col] = ctx[col].reindex(P.index).to_numpy()
    P.index.name = "time"
    assert P.index.max() < lib.CUT
    return P


def _rsi(c: pd.Series, n: int) -> pd.Series:
    d = c.diff()
    up, dn = d.clip(lower=0), (-d).clip(lower=0)
    ru, rd = up.ewm(alpha=1 / n, adjust=False, min_periods=n).mean(), dn.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + ru / rd.replace(0, np.nan))


def load_panel() -> pd.DataFrame:
    if not PANEL.exists():
        build().to_parquet(PANEL)
    P = pd.read_parquet(PANEL)
    assert P.index.max() < lib.CUT
    return P


if __name__ == "__main__":
    P = build()
    P.to_parquet(PANEL)
    print(P.shape, P["sym"].nunique(), "coins,", P.groupby(["sym", "seg"]).ngroups, "segments", P.index.min(), P.index.max())
