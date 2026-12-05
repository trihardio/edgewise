"""Rebound search: run a strategy YAML through the real engine (r2.run_coin: batch.stock_spec + engine.run at 1x and 2x
costs) on cut bars, fork pool so the lib.py holdout patches reach the workers. Cached per spec text."""

from __future__ import annotations

import multiprocessing as mp
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

r2 = lib.r2
r2.OUT = lib.OUT / "r2cache"
r2.OUT.mkdir(exist_ok=True)
_FORK = mp.get_context("fork")
r2.ProcessPoolExecutor = lambda n: ProcessPoolExecutor(n, mp_context=_FORK)


def engine_trades(spec_path: str, coins: list[str], workers: int = 3) -> pd.DataFrame:
    """All trades (1x and 2x, column x2) of `coins`, entries 2017-08 .. 2024-06-30 (data cut), cached."""
    t = r2.all_trades(spec_path, "swing", coins, "2017-08-01", f"{lib.CUT:%Y-%m-%d}", workers=workers)
    if len(t):
        assert t["entry_time"].max() < lib.CUT and t["exit_time"].max() < lib.CUT
    return t
