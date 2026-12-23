"""Foreign investors' net buying per IDX stock, for the DSL functions `foreign_net(n)` and `foreign_buy_days(n)`.

Why it exists (vault: 2026-11-26 Four new IDX ideas, event study): of four new long-only ideas tested on IDX, only
"foreign accumulation" cleared the bar set in advance: foreign net buying of at least 5% of the stock's traded value
over 20 sessions, on at least 12 of those sessions, with the close above the 50-session average. A stock's own bars
cannot show who bought, so strategies read it here.

Source: the exchange's daily stock summary (www.idx.id), already on disk for the Brief (`brief.data.official_panel`):
foreign buy and sell in SHARES per stock per session. Value = (buy - sell) x that session's unadjusted close, the same
proxy the Brief uses. History starts 2021-11-23.

No lookahead: the exchange publishes a session's foreign figures after that session's close. A daily bar reads its own
session (the fill is at the next open). An intraday bar reads the sessions before its own day. Sessions the table does
not have read NaN, which a rule treats as false: stale or missing data blocks entries instead of inventing them.
The stock is taken from `df.attrs["symbol"]`, set by `data.market.load_ohlcv`; bars without it read NaN.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

TZ = "Asia/Jakarta"
STALE_DAYS = 5  # an intraday bar reads the session before it only if that row is at most this old (a long weekend)


_held: dict[str, pd.DataFrame] | None = None


def hold(t: dict[str, pd.DataFrame] | None) -> None:
    """Use tables that were already read (research/stock.py maps them from a file) instead of reading the exchange's again."""
    global _held
    _held = t


def table() -> dict[str, pd.DataFrame] | None:
    """{'net': session x ticker foreign net buy in rupiah, 'value': traded value in rupiah}, or None when the exchange
    summaries are not on disk."""
    return _held if _held is not None else _read()


@lru_cache(maxsize=1)
def _read() -> dict[str, pd.DataFrame] | None:
    from lemma.brief import data as bd

    p = bd.official_panel()
    if p is None or "fbuy" not in p or "fsell" not in p:
        return None
    net = (p["fbuy"] - p["fsell"]) * p["raw_close"]
    return {"net": net, "value": p["value"].reindex_like(net)}


def series(ticker: str, kind: str, n: int, source: dict[str, pd.DataFrame] | None = None) -> pd.Series | None:
    """One value per session for `ticker`. kind 'share': foreign net buy over the last n sessions as a fraction of the
    traded value over the same sessions (-1 to 1). kind 'days': how many of the last n sessions had foreign net buying."""
    t = table() if source is None else source
    if t is None or ticker not in t["net"].columns:
        return None
    net, val = t["net"][ticker], t["value"][ticker]
    if kind == "share":
        total = val.rolling(n, min_periods=n).sum()
        return net.rolling(n, min_periods=n).sum() / total.where(total > 0)
    if kind == "days":
        return (net > 0).astype(float).where(net.notna()).rolling(n, min_periods=n).sum()
    raise ValueError(f"foreign: unknown kind '{kind}'")


def for_bars(df: pd.DataFrame, kind: str, n: int = 20, source: dict[str, pd.DataFrame] | None = None) -> pd.Series:
    """`series` aligned to `df`'s bars (see the module docstring for the timing). NaN where there is no reading."""
    nan = pd.Series(np.nan, index=df.index, dtype=float)
    prefix, _, ticker = str(df.attrs.get("symbol") or "").upper().rpartition(":")
    if df.empty or prefix != "IDX" or not 1 <= int(n) <= 250:
        return nan
    s = series(ticker, kind, int(n), source)
    if s is None:
        return nan
    s = s.dropna()
    if s.empty:
        return nan
    idx = df.index if df.index.tz is None else df.index.tz_convert(TZ).tz_localize(None)
    days = idx.normalize()
    step = pd.Series(df.index).diff().median()
    if pd.isna(step) or step >= pd.Timedelta(hours=20):
        vals = s.reindex(days).to_numpy()  # daily bars: this session, published after its close
    else:
        pos = s.index.searchsorted(days, side="left") - 1  # intraday bars: the last session dated before the bar's day
        prior = np.maximum(pos, 0)
        fresh = (days.to_numpy() - s.index.to_numpy()[prior]) <= np.timedelta64(STALE_DAYS, "D")
        vals = np.where((pos >= 0) & fresh, s.to_numpy()[prior], np.nan)
    return pd.Series(vals, index=df.index, dtype=float)
