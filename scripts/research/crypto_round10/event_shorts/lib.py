"""Loaders and the short-trade simulator for the event-shorts family (crypto round 10).

Windows: DESIGN = announcements before CUT (2025-01-01). A design trade may hold up to 7 days past its entry, so
design bar reads stop at CUT + 8 days (BAR_END_DESIGN); the guard asserts it. HOLDOUT reads need holdout=True.

Trade rule (short, Binance USDT-M perp, 1h bars):
- entry: open of the first 1h bar that starts >= 5 min after the announcement (must be a traded bar).
- stop (optional): entry open + 2 x ATR24, ATR24 = mean true range of the 24 closed 1h bars before the announcement
  (bars with open <= announcement - 1h; true range uses the previous close).
- exit: close of the last bar before entry + hold, or the stop (checked first in every bar; a bar that opens above
  the stop fills at its open), or the last traded close if the perp stops trading (no traded bar for > 24 h, outside
  the three known archive holes) or the data ends.
- costs per side: fee 0.05%, slippage 30 bps (x k for the 2x run). Funding: real settlements in (entry, exit],
  a short receives rate x notional (notional at that hour's open); paid funding is scaled by k, received is not.
  No funding file, or no settlement in a hold of >= 8 h: 0.01% per 8 h charged against the short (x k).
- ret = net result as a fraction of entry notional; R = ret / (2 x ATR24 / entry open) (also for no-stop versions).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "data" / "cache" / "binance_vision"
EXTRA = ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1h"
OUT = ROOT / "data" / "results" / "research" / "crypto_round10" / "event_shorts"
CUT = pd.Timestamp("2025-01-01", tz="UTC")
BAR_END_DESIGN = CUT + pd.Timedelta(days=8)
BAR_END_ALL = pd.Timestamp("2026-11-01", tz="UTC")
FEE, SLIP = 0.0005, 0.0030
DEFAULT_FUND_8H = 0.0001
H = pd.Timedelta(hours=1)
# archive holes (data-and-harness note 6): days with no bar for many perps; a trade continues across them
HOLES = [(pd.Timestamp("2022-02-25 23:00", tz="UTC"), pd.Timestamp("2022-03-01 01:00", tz="UTC")),
         (pd.Timestamp("2022-03-31 23:00", tz="UTC"), pd.Timestamp("2022-04-03 01:00", tz="UTC")),
         (pd.Timestamp("2025-01-31 23:00", tz="UTC"), pd.Timestamp("2025-02-04 01:00", tz="UTC"))]


def perp_file(sym: str) -> Path:
    f = CACHE / "perp_1h" / f"{sym}.parquet"
    return f if f.exists() else EXTRA / f"{sym}.parquet"


def all_perps() -> list[str]:
    return sorted(set(json.loads((CACHE / "perp_coin_symbols.json").read_text())) | {f.stem for f in EXTRA.glob("*.parquet")})


def load_bars(sym: str, holdout: bool = False) -> pd.DataFrame | None:
    """Traded 1h bars (quote volume > 0). Design reads stop at BAR_END_DESIGN (asserted)."""
    f = perp_file(sym)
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


def entry_hour(t: pd.Timestamp) -> pd.Timestamp:
    return (t + pd.Timedelta(minutes=5)).ceil("h")


def in_hole(a: pd.Timestamp, b: pd.Timestamp) -> bool:
    return any(a >= h0 and b <= h1 for h0, h1 in HOLES)


class Coin:
    """One perp's bars as numpy arrays for fast repeated simulation."""

    def __init__(self, sym: str, bars: pd.DataFrame, fund: pd.Series | None):
        self.sym = sym
        self.t = bars.index.values.astype("datetime64[ns]")
        self.ts = bars.index
        self.o, self.h, self.l, self.c = (bars[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        self.qv = bars["quote_volume"].to_numpy(float)
        self.fund = fund
        if fund is not None and len(fund):
            self.ft = fund.index.floor("min").values.astype("datetime64[ns]")
            self.fr = fund.to_numpy(float)
        else:
            self.ft, self.fr = None, None

    def idx(self, when: pd.Timestamp) -> int | None:
        i = int(np.searchsorted(self.t, np.datetime64(when.tz_convert(None), "ns")))
        return i if i < len(self.t) and self.t[i] == np.datetime64(when.tz_convert(None), "ns") else None

    def atr24(self, t_ann: pd.Timestamp) -> float | None:
        """Mean true range of the 24 closed bars before t_ann (bar open <= t_ann - 1h)."""
        j = int(np.searchsorted(self.t, np.datetime64((t_ann - H).tz_convert(None), "ns"), side="right"))
        if j < 25:
            return None
        h, l, pc = self.h[j - 24:j], self.l[j - 24:j], self.c[j - 25:j - 1]
        tr = np.maximum(h, pc) - np.minimum(l, pc)
        return float(tr.mean())

    def vol30(self, t_ann: pd.Timestamp) -> float:
        a = np.datetime64((t_ann.floor("h") - pd.Timedelta(days=30)).tz_convert(None), "ns")
        b = np.datetime64(t_ann.floor("h").tz_convert(None), "ns")
        i, j = np.searchsorted(self.t, a), np.searchsorted(self.t, b)
        return float(self.qv[i:j].sum())

    def live(self, t_ann: pd.Timestamp, entry: pd.Timestamp, min_days: int = 0) -> bool:
        b = np.datetime64(t_ann.floor("h").tz_convert(None), "ns")
        j = int(np.searchsorted(self.t, b))
        if j == 0 or self.t[j - 1] < b - np.timedelta64(24, "h"):
            return False
        if min_days and self.t[0] > b - np.timedelta64(min_days, "D"):
            return False
        return self.idx(entry) is not None


def short_trade(cn: Coin, t_ann: pd.Timestamp, entry: pd.Timestamp, hold_h: int, stop: bool, k: float = 1.0,
                atr_ref: pd.Timestamp | None = None) -> dict | None:
    """Simulate one short. atr_ref = time the ATR is measured before (the announcement; for controls the draw time)."""
    i0 = cn.idx(entry)
    atr = cn.atr24(atr_ref if atr_ref is not None else t_ann)
    if i0 is None or atr is None or atr <= 0:
        return None
    o0 = cn.o[i0]
    risk = 2.0 * atr / o0
    stop_px = o0 + 2.0 * atr if stop else np.inf
    t_end = np.datetime64((entry + pd.Timedelta(hours=hold_h)).tz_convert(None), "ns")
    slip, fee = SLIP * k, FEE * k
    exit_px, reason, i_last = None, "time", i0
    n = len(cn.t)
    i = i0
    while i < n and cn.t[i] < t_end:
        if i > i0 and (cn.t[i] - cn.t[i - 1]) > np.timedelta64(24, "h") and not in_hole(
                pd.Timestamp(cn.t[i - 1], tz="UTC"), pd.Timestamp(cn.t[i], tz="UTC")):
            exit_px, reason = cn.c[i - 1], "halted"   # perp stopped trading (delisted / settled / swap halt)
            i_last = i - 1
            break
        if cn.h[i] >= stop_px:
            exit_px, reason = (cn.o[i], "stop_gap") if cn.o[i] >= stop_px else (stop_px, "stop")
            i_last = i
            break
        i_last = i
        i += 1
    if exit_px is None:
        exit_px = cn.c[i_last]
        if i < n and cn.t[i_last] + np.timedelta64(1, "h") < t_end and cn.t[i] - cn.t[i_last] > np.timedelta64(24, "h") \
                and not in_hole(pd.Timestamp(cn.t[i_last], tz="UTC"), pd.Timestamp(cn.t[i], tz="UTC")):
            reason = "halted"  # last traded bar before a > 24 h gap that runs past the hold end
        elif i >= n and cn.t[i_last] + np.timedelta64(1, "h") < t_end:
            # data ended before the hold ended: delisted, unless the cache itself ends there (2026-10-31 23:00)
            cache_end = np.datetime64((BAR_END_ALL - H).tz_convert(None), "ns")
            reason = "data_end" if cn.t[i_last] >= cache_end else "halted"
    t_exit = cn.t[i_last] + np.timedelta64(1, "h") if reason in ("time", "halted", "data_end") else cn.t[i_last]
    ent = o0 * (1 - slip)
    ext = exit_px * (1 + slip)
    gross = 1 - ext / ent
    fees = fee + fee * ext / ent
    # funding in (entry, exit]
    t_in = cn.t[i0]
    if cn.ft is not None:
        a, b = np.searchsorted(cn.ft, t_in, side="right"), np.searchsorted(cn.ft, t_exit, side="right")
        rates = cn.fr[a:b]
        if len(rates):
            px = cn.o[np.clip(np.searchsorted(cn.t, cn.ft[a:b], side="right") - 1, 0, n - 1)] / ent
            f = rates * px
            fund = float(np.where(f < 0, f * k, f).sum())
        else:
            fund = None
    else:
        fund = None
    held_h = float((t_exit - t_in) / np.timedelta64(1, "h"))
    if fund is None:
        fund = -DEFAULT_FUND_8H * k * held_h / 8.0 if (cn.ft is None or held_h >= 8) else 0.0
    ret = gross - fees + fund
    win = cn.l[i0:i_last + 1].min() if i_last >= i0 else o0
    return dict(sym=cn.sym, entry=pd.Timestamp(t_in, tz="UTC"), exit=pd.Timestamp(t_exit, tz="UTC"), reason=reason,
                o0=o0, exit_px=float(exit_px), risk=risk, ret=ret, R=ret / risk, gross=gross, fund=fund, held_h=held_h,
                mfe=1 - win / o0)
