"""Trend on major coins on paper, beside the Crypto Flow Book (round 18 sleeves lab; Rassam's yes 2026-12-22, D-217).

UNPASSED: tested on its design years only (2020-09 to 2023-12), with no sealed look, because the daily-trend family has
read every later year. The rule is `scripts/research/round18/sleeves/trend.py`, long/flat, copied into `weights` and not
changed (tests/test_trend_book.py runs both on the same bars); frozen in FREEZE_trend.md beside it:
- Signal, on closed UTC days: the mean sign of the return over three lookbacks, below zero = flat.
- The average of six books: BTC+ETH, the top 10 and the top 30 coins by 30-day median volume, on 7/14/28 and 28/60/120 days.
- Each coin sized to its share of a 20% yearly volatility book, at most 1x gross, spread over 3 daily tranches.

Costs, funding, the once-a-day rebalance and the 15% drawdown stop are the Flow Book's own code, on its own 100,000 USDT
account in `trend_book.json`. It also stops for good if it is at or below its start from its 180th paper day on.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgewise.forwardtest import flow_book as fb

RULE, FILE = "crypto-trend-majors", "trend_book.json"
CORE = ["BTCUSDT", "ETHUSDT"]
TOPS, LOOKBACKS = (10, 30), ((7, 14, 28), (28, 60, 120))
TARGET, RHO, TRANCHES = 0.20, 0.6, 3
DAYS = 130           # daily bars of a held coin: 120 back, 3 tranches and today's open bar
JUDGE = 180
TESTED = {"sharpe": 1.27, "year_pct": 13.6, "max_drawdown_pct": 13.4, "window": "2020-09 to 2023-12, design years only"}


def weights(close: pd.DataFrame, rank: pd.DataFrame, age: pd.DataFrame) -> pd.DataFrame:
    """Target weights by UTC day x coin. Row d uses days up to and including d and is held from the next 00:00."""
    vol = np.log(close).diff().rolling(30, min_periods=20).std() * np.sqrt(365)
    books = []
    for u in [close.columns.isin(CORE) & close.notna()] + [rank <= top for top in TOPS]:
        for lbs in LOOKBACKS:
            s = (sum(np.sign(close / close.shift(n) - 1) for n in lbs) / len(lbs)).clip(lower=0)
            ok = u & s.notna() & vol.notna() & (age >= fb.MIN_AGE)
            n = ok.sum(axis=1).clip(lower=1)
            w = (s * TARGET / vol).where(ok).div(n * np.sqrt((1 + RHO * (n - 1)) / n), axis=0).fillna(0)
            books.append(w.div(w.abs().sum(axis=1).clip(lower=1), axis=0).rolling(TRANCHES).mean())
    return sum(books) / len(books)


def target(now: float) -> pd.Series:
    """Today's target weights, from days closed before today's 00:00 UTC."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    close, qv, _ = fb.bars(fb.coins(), today)  # every coin is ranked; only the ones held need the long history
    rank = qv.rolling(30, min_periods=15).median().rank(axis=1, ascending=False)
    age = close.notna().cumsum().where(close.notna())
    need = sorted(set(CORE) | set(rank.columns[(rank.tail(TRANCHES) <= max(TOPS)).any()]))
    long, _, _ = fb.bars(need, today, DAYS, need=1.0)
    same = lambda d: d.reindex(index=long.index, columns=long.columns)
    w = weights(long, same(rank), same(age)).iloc[-1]
    return w[w.abs() > 1e-9]


def tick(now: float | None = None) -> None:
    fb.tick(now, FILE, target, JUDGE)


def status() -> dict[str, Any]:
    return fb.status(FILE, RULE, TESTED) | {"passed": False}
