"""Market regime, one number a session: +1 bull, 0 mixed, -1 bear (round 14, D-188).

    bull : index close > SMA200 and SMA50 > SMA200
    bear : index close < SMA200 and SMA50 < SMA200
    mixed: anything else. NaN in the first 200 sessions (no SMA200 yet), which a rule reads as false.

Index: IHSG (IDX:COMPOSITE) for "idx", Binance spot BTCUSDT daily for "crypto". The same definition labels history in
`scripts/research/round14/regimes.py`, so a live rule reads the regime its research used.

No lookahead, the same timing as `breadth`: a daily bar reads its own session (the index has closed when the bar
closes; fills are at the next open), an intraday bar reads the last session dated before its own day.
DSL: `regime("idx") < 0` = IDX in bear, `regime("crypto") > 0` = BTC in bull.
"""

from __future__ import annotations

import time

import numpy as np
import pandas as pd

INDEX = {"idx": "IDX:COMPOSITE", "crypto": "BINANCE:BTCUSDT"}
TZ = {"idx": "Asia/Jakarta", "crypto": "UTC"}
START = {"idx": "2000-01-01", "crypto": "2017-08-17"}  # as scripts/research/round14/regimes.py
STALE_DAYS = 5  # an intraday bar reads the session before it only if that session is at most this old
FAST_DAYS, FAST_CUT = 30, -0.15  # round 14.5 B (D-190): BTC 30-day return below -15%, chosen on 2020-21 data only
_MEMO: dict[str, tuple[pd.Series, float]] = {}


def label(close: pd.Series) -> pd.Series:
    """+1 / 0 / -1 per session from closes up to that session; NaN before the SMA200 exists."""
    s50, s200 = close.rolling(50).mean(), close.rolling(200).mean()
    out = pd.Series(np.where((close > s200) & (s50 > s200), 1.0, np.where((close < s200) & (s50 < s200), -1.0, 0.0)),
                    index=close.index)
    return out.where(s200.notna())


def _days(index: pd.DatetimeIndex, market: str) -> pd.DatetimeIndex:
    stamps = index if index.tz is not None else index.tz_localize("UTC")  # stored times are UTC
    return stamps.tz_convert(TZ[market]).normalize().tz_localize(None)


def fast_bear(close: pd.Series) -> pd.Series:
    """1.0 where the close is more than 15% below the close FAST_DAYS sessions earlier, else 0.0; NaN for the first
    FAST_DAYS. Round 14.5 B (D-190): BTC's lagging SMA200 label replaced, for the bot's swing longs, by this one."""
    prev = close.shift(FAST_DAYS)
    return (close / prev - 1 < FAST_CUT).astype(float).where(prev.notna())


def _closes(market: str) -> pd.Series:
    """The index's daily closes by local session date. Reloaded after 10 minutes."""
    hit = _MEMO.get(market)
    if hit and time.monotonic() - hit[1] < 600:
        return hit[0]
    from edgewise.data.market import load_ohlcv

    bars = load_ohlcv(INDEX[market], "1d", START[market])
    close = bars["close"].astype(float)
    close.index = _days(bars.index, market)
    close = close[~close.index.duplicated(keep="last")]
    _MEMO[market] = (close, time.monotonic())
    return close


def table(market: str) -> pd.Series:
    """The regime of every session of the market's index, by local session date."""
    return label(_closes(market))


def fast_bear_now(market: str = "crypto", now: pd.Timestamp | None = None, close: pd.Series | None = None) -> bool:
    """True while `fast_bear` holds on the last session dated before today (today's candle is still forming). No
    reading, or one older than STALE_DAYS: False (no gate). `close`: session-dated closes (tests)."""
    lab = fast_bear(_closes(market) if close is None else close)
    today = (now or pd.Timestamp.now(tz="UTC")).tz_convert(TZ[market]).normalize().tz_localize(None)
    lab = lab[lab.index < today].dropna()
    return bool(len(lab) and (today - lab.index[-1]).days <= STALE_DAYS and lab.iloc[-1] == 1.0)


def _offline(market: str, first: pd.Timestamp) -> pd.Series:
    from edgewise.data.market import synthetic

    # shortcut: 5,000 offline sessions from 400 days before the frame cover the tests and demos; later bars read NaN
    start = (first.tz_localize(None) if first.tz is not None else first) - pd.Timedelta(days=400)
    bars = synthetic(f"regime-{market}", "1d", n=5_000, start=str(start.date()))
    lab = label(bars["close"].astype(float))
    lab.index = _days(bars.index, market)
    return lab


def for_bars(df: pd.DataFrame, market: str = "idx", source: pd.Series | None = None) -> pd.Series:
    """The regime aligned to `df`'s bars. `source`: a session-dated label series (tests); default `table(market)`, or
    an offline index path for synthetic or unnamed bars (tests, demos), as `btc()` does."""
    if market not in INDEX:
        raise ValueError(f"regime({market!r}): use 'idx' or 'crypto'")
    if df.empty:
        return pd.Series(np.nan, index=df.index, dtype=float)
    if source is None:
        sym = str(df.attrs.get("symbol") or "").upper()
        source = _offline(market, df.index[0]) if not sym or sym.startswith("SYNTH:") else table(market)
    lab = source
    days = _days(df.index, market)
    step = pd.Series(df.index).diff().median()
    if pd.isna(step) or step >= pd.Timedelta(hours=20):
        vals = lab.reindex(days).to_numpy()  # daily bars: this session, known at its close
    else:
        pos = lab.index.searchsorted(days, side="left") - 1  # intraday bars: the last session dated before the bar's day
        prior = np.maximum(pos, 0)
        fresh = (days.to_numpy() - lab.index.to_numpy()[prior]) <= np.timedelta64(STALE_DAYS, "D")
        vals = np.where((pos >= 0) & fresh, lab.to_numpy()[prior], np.nan)
    return pd.Series(vals, index=df.index, dtype=float)
