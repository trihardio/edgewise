"""ICT search, round 6: data with the holdout guard. Every frame is cut to < 2024-07-01 right after loading and asserted.

Windows (protocol: vault/30-Research/2026-12-04 Crypto strategies round 6, brute force.md):
  training   2020-01 .. 2022-06-30 (entries; the first bars are indicator warm-up)
  gap        2022-07 (31 days, the longest hold of any version here is <= 30 days)
  validation entries 2022-08-01 .. 2024-06-30
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts" / "research"))
import crypto_perp_data as perp  # noqa: E402

HOLD = pd.Timestamp("2024-07-01", tz="UTC")           # no bar from here on is ever kept
TRAIN_END = pd.Timestamp("2022-07-01", tz="UTC")      # training entries < this
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")      # validation entries >= this
START = pd.Timestamp("2020-01-01", tz="UTC")
BASE = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
TFS = {"1h": "1h", "4h": "4h"}


def _cut(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df.index < HOLD]
    assert len(df) == 0 or df.index.max() < HOLD, "holdout bar kept"
    return df


def bars(sym: str, tf: str) -> pd.DataFrame | None:
    """Perp bars (closed, traded) < 2024-07-01. 4h = four complete hourly bars; its taker share is volume weighted."""
    df = perp.load(sym, "1h")
    if df is None:
        return None
    df = _cut(df)
    if len(df) == 0:
        return None
    if tf != "1h":
        how = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum", "quote_volume": "sum"}
        buy = (df["taker"] * df["quote_volume"]).resample(tf).sum()
        out = df.resample(tf).agg(how)
        out["taker"] = buy / out["quote_volume"].where(out["quote_volume"] > 0)
        full = df["close"].resample(tf).count() == int(pd.Timedelta(tf) / pd.Timedelta("1h"))
        df = out[full]
    df = _cut(df)
    assert df.index.max() < HOLD
    return df


def members_top(n: int = 10) -> dict[str, list[str]]:
    """Point-in-time top-n perps by 30-day quote volume, per entry month (known at the month's first bar). Months < 2024-07."""
    return {m: v[:n] for m, v in perp.members(100).items() if m < f"{HOLD:%Y-%m}"}


def universe(kind: str) -> dict[str, set[str]]:
    """Per symbol, the months it may enter in. base3 = BTC, ETH, SOL whenever listed; top10 = PIT top 10 (delisted included)."""
    mem = members_top(10)
    months = sorted(mem)
    out: dict[str, set[str]] = {}
    if kind == "base3":
        for s in BASE:
            out[s] = set(months)
        return out
    for m, v in mem.items():
        for s in v:
            out.setdefault(s, set()).add(m)
    return out


def sanity(tf: str, syms: list[str]) -> pd.DataFrame:
    rows = []
    for s in syms:
        df = bars(s, tf)
        if df is None:
            continue
        y = df.index.year
        g = pd.DataFrame({"flat": (df["high"] == df["low"]), "zero_open": (df["open"] <= 0) | df["open"].isna(),
                          "zero_px": (df[["open", "high", "low", "close"]] <= 0).any(axis=1) | df[["open", "high", "low", "close"]].isna().any(axis=1),
                          "oc_eq": (df["open"] == df["close"]), "zero_vol": df["volume"] <= 0})
        step = pd.Timedelta(tf)
        gap = df.index.to_series().diff().gt(step)
        g["gap"] = gap.to_numpy()
        a = g.groupby(y).agg(["sum"])
        a.columns = [c[0] for c in a.columns]
        a["bars"] = g.groupby(y).size()
        a["sym"] = s
        rows.append(a.reset_index(names="year"))
    return pd.concat(rows)


if __name__ == "__main__":
    u = universe("top10")
    syms = sorted(set(u) | set(BASE))
    print(len(syms), "coins in the top-10 union plus BTC/ETH/SOL")
    for tf in ("1h", "4h"):
        s = sanity(tf, syms)
        t = s.groupby("year")[["bars", "flat", "zero_open", "zero_px", "oc_eq", "zero_vol", "gap"]].sum()
        t["flat_%"] = (100 * t["flat"] / t["bars"]).round(3)
        t["oc_eq_%"] = (100 * t["oc_eq"] / t["bars"]).round(2)
        print(tf)
        print(t.to_string())
