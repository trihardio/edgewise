"""Read the phase 2 panel the way the tests should. Import with the folder on sys.path:

  import sys; sys.path.insert(0, ".../scripts/research/round16/p2_data"); import panel
  df = panel.load("SOLUSDT", "15m")            # Binance bars, cut at the first and last traded bar
  panel.members("2024-03", "41-100")           # [(exchange, symbol)] ranked on bars before 2024-03-01
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def universe() -> pd.DataFrame:
    return pd.read_csv(HERE / "universe.csv", parse_dates=["first_traded_bar", "last_traded_bar"])


@lru_cache(maxsize=1)
def ranks() -> pd.DataFrame:
    return pd.read_parquet(HERE / "pit_rank.parquet")


def load(symbol: str, interval: str = "1h", exchange: str | None = None, trim: bool = True) -> pd.DataFrame:
    """Bars of one series. exchange defaults to the row the tests use (use_series). trim cuts the flat zero-volume tail that
    the archive writes after a delisting (and anything before the first traded bar)."""
    u = universe()
    rows = u[(u.symbol == symbol) & u.use_series & ~u.not_a_coin] if exchange is None else u[(u.symbol == symbol) & (u.exchange == exchange)]
    if rows.empty:
        raise KeyError(f"{symbol}: no series to use in universe.csv")
    r = rows.iloc[0]
    df = pd.read_parquet(HERE / r.exchange / interval / f"{symbol}.parquet")
    if trim:  # first/last_traded_bar are 1h open times; a 15m series runs to the end of that hour
        df = df[(df.index >= r.first_traded_bar) & (df.index < r.last_traded_bar + pd.Timedelta(hours=1))]
    return df


def members(month: str, tier: str) -> list[tuple[str, str]]:
    """Coins in a liquidity tier ('1-40', '41-100', '101-250', '251+') as of the first day of `month`, on earlier bars only."""
    r = ranks()
    x = r[(r.month == pd.Timestamp(month + "-01", tz="UTC")) & (r.tier == tier)]
    return list(zip(x.exchange, x.symbol))
