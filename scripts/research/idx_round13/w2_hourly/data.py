"""W2 data layer: hourly bars from both sources, session roles, daily aggregates, point-in-time universe.

Sources (fixed in PREREG.md):
- live: the app's hourly cache, `load_ohlcv("IDX:CODE", "1h", "2024-12-03", "2026-11-28")` (key cached for 838 stocks).
- kaggle: `kaggle_bars.hourly(code)` 2020-04-16 .. 2023-01-06 (pandemic hours, 6 bars a day, closing print at 15:00).
Daily value traded for the universe: the app's daily cache (`load_ohlcv(.., "1d", "2009-01-01", "2026-11-28")`),
close x volume; a stock missing there falls back to the sum of its own hourly close x volume (flagged).
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "research" / "idx_round13"))
import kaggle_bars as kb  # noqa: E402
from edgewise.data.market import load_ohlcv  # noqa: E402

OUT = ROOT / "data" / "results" / "research" / "idx_round13" / "w2_hourly"
CACHE = OUT / "cache"
TZ = "Asia/Jakarta"
LIVE = ("2024-12-03", "2026-11-28")
# windows (PREREG.md): design A = live cache, design B = Kaggle to 2021-10-31, holdout = Kaggle 2021-11-01 on
WINDOWS = {"A": ("2024-12-03", "2026-11-28"), "B": ("2020-04-16", "2021-11-01"), "H": ("2021-11-01", "2023-01-07")}
CLOSE_HOUR = {"live": 16, "kaggle": 15}  # the closing-auction bar's hour in each clock


def source_of(window: str) -> str:
    return "live" if window == "A" else "kaggle"


def live_codes() -> list[str]:
    import hashlib
    import re
    files = {p.name for p in (ROOT / "data" / "cache").glob("IDX-*_1h_*.csv")}
    out = []
    for f in files:
        code = re.match(r"IDX-([A-Z0-9]+)_1h_", f).group(1)
        k = hashlib.md5(f"IDX:{code}|1h|{LIVE[0]}|{LIVE[1]}".encode()).hexdigest()[:12]
        if f == f"IDX-{code}_1h_{k}.csv":
            out.append(code)
    return sorted(set(out) - {"COMPOSITE"})


def raw_bars(code: str, source: str) -> pd.DataFrame | None:
    try:
        if source == "live":
            df = load_ohlcv(f"IDX:{code}", "1h", LIVE[0], LIVE[1])
        else:
            df = kb.hourly(code)
    except Exception:
        return None
    if df is None or df.empty:
        return None
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    df = df[(df[["open", "high", "low", "close"]] > 0).all(axis=1)]
    return df[~df.index.duplicated()].sort_index()


def annotate(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """Session roles, worded session-relative so both clocks read the same:
    first = the day's first bar (09:00, the opening auction plus the first hour);
    auction = the day's closing-auction bar (hour 15 in the Kaggle clock, 16 in the live clock);
    lastc = the last continuous-trading bar before the auction (14:00 Kaggle, 15:00 live);
    s1end = the last bar of session 1 (the last bar with hour < 12); s2first = the first bar with hour >= 13.
    day / dayn: the trading day and its running number; pos = the bar's number within its day."""
    loc = df.index.tz_convert(TZ)
    out = df.copy()
    hr = loc.hour
    day = loc.normalize().tz_localize(None)
    out["hour"] = hr
    out["day"] = day
    codes, uniq = pd.factorize(day)
    out["dayn"] = codes
    out["pos"] = out.groupby("dayn").cumcount()
    out["first"] = out["pos"] == 0
    out["auction"] = hr == CLOSE_HOUR[source]
    out["lastc"] = hr == CLOSE_HOUR[source] - 1
    s1 = hr < 12
    last_s1 = out[s1].groupby("dayn")["pos"].transform("max")
    out["s1end"] = False
    out.loc[last_s1.index, "s1end"] = out.loc[last_s1.index, "pos"] == last_s1
    s2 = hr >= 13
    first_s2 = out[s2].groupby("dayn")["pos"].transform("min")
    out["s2first"] = False
    out.loc[first_s2.index, "s2first"] = out.loc[first_s2.index, "pos"] == first_s2
    return out


def daily_from(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("day")
    d = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                      "close": g["close"].last(), "value_h": (df["close"] * df["volume"]).groupby(df["day"]).sum()})
    pc = d["close"].shift(1)
    tr = pd.concat([d["high"] - d["low"], (d["high"] - pc).abs(), (d["low"] - pc).abs()], axis=1).max(axis=1)
    d["atr_pct"] = (tr / d["close"]).rolling(14, min_periods=10).mean() * 100  # known at the day's close
    return d


@lru_cache(maxsize=None)
def app_daily_value(code: str) -> pd.Series | None:
    import hashlib
    k = hashlib.md5(f"IDX:{code}|1d|2009-01-01|2026-11-28".encode()).hexdigest()[:12]
    if not (ROOT / "data" / "cache" / f"IDX-{code}_1d_{k}.csv").exists():
        return None  # cache only: never fetch
    try:
        d = load_ohlcv(f"IDX:{code}", "1d", "2009-01-01", "2026-11-28")
    except Exception:
        return None
    if d is None or d.empty:
        return None
    v = d["close"] * d["volume"]
    v.index = v.index.tz_convert(TZ).normalize().tz_localize(None) if v.index.tz is not None else v.index.normalize()
    return v[~v.index.duplicated()]


def tick(p):
    p = np.asarray(p, float)
    return np.where(p < 200, 1, np.where(p < 500, 2, np.where(p < 2000, 5, np.where(p < 5000, 10, 25)))).astype(float)


def floor_tick(p):
    t = tick(p)
    return np.floor(np.asarray(p, float) / t + 1e-9) * t


def ceil_tick(p):
    t = tick(p)
    return np.ceil(np.asarray(p, float) / t - 1e-9) * t


def bands(day: pd.Timestamp, ref: float) -> tuple[float, float]:
    """ARA and ARB prices from the reference (previous close), by date regime (PREREG.md, dated sources there)."""
    ara = 0.35 if ref <= 200 else 0.25 if ref <= 5000 else 0.20
    if day < pd.Timestamp("2023-06-05"):
        arb = 0.07  # pandemic asymmetric ARB, from March 2020 (Bisnis 2022-06-17, 2023-08-14)
    elif day < pd.Timestamp("2023-09-04"):
        arb, ara = 0.15, 0.15
    elif day < pd.Timestamp("2025-04-08"):
        arb = ara  # symmetric since 2023-09-04 (Bareksa 2023-08-31)
    elif day < pd.Timestamp("2026-10-19"):
        arb = 0.15  # vault IDX.md: uniform 15% from 2025-04-08 (single source)
    else:
        arb = 0.07  # Kep-00157/BEI/10-2026
    return float(floor_tick(ref * (1 + ara))), float(ceil_tick(ref * (1 - arb)))
