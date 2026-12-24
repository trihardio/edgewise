"""Shared pieces of lab nq_day: the 5-minute session grid, costs and statistics.

Grid: one row a session (New York date of its 17:00 end), 276 five-minute bars from 18:00 the evening before.
Bar B0 = 186 opens 09:30, bar 263 closes 16:00, bar 264 opens 16:00. Fills are always the open of a later bar.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
D = HERE / "data"
RAW = ROOT / "data/cache/lit_amd/raw"
B0, NB = 186, 276
# price units a side: one tick of slippage plus $0.62 commission and fees of the micro contract
COST = {"NQ": 0.25 + 0.62 / 2, "ES": 0.25 + 0.62 / 5, "RTY": 0.10 + 0.62 / 5, "DOW": 1.0 + 0.62 / 0.5}


def expiry_weeks(y0=2016, y1=2028):
    out = set()
    for y in range(y0, y1):
        for m in (3, 6, 9, 12):
            d = pd.Timestamp(y, m, 1)
            f = d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
            out |= {(f - pd.Timedelta(days=4 - k)).normalize() for k in range(5)}
    return out


def build(tag: str, files: list[Path], out: Path) -> None:
    parts = []
    for f in files:
        d = pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume"])
        t = pd.DatetimeIndex(d["time"]).tz_convert("America/New_York")
        shifted = (t.tz_localize(None) + pd.Timedelta(hours=6))
        day = shifted.normalize()
        k = ((shifted - day) // pd.Timedelta(minutes=5)).to_numpy()
        d["pv"] = (d.high + d.low + d.close) / 3 * d.volume
        g = d.assign(day=day, k=k).groupby(["day", "k"], sort=True)
        parts.append(g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
                           volume=("volume", "sum"), pv=("pv", "sum")).reset_index())
    a = pd.concat(parts).drop_duplicates(["day", "k"]).query("k < @NB")
    days = pd.DatetimeIndex(sorted(a.day.unique()))
    i = days.get_indexer(a.day)
    z = {"days": days.to_numpy().astype("datetime64[D]")}
    for c in ("open", "high", "low", "close", "volume", "pv"):
        m = np.full((len(days), NB), np.nan)
        m[i, a.k.to_numpy()] = a[c].to_numpy(float)
        z[c] = m
    np.savez_compressed(out, **z)
    print(tag, len(days), days[0].date(), days[-1].date())


class G:
    """Grid of one market. Holds only sessions with a complete regular day (at least 75 of 78 bars)."""

    def __init__(self, tag, a=None, b=None, path=None):
        z = np.load(path or D / f"grid_{tag}.npz")
        days = pd.DatetimeIndex(z["days"])
        n = (~np.isnan(z["close"][:, B0:B0 + 78])).sum(1)
        ok = (n >= 75) & (days.weekday < 5)
        if a:
            ok &= days >= a
        if b:
            ok &= days < b
        self.tag, self.days = tag, days[ok]
        pos = np.flatnonzero(ok)
        traded = np.cumsum((~np.isnan(z["close"][:, B0:B0 + 6])).any(1))      # sessions, half days too, that opened at 09:30
        self.after_full = np.r_[False, np.diff(traded[pos]) == 1]              # the session before this one was a full one
        for c in ("open", "high", "low", "close", "volume", "pv"):
            setattr(self, c, z[c][ok])
        self.cost = COST[tag]


def stats(r: pd.Series) -> dict:
    r = r.dropna()
    y = (r.index[-1] - r.index[0]).days / 365.25
    eq = (1 + r).cumprod()
    act = r[r != 0]
    return dict(cagr=round((eq.iloc[-1] ** (1 / y) - 1) * 100, 2), sharpe=round(r.mean() / r.std() * 252 ** .5, 2),
                vol=round(r.std() * 252 ** .5 * 100, 1), dd=round((eq / eq.cummax() - 1).min() * 100, 1),
                green=round((act > 0).mean() * 100, 1), days=len(act), worst=round(r.min() * 100, 2))


def by_year(r: pd.Series) -> str:
    return " ".join(f"{y % 100}:{((1 + g).prod() - 1) * 100:+.1f}" for y, g in r.groupby(r.index.year))


if __name__ == "__main__":
    import sys
    for tag in sys.argv[1:]:
        if tag in ("NQ", "ES"):
            build(tag, [RAW / f"{tag}_1m_{y}.parquet" for y in range(2017, 2027)], D / f"grid_{tag}.npz")
        else:
            build(tag, [D / f"{tag}_5m_{y}.parquet" for y in range(2017, 2027)], D / f"grid_{tag}.npz")
