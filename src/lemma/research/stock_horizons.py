"""IDX stock forecasts over days to years: which group a stock belongs to, and the signals read beside `brief.horizons.signals`.

The study (scripts/research/horizons/idx_stocks.py) and the app call the same functions. Every value uses closes up to its own row.

    panel(long)               wide frames from the exchange's daily summaries, adjusted for splits and rights
    family_of(...)            the group whose fitted numbers in config/horizons/idx_stock.json apply
    extra_signals(m, ihsg)    signals that need the whole market or the exchange's foreign and value columns
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LAYOUT = "vol"
FLOOR = 55  # rupiah: Rp 50 is the regular board's lowest price, so a stock there cannot fall further
MIN_DAY = 0.005  # least daily move assumed: a stock that sat still for weeks would otherwise get a range of no width
EXTRA = ("r1d", "r1w", "hi52", "rank6", "fnet20", "vchg")
MARKET = ("ih200", "ih1m", "breadth50")


def panel(long: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """`long`: date, code, prev, close, volume, value, fbuy, fsell. Same adjustment as `brief.data.official_panel`."""
    w = {f: long.pivot(index="date", columns="code", values=f).astype(float) for f in ("prev", "close", "volume", "value", "fbuy", "fsell")}
    raw = w["close"].where(w["close"] > 0)
    f = w["prev"].where(w["prev"] > 0) / raw.ffill().shift(1)
    f = f.where((f - 1).abs() > 1e-6, 1.0).fillna(1.0)
    adj = f.iloc[::-1].cumprod().iloc[::-1].shift(-1).fillna(1.0)
    return {"x": np.log(raw * adj), "raw": raw, "traded": w["volume"] > 0, "value": w["value"].where(raw.notna()),
            "fnet": ((w["fbuy"] - w["fsell"]) * raw).where(raw.notna())}


def active(traded: pd.DataFrame) -> pd.DataFrame:
    """Traded that day and on at least 5 of the last 20 sessions."""
    return traded & (traded.rolling(20, min_periods=20).sum() >= 5)


def floored(parts: pd.DataFrame) -> pd.DataFrame:
    """`brief.horizons.parts` of a stock with the least daily move applied; use it before `brief.horizons.sigma` and `family_of`."""
    c = ["fast", "medium", "slow", "all"]
    return parts.assign(**parts[c].clip(lower=MIN_DAY ** 2))


def family_of(value, close, day_vol, layout: str = LAYOUT) -> np.ndarray:
    """`value`: median rupiah traded a day over 60 sessions; `close`: the unadjusted price; `day_vol`: root of the slow daily variance."""
    value, close, day_vol = np.atleast_1d(value).astype(float), np.atleast_1d(close), np.atleast_1d(day_vol)
    if layout == "one":
        return np.full(len(value), "all", dtype=object)
    if layout == "vol":
        return np.array(["calm", "middle", "wild"], dtype=object)[np.digitize(day_vol, (0.025, 0.04))]
    out = np.array(["small", "mid", "large"], dtype=object)[np.digitize(np.nan_to_num(value), (1e9, 20e9))]
    if layout == "liq_floor":
        out[close <= FLOOR] = "floor"
    return out


def extra_signals(m: dict[str, pd.DataFrame], ihsg: pd.Series) -> dict[str, pd.DataFrame | pd.Series]:
    x, on = m["x"], active(m["traded"])
    day = np.sqrt((x.diff() ** 2).ewm(halflife=756, min_periods=120).mean())
    value = m["value"].fillna(0)
    ix = np.log(ihsg.astype(float))
    ix = ix.reindex(ix.index.union(x.index)).ffill().reindex(x.index)
    iday = np.sqrt((ix.diff() ** 2).ewm(halflife=756, min_periods=120).mean())
    ma50 = x.rolling(50, min_periods=50).mean()
    out = {"r1d": x.diff() / day, "r1w": x.diff(5) / (day * 5 ** .5),
           "hi52": (x - x.rolling(250, min_periods=120).max()) / (day * 250 ** .5),
           "rank6": x.diff(126).where(on).rank(axis=1, pct=True),
           "fnet20": m["fnet"].fillna(0).rolling(20).sum() / value.rolling(20).sum().where(lambda v: v > 0),
           "vchg": np.log((value.rolling(20).mean() + 1e6) / (value.rolling(120).mean() + 1e6)),
           "ih200": (ix - ix.rolling(200).mean()) / (iday * 200 ** .5), "ih1m": ix.diff(21) / (iday * 21 ** .5),
           "breadth50": ((x > ma50) & on).sum(axis=1) / (ma50.notna() & on).sum(axis=1).replace(0, np.nan)}
    return {k: v.clip(-6, 6) for k, v in out.items()}
