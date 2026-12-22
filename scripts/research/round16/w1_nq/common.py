"""Shared data for round 16 W1 (NQ / ES low timeframe): bars, RTH day grid, roll weeks, regime, ADR, costs.

Reuses scripts/research/lit_amd (lib loader, sim fills, stats, round3 demo/verdict). PREREG.md binds every choice here.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIT = HERE.parents[1] / "lit_amd"
sys.path.insert(0, str(LIT))
import lib  # noqa: E402
import sim  # noqa: E402
import stats  # noqa: E402

NY = "America/New_York"
TICK = 0.25
POINT = {"NQ": 20.0, "ES": 50.0}
COMM = 2.25
DESIGN_END = pd.Timestamp("2023-01-01", tz="UTC")
NEWS = lib.ROOT / "data" / "cache" / "lit_amd" / "news_dates.json"
RTH_N = 390  # 09:30 .. 15:59
# phase 2 knobs (phase2.py sets them; defaults reproduce the research): the session clock shift in minutes from 09:30
# New York, whether CME expiry weeks are dropped and back-adjusted, and per-instrument cost functions.
SHIFT = 0
ROLL_ON = True
COST_OVERRIDE: dict = {}


def cost_side(inst: str):
    if inst in COST_OVERRIDE:
        return COST_OVERRIDE[inst]
    c = TICK + COMM / POINT[inst]  # lib.side_cost("nq") formula; ES at its own point value
    return lambda p: c


@lru_cache(maxsize=4)
def bars(inst: str) -> pd.DataFrame:
    return lib.load_lse(inst)


def third_friday(y: int, m: int) -> pd.Timestamp:
    d = pd.Timestamp(y, m, 1)
    off = (4 - d.weekday()) % 7
    return d + pd.Timedelta(days=off + 14)


def roll_dates() -> set:
    out = set()
    for y in range(2016, 2028):
        for m in (3, 6, 9, 12):
            f = third_friday(y, m)
            for k in range(5):
                out.add((f - pd.Timedelta(days=4 - k)).date())
    return out


ROLL = roll_dates()


@lru_cache(maxsize=4)
def grid(inst: str) -> dict:
    """RTH day grid: dates, positions of each RTH minute in the full frame (-1 missing), OHLCV matrices."""
    b = bars(inst)
    ny = b.index.tz_convert(NY) - pd.Timedelta(minutes=SHIFT)  # the shifted clock: the session opens at "09:30"
    mod = ny.hour * 60 + ny.minute - 570
    rth = (mod >= 0) & (mod < RTH_N)
    dts = ny.date
    pos = np.flatnonzero(rth)
    dd = pd.Index(dts[pos])
    days = pd.Index(sorted(set(dd)))
    di = days.get_indexer(dd)
    P = np.full((len(days), RTH_N), -1, dtype=np.int64)
    P[di, mod[pos]] = pos
    g = {"days": days, "P": P}
    for k in ("open", "high", "low", "close", "volume"):
        a = b[k].to_numpy(float)
        M = np.full(P.shape, np.nan)
        ok = P >= 0
        M[ok] = a[P[ok]]
        g[k] = M
    # day stats (RTH)
    g["O"] =np.where(~np.isnan(g["open"][:, 0]), g["open"][:, 0], np.nan)  # the 09:30 bar must exist
    lastc = np.array([row[np.flatnonzero(~np.isnan(row))[-1]] if (~np.isnan(row)).any() else np.nan for row in g["close"]])
    g["C"] = lastc
    g["H"] = np.nanmax(g["high"], axis=1)
    g["L"] = np.nanmin(g["low"], axis=1)
    rng = pd.Series(g["H"] - g["L"])
    g["ADR"] = rng.rolling(14, min_periods=14).mean().shift(1).to_numpy()
    g["Cp"] = np.r_[np.nan, lastc[:-1]]
    g["Lp"] = np.r_[np.nan, g["L"][:-1]]
    g["Hp"] = np.r_[np.nan, g["H"][:-1]]
    g["roll"] = np.array([ROLL_ON and d in ROLL for d in days])
    g["n_bars"] = (P >= 0).sum(axis=1)
    g["tradable"] = (~g["roll"]) & (g["n_bars"] >= 300) & ~np.isnan(g["ADR"])  # DEVIATIONS D1
    _overnight(b, ny, g)
    g["regime"] = _regime(b, g)
    return g


def _overnight(b, ny, g) -> None:
    """Overnight session (18:00 prior day to 09:30) high, low, range per RTH date."""
    key = (ny + pd.Timedelta(hours=6)).date  # the 18:00 session belongs to the next date
    mod = ny.hour * 60 + ny.minute
    on = (mod >= 18 * 60) | (mod < 570)
    s = pd.DataFrame({"k": key[on], "h": b.high.to_numpy()[on], "l": b.low.to_numpy()[on]})
    a = s.groupby("k").agg(h=("h", "max"), l=("l", "min"))
    a = a.reindex(g["days"])
    g["ONH"], g["ONL"] = a.h.to_numpy(), a.l.to_numpy()
    onr = pd.Series(g["ONH"] - g["ONL"])
    g["ONR"] = onr.to_numpy()
    g["ONR_med20"] = onr.rolling(20, min_periods=20).median().shift(1).to_numpy()


def _regime(b, g) -> np.ndarray:
    """bull / bear / mixed / none per RTH date from back-adjusted closes up to the prior day (PREREG)."""
    t = b.index
    gap = np.diff(t.asi8) / 6e10
    k = np.flatnonzero(gap > 30)
    jump = b.open.to_numpy()[k + 1] - b.close.to_numpy()[k]
    bt = t[k + 1].tz_convert(NY)
    adj = np.zeros(len(g["days"]))
    days = pd.DatetimeIndex(pd.to_datetime(g["days"]))
    for y in (range(2017, 2027) if ROLL_ON else []):
        for m in (3, 6, 9, 12):
            f = third_friday(y, m)
            lo, hi = f - pd.Timedelta(days=6), f - pd.Timedelta(days=2)  # Saturday before .. Tuesday of expiry week
            sel = np.flatnonzero((bt.tz_localize(None) >= lo) & (bt.tz_localize(None) < hi + pd.Timedelta(days=1)))
            if len(sel) == 0:
                continue
            j = sel[np.argmax(np.abs(jump[sel]))]
            cut = bt[j].tz_localize(None).normalize()
            adj[days < cut] -= jump[j]  # closes before the roll break, shifted to the new contract
    c = pd.Series(g["C"] + adj)
    sma = c.rolling(200, min_periods=200).mean()
    r30 = c / c.shift(30) - 1
    bull = (c > sma) & (r30 > 0)
    bear = (c < sma) & (r30 < 0)
    lab = np.where(sma.isna(), "none", np.where(bull, "bull", np.where(bear, "bear", "mixed")))
    return np.concatenate([["none"], lab[:-1]]).astype(object)  # day d uses closes up to d-1


def news() -> dict[str, set]:
    import json
    d = json.loads(NEWS.read_text())
    return {k: {pd.Timestamp(x).date() for x in v} for k, v in d.items()}


def ts(inst: str, day_i: int, minute: int) -> pd.Timestamp:
    """UTC timestamp of RTH minute `minute` (0 = 09:30) on grid day day_i."""
    d = pd.Timestamp(grid(inst)["days"][day_i])
    return (d + pd.Timedelta(minutes=570 + minute + SHIFT)).tz_localize(NY).tz_convert("UTC")


def at(inst: str, day_i: int, hhmm: str) -> pd.Timestamp:
    d = pd.Timestamp(grid(inst)["days"][day_i])
    return (pd.Timestamp(f"{d.date()} {hhmm}") + pd.Timedelta(minutes=SHIFT)).tz_localize(NY).tz_convert("UTC")


def run(inst: str, sigs: list, cost_mult: float = 1.0, manage: dict | None = None) -> pd.DataFrame:
    tr = sim.run(bars(inst), sigs, cost_side(inst), TICK, cost_mult=cost_mult, manage=manage)
    if len(tr):
        tr["inst"] = inst
    return tr


def annotate(tr: pd.DataFrame) -> pd.DataFrame:
    """Adds NY date, split, regime label of the signal day."""
    if tr.empty:
        return tr
    tr = tr.copy()
    t = pd.DatetimeIndex(tr.sig_t).tz_convert(NY) - pd.Timedelta(minutes=SHIFT)
    tr["date"] = t.date
    tr["split"] = np.where(pd.DatetimeIndex(tr.sig_t) < DESIGN_END, "design", "valid")
    reg = []
    for inst, d in zip(tr.inst, tr.date):
        g = grid(inst)
        i = g["days"].get_indexer([d])[0]
        reg.append(g["regime"][i] if i >= 0 else "none")
    tr["regime"] = reg
    return tr
