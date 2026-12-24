"""Market breadth: the share of a market's stocks closing above their own N-day average, one value per session.

Why it exists (vault: 2026-11-26 Why known setups fail on IDX): on IDX the same long entry made about +4 to +8% net in
20 sessions when more than half of the stocks were above their 50-day average, and lost when fewer than 40% were, in
sample and out of sample. A stock's own chart cannot show that, so strategies read it with the DSL function `breadth(n)`.

The table is a local cache (`data/cache/breadth_<market>.csv`), built from free daily bars with no AI:
`make breadth` / `python -m lemma breadth`. A stocks batch rebuilds it when it is older than a day.

No lookahead: a daily bar reads its own session (every stock's close is known when the bar closes; fills are at the
next open). An intraday bar reads the session before its own. Sessions after the table's last row read NaN, which a
rule treats as false, so a stale table blocks entries instead of inventing them: rebuild it.

Limit: the universe is today's listing (delisted stocks are missing), so old values lean slightly high.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from lemma.core.files import replace_text

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache"
WINDOWS = (20, 50, 200)      # the averages a strategy may ask for
TZ = {"idx": "Asia/Jakarta"}
UNIVERSE = {"idx": "idx_all"}
MIN_STOCKS = 100             # fewer stocks with a value that day: no reading
START = "2008-01-01"         # 200 sessions of warm-up before 2009: the long-window batches (round 6, D-102) start there
STALE_DAYS = 5               # an intraday bar reads the session before it only if that row is at most this old (a long weekend)


def file(market: str = "idx") -> Path:
    return CACHE / f"breadth_{market}.csv"


def compute(closes: dict[str, pd.Series]) -> pd.DataFrame:
    """{symbol: daily closes indexed by session date} -> one row per session: `n` and `above<N>` (0 to 1) per window."""
    px = pd.DataFrame(closes).sort_index()
    out = pd.DataFrame({"n": px.notna().sum(axis=1)})
    for w in WINDOWS:
        ma = px.rolling(w, min_periods=w).mean()
        have = ma.notna() & px.notna()
        share = (px > ma).where(have).sum(axis=1) / have.sum(axis=1).where(have.sum(axis=1) >= MIN_STOCKS)
        out[f"above{w}"] = share.round(4)
    return out


def build(market: str = "idx", start: str = START) -> dict[str, Any]:
    """Download the market's daily bars (4 at a time, like a batch) and rewrite the table."""
    from lemma.backtest.batch import closed_bars, universe_rows  # late: batch imports the engine
    from lemma.data.market import load_ohlcv

    def one(sym: str) -> tuple[str, pd.Series | None]:
        try:
            df = closed_bars(load_ohlcv(sym, "1d", start), "1d", market=market)
            s = df["close"]
            s.index = df.index.tz_convert(TZ[market]).normalize().tz_localize(None)
            return sym, s[~s.index.duplicated()]
        except Exception:  # noqa: BLE001 - one stock that cannot load must not stop the table
            return sym, None

    rows = universe_rows(UNIVERSE[market])
    with ThreadPoolExecutor(4) as ex:
        got = dict(ex.map(one, [s for s, _ in rows]))
    closes = {s: v for s, v in got.items() if v is not None and len(v) >= WINDOWS[0]}
    if len(closes) < MIN_STOCKS:
        raise RuntimeError(f"breadth: only {len(closes)} of {len(rows)} stocks loaded, table not rewritten")
    table = compute(closes).dropna(subset=[f"above{WINDOWS[0]}"])
    CACHE.mkdir(parents=True, exist_ok=True)
    replace_text(file(market), table.rename_axis("date").to_csv())
    _table.cache_clear()
    last = table.iloc[-1]
    return {"file": str(file(market).relative_to(ROOT)), "stocks": len(closes), "sessions": len(table),
            "last": str(table.index[-1].date()), **{f"above{w}": float(last[f"above{w}"]) for w in WINDOWS}}


def used_by(raw: Any) -> bool:
    """True when a strategy's YAML (as loaded) calls `breadth(`: such a run needs a fresh table."""
    if isinstance(raw, str):
        return "breadth(" in raw
    if isinstance(raw, dict):
        return any(used_by(v) for v in raw.values())
    return isinstance(raw, list) and any(used_by(v) for v in raw)


def age_hours(market: str = "idx") -> float | None:
    """Hours since the table was written; None when there is none."""
    try:
        return (datetime.now(UTC).timestamp() - file(market).stat().st_mtime) / 3600
    except OSError:
        return None


def ensure(market: str = "idx", max_age_hours: float = 20.0) -> dict[str, Any] | None:
    """Rebuild the table when it is missing or older than `max_age_hours`. Returns the build summary, or None if fresh."""
    age = age_hours(market)
    return build(market) if age is None or age > max_age_hours else None


@lru_cache(maxsize=4)
def _table(path: str, mtime: float) -> pd.DataFrame:  # mtime in the key: a rebuilt file is read again
    return pd.read_csv(path, index_col="date", parse_dates=["date"]).sort_index()


def table(market: str = "idx") -> pd.DataFrame | None:
    p = file(market)
    try:
        return _table(str(p), p.stat().st_mtime)
    except (OSError, ValueError, KeyError):
        return None


def for_bars(df: pd.DataFrame, n: int = 50, market: str = "idx", source: pd.DataFrame | None = None) -> pd.Series:
    """`above<n>` aligned to `df`'s bars (see the module docstring for the timing). NaN where the table has no row."""
    if n not in WINDOWS:
        raise ValueError(f"breadth({n}): use one of {', '.join(map(str, WINDOWS))}")
    t = table(market) if source is None else source
    if t is None or df.empty:
        return pd.Series(np.nan, index=df.index)
    # bars without a timezone (the Brief's panel, the Screener's Yahoo bars) are UTC like every stored time
    stamps = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    days = stamps.tz_convert(TZ[market]).normalize().tz_localize(None)
    col = t[f"above{n}"]
    step = pd.Series(df.index).diff().median()
    if pd.isna(step) or step >= pd.Timedelta(hours=20):
        vals = col.reindex(days).to_numpy()  # daily bars: this session, known at its close
    else:
        pos = t.index.searchsorted(days, side="left") - 1  # intraday bars: the last table row dated before the bar's day
        prior = np.maximum(pos, 0)
        fresh = (days.to_numpy() - t.index.to_numpy()[prior]) <= np.timedelta64(STALE_DAYS, "D")
        vals = np.where((pos >= 0) & fresh, col.to_numpy()[prior], np.nan)
    return pd.Series(vals, index=df.index, dtype=float)
