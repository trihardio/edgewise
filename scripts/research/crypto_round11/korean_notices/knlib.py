"""Loaders and the short simulator for the korean_notices family (crypto round 11).

Windows: DESIGN = notices before CUT (2024-07-01). A design trade may run up to 25 h + 168 h past its notice, so
design bar reads stop at CUT + 9 days (asserted). HOLDOUT reads (holdout=True) run to 2026-11-01.

The simulator is round 10's `event_shorts/lib.short_trade` with three changes, checked against it in test_sim.py:
slippage per call (30 bps for an entry within an hour of the notice, 10 bps later), the no-stop version is a 1x
isolated short liquidated when a bar's high reaches 2 x the entry open, and `leak=True` fills at the entry bar's
high (one future bar handed over, for the leak check).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[2] / "crypto_round10" / "event_shorts"))
import lib as r10  # noqa: E402

ROOT = HERE.parents[4]
CACHE = r10.CACHE
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "korean_notices"
DL = ROOT / "data" / "cache" / "round11_korean_notices"
CUT = pd.Timestamp("2024-07-01", tz="UTC")
BAR_END_DESIGN = CUT + pd.Timedelta(days=9)
BAR_END_ALL = r10.BAR_END_ALL            # 2026-11-01, the cached perp bars end 2026-10-31 23:00
FEE = r10.FEE                            # 0.05% a side
SLIP_NEWS, SLIP_ALT = 0.0030, 0.0010
H = r10.H
Coin = r10.Coin
entry_hour = r10.entry_hour              # ceil(t + 5 min) to the hour
in_hole = r10.in_hole
all_perps = r10.all_perps


def load_bars(sym: str, holdout: bool = False) -> pd.DataFrame | None:
    f = r10.perp_file(sym)
    if not f.exists():
        return None
    end = BAR_END_ALL if holdout else BAR_END_DESIGN
    d = pd.read_parquet(f, columns=["open", "high", "low", "close", "quote_volume"], filters=[("time", "<", end)])
    assert d.empty or d.index.max() < end, f"window leak {sym}"
    d = d[d["quote_volume"] > 0]
    return None if d.empty else d


def load_funding(sym: str, holdout: bool = False) -> pd.Series | None:
    end = BAR_END_ALL if holdout else BAR_END_DESIGN
    parts = [pd.read_parquet(p)["rate"] for p in (CACHE / "funding" / f"{sym}.parquet", CACHE / "funding_archive" / f"{sym}.parquet") if p.exists()]
    if not parts:
        return None
    s = pd.concat(parts)
    s = s[~s.index.duplicated()].sort_index()
    s = s[s.index < end]
    assert s.empty or s.index.max() < end
    return s


def short(cn: Coin, t_ann: pd.Timestamp, entry: pd.Timestamp, hold_h: int, stop: str, slip: float, k: float = 1.0,
          atr_ref: pd.Timestamp | None = None, leak: bool = False, data_end: pd.Timestamp = BAR_END_ALL) -> dict | None:
    """One short. stop: 'atr' (entry open + 2 x ATR24 before atr_ref or the notice) or 'liq' (2 x entry open)."""
    i0 = cn.idx(entry)
    atr = cn.atr24(atr_ref if atr_ref is not None else t_ann)
    if i0 is None or atr is None or atr <= 0:
        return None
    o0 = cn.h[i0] if leak else cn.o[i0]
    risk = 2.0 * atr / o0
    stop_px = o0 + 2.0 * atr if stop == "atr" else 2.0 * o0
    t_end = np.datetime64((entry + pd.Timedelta(hours=hold_h)).tz_convert(None), "ns")
    slip, fee = slip * k, FEE * k
    exit_px, reason, i_last = None, "time", i0
    n = len(cn.t)
    i = i0
    while i < n and cn.t[i] < t_end:
        if i > i0 and (cn.t[i] - cn.t[i - 1]) > np.timedelta64(24, "h") and not in_hole(
                pd.Timestamp(cn.t[i - 1], tz="UTC"), pd.Timestamp(cn.t[i], tz="UTC")):
            exit_px, reason = cn.c[i - 1], "halted"
            i_last = i - 1
            break
        if cn.h[i] >= stop_px:
            exit_px, reason = (cn.o[i], "stop_gap") if cn.o[i] >= stop_px else (stop_px, "stop")
            if stop == "liq":
                reason = "liq_gap" if reason == "stop_gap" else "liq"
            i_last = i
            break
        i_last = i
        i += 1
    if exit_px is None:
        exit_px = cn.c[i_last]
        if i < n and cn.t[i_last] + np.timedelta64(1, "h") < t_end and cn.t[i] - cn.t[i_last] > np.timedelta64(24, "h") \
                and not in_hole(pd.Timestamp(cn.t[i_last], tz="UTC"), pd.Timestamp(cn.t[i], tz="UTC")):
            reason = "halted"
        elif i >= n and cn.t[i_last] + np.timedelta64(1, "h") < t_end:
            cache_end = np.datetime64((data_end - H).tz_convert(None), "ns")
            reason = "data_end" if cn.t[i_last] >= cache_end else "halted"
    t_exit = cn.t[i_last] + np.timedelta64(1, "h") if reason in ("time", "halted", "data_end") else cn.t[i_last]
    ent = o0 * (1 - slip)
    ext = exit_px * (1 + slip)
    gross = 1 - ext / ent
    fees = fee + fee * ext / ent
    t_in = cn.t[i0]
    fund = None
    if cn.ft is not None:
        a, b = np.searchsorted(cn.ft, t_in, side="right"), np.searchsorted(cn.ft, t_exit, side="right")
        rates = cn.fr[a:b]
        if len(rates):
            px = cn.o[np.clip(np.searchsorted(cn.t, cn.ft[a:b], side="right") - 1, 0, n - 1)] / ent
            f = rates * px
            fund = float(np.where(f < 0, f * k, f).sum())
    held_h = float((t_exit - t_in) / np.timedelta64(1, "h"))
    if fund is None:
        fund = -r10.DEFAULT_FUND_8H * k * held_h / 8.0 if (cn.ft is None or held_h >= 8) else 0.0
    ret = gross - fees + fund
    return dict(sym=cn.sym, entry=pd.Timestamp(t_in, tz="UTC"), exit=pd.Timestamp(t_exit, tz="UTC"), reason=reason,
                o0=o0, exit_px=float(exit_px), risk=risk, ret=ret, R=ret / risk, gross=gross, fund=fund, held_h=held_h,
                mae=float(cn.h[i0:i_last + 1].max() / o0 - 1))
