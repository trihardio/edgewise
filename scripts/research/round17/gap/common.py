"""Shared: panel, point-in-time tier and liquidity, cost a side of the pair."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H.parents[1] / "round16/p2_crypto"))
import lib  # noqa: E402

SPOT_FEE, PERP_FEE = .0010, .0005


class Panel:
    def __init__(self, mode, want):
        z = np.load(H / f"cache/{mode}.npz")
        self.syms = z["syms"].astype(str)
        self.idx = pd.DatetimeIndex(z["idx"].astype("datetime64[ns]")).tz_localize("UTC")
        for k in want.split():
            setattr(self, k, z[k])
        self.cls = np.array([lib.coin_class(s) for s in self.syms])
        self.slip = np.where(self.cls == "major", 2e-4, 1e-3)

    def side(self):
        """Taker cost of opening (or closing) a pair, both legs."""
        return SPOT_FEE + PERP_FEE + 2 * self.slip

    def tier(self):
        """0..3 = liquidity tier 1-40, 41-100, 101-250, 251+ known at the start of the month; -1 = not ranked yet."""
        r = pd.read_parquet(lib.P2D / "pit_rank.parquet")
        r = r[(r.exchange == "binance") & r.symbol.isin(self.syms)].copy()
        r["k"] = r.tier.map({"1-40": 0, "41-100": 1, "101-250": 2, "251+": 3})
        t = r.pivot(index="month", columns="symbol", values="k")
        t.index = pd.DatetimeIndex(pd.to_datetime(t.index, utc=True)).as_unit("ns")
        return t.reindex(columns=self.syms).reindex(self.idx, method="ffill", limit=24 * 31).fillna(-1).to_numpy(np.int8)


def roll_med_daily(q, days=30, minp=7):
    """Median daily quote volume of the last `days` closed UTC days, as an hourly matrix of what was known at each hour."""
    n = len(q) // 24 * 24
    d = np.nansum(q[:n].reshape(-1, 24, q.shape[1]), 1)
    d[d == 0] = np.nan
    m = pd.DataFrame(d).rolling(days, min_periods=minp).median().shift(1).to_numpy(np.float32)
    return np.repeat(m, 24, 0)
