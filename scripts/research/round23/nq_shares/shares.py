"""QQQ and SPY in the shape of round 22's grid, so that its frozen pieces (nb.py, system.py) run on shares untouched.

Grid row = New York date; 5-minute bars counted from 18:00 the evening before (bar 186 opens 09:30, bar 264 opens 16:00). The 16:00-20:00 bars of a day stand at 264 to 311, so NB is 312 here.
Dividends: the price falls by the payment on the ex-day and that is no loss, so yesterday's close is lowered by it and a long night keeps 85% of it (15% withheld).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
D = HERE / "data"
R22 = HERE.parents[1] / "round22" / "nq_day"
sys.path.insert(0, str(R22))
import lib
import nb
import system

KEEP = .85
# SEC fee on sales in dollars per million, from its start date (SEC fee rate advisories), and FINRA's activity fee per share sold
SEC = pd.Series({"2016-01-01": 21.8, "2017-07-04": 23.1, "2018-05-22": 13.0, "2019-04-16": 20.7, "2020-02-18": 22.1, "2021-02-25": 5.1, "2022-05-14": 22.9, "2023-02-27": 8.0,
                 "2024-05-22": 27.8, "2025-05-14": 0.0, "2026-04-04": 20.6})
SEC.index = pd.DatetimeIndex(SEC.index)
TAF = .000195
TAGS = {"NQ": "QQQ", "ES": "SPY"}


def sec(days):
    return SEC.reindex(SEC.index.union(days)).ffill().reindex(days).to_numpy() / 1e6


def dividends(sym):
    d = pd.read_parquet(D / "yh" / f"{sym}_1d.parquet").Dividends
    d.index = pd.DatetimeIndex(d.index.date)
    return d[d > 0]


def build(sym, files):
    parts = []
    for f in files:
        d = pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume"])
        t = pd.DatetimeIndex(d.time).tz_convert("America/New_York").tz_localize(None)
        day = t.normalize()
        k = ((t - day) // pd.Timedelta(minutes=5)).to_numpy() + 72       # bars from 18:00 the evening before
        ok = (k >= 72) & (k < 312)
        m5 = (((t - day) // pd.Timedelta(minutes=1)) % 5).to_numpy()
        d["o1"] = np.where(m5 == 1, d.open, np.nan) if (m5 % 5 != 0).any() else np.nan      # the price one minute later, only from one-minute files
        d["pv"] = (d.high + d.low + d.close) / 3 * d.volume
        g = d.assign(day=day, k=k)[ok].groupby(["day", "k"], sort=True)
        parts.append(g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"), pv=("pv", "sum"), open1=("o1", "first")).reset_index())
    a = pd.concat(parts).drop_duplicates(["day", "k"], keep="last")
    days = pd.DatetimeIndex(sorted(a.day.unique()))
    i = days.get_indexer(a.day)
    z = {"days": days.to_numpy().astype("datetime64[D]")}
    for c in ("open", "high", "low", "close", "volume", "pv", "open1"):
        m = np.full((len(days), 312), np.nan)
        m[i, a.k.to_numpy()] = a[c].to_numpy(float)
        z[c] = m
    np.savez_compressed(D / f"grid_{sym}.npz", **z)
    print(sym, len(days), days[0].date(), days[-1].date())


def market(tag, a=None, b=None, minute_late=False):
    """P of one fund with its dividends in place of the contract change. Cost is filled in by the caller."""
    sym = TAGS.get(tag, tag)
    lib.COST[tag] = .01
    lib.NB = 312
    g = lib.G(tag, a, b, path=D / f"grid_{sym}.npz")
    dv = dividends(sym).reindex(g.days).fillna(0).to_numpy()
    prev = np.r_[np.nan, g.close[:-1, lib.B0 + 77]]
    f = np.nan_to_num(1 - dv / prev, nan=1.0)
    nb.factor = lambda *_: f
    p = nb.P(g)
    p.div = dv
    y = pd.read_parquet(D / "yh" / f"{sym}_1d.parquet").Close if (D / "yh" / f"{sym}_1d.parquet").exists() else None
    if y is not None: y.index = pd.DatetimeIndex(y.index.date); c = y.reindex(g.days).to_numpy(); p.moc = np.where(np.abs(c / p.x[:, 77] - 1) < .01, c, p.x[:, 77])      # the official closing price = the closing auction
    if minute_late:                                                  # orders filled at the price one minute after the check
        z = np.load(D / f"grid_{sym}.npz"); o1 = z["open1"][pd.DatetimeIndex(z["days"]).get_indexer(g.days)][:, lib.B0:lib.B0 + 78]
        p.fill = p.fill.copy(); p.fill[:, :78] = np.where(np.isnan(o1), p.fill[:, :78], o1)
    return p


if __name__ == "__main__":
    for s in sys.argv[1:]:
        fs = sorted(D.glob(f"{s}_1m_*.parquet"))
        have = {f.stem[-4:] for f in fs}
        build(s, fs + [f for f in sorted(D.glob(f"{s}_5m_*.parquet")) if f.stem[-4:] not in have])
