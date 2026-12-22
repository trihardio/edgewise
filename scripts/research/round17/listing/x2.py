"""X2 = Crypto Listing Decay Short (strategies/crypto-listing-decay-short.yaml), the live rule, as a per-coin walker.

It mirrors src/edgewise/backtest/engine.py `run` for this rule (reconciled trade by trade in prove_x2.py):
- signal on day i's close: listing_age in [amin, amax] and close < previous close; stop distance
  max(highest(high, 5) - close, 0.05 x close) (NaN with fewer than 5 bars: no trade);
- one position at a time; entry at the next day's open x (1 - slip); stop entry + dist; target entry - 2 x dist;
- each later day: time stop at the open once 60 days are held; break-even from the day after the best price reached
  1R (stop to entry x (1 - 2 x fee - 2 x slip)); intrabar: if the stop is not touched, half off at 1R (at the 1R level,
  or the open if it gapped through), then stop (gap at the open) before target;
- R = pnl / (dist x qty0).
Funding: `mode="engine"` charges the engine's flat 0.01% per 8h on the open quantity by held hours (bar starts, as the
engine); `mode="real"` charges the real stamps in (entry, exit] on the open quantity, a short receiving positive rates;
an exit or partial inside a day is stamped at that day's 12:00 UTC (the hour is not known from daily bars), an exit
at the open at 00:00.
Extra knobs for the phase 2 passes are off in v0 and named in PASSES.md before they run.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class P:
    name: str = "v0"
    amin: int = 10
    amax: int = 24
    down: bool = True           # close < previous close
    stop_n: int = 5
    stop_min: float = 0.05
    target_r: float = 2.0
    part_r: float = 1.0
    part_pct: float = 0.5
    be_r: float = 1.0
    tstop: int = 60
    stop_max: float = 0.0       # > 0: stop distance capped at stop_max x close (after the 5% floor)
    skip_wide: float = 0.0      # > 0: no signal when the stop distance is above skip_wide x close
    extra: dict = field(default_factory=dict)


def daily(h1: pd.DataFrame) -> pd.DataFrame:
    """UTC daily bars from 1h bars (days with at least one bar)."""
    g = h1.resample("1D")
    d = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                      "close": g["close"].last(), "quote_volume": g["quote_volume"].sum()})
    return d.dropna(subset=["open", "close"])


def signals(d: pd.DataFrame, listing: pd.Timestamp, p: P) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    c, h = d["close"], d["high"]
    age = ((d.index.normalize() - listing.normalize()) / pd.Timedelta(days=1)).to_numpy(float)
    age = np.where(age >= 0, age, np.nan)
    sig = (age >= p.amin) & (age <= p.amax)
    if p.down:
        sig &= (c < c.shift(1)).to_numpy()
    hh = h.rolling(p.stop_n, min_periods=p.stop_n).max()
    dist = np.maximum((hh - c).abs().to_numpy(float), (p.stop_min * c).to_numpy(float))
    if p.stop_max > 0:
        dist = np.minimum(dist, (p.stop_max * c).to_numpy(float))
    if p.skip_wide > 0:
        sig &= ~(dist > p.skip_wide * c.to_numpy(float))
    for key, fn in p.extra.get("gates", {}).items():   # named gate arrays supplied by the caller
        sig &= fn(d, age)
    return sig, dist, age


def run(d: pd.DataFrame, listing: pd.Timestamp, p: P, fee: float, slip: float, mode: str = "real",
        fund: pd.Series | None = None, k: float = 1.0, sym: str = "", flat8h: float = 0.0001,
        sig_override: np.ndarray | None = None) -> list[dict]:
    """sig_override (controls): a bool per day replacing the rule's signal; the stop distance stays the rule's."""
    fee, slip = fee * k, slip * k
    flat = flat8h * k
    sig, dist_a, age = signals(d, listing, p)
    if sig_override is not None:
        sig = sig_override
    o, h, l, c = (d[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    idx = d.index
    n = len(d)
    if mode == "real" and fund is not None and len(fund):
        fg = fund.index.asi8
        fcum = np.r_[0.0, np.cumsum(fund.to_numpy(float))]
    else:
        fg, fcum = None, None

    def fsum(t0: int, t1: int) -> float:          # real rates in (t0, t1], ns
        if fg is None:
            return 0.0
        return float(fcum[np.searchsorted(fg, t1, side="right")] - fcum[np.searchsorted(fg, t0, side="right")])

    out = []
    i = 1
    while i < n:
        if not (sig[i - 1] and np.isfinite(dist_a[i - 1]) and dist_a[i - 1] > 0):
            i += 1
            continue
        dist = dist_a[i - 1]
        ie = i
        e = o[i] * (1 - slip)                       # short
        stop = e + dist
        target = e - p.target_r * dist if p.target_r > 0 else -np.inf
        pnl = -fee * e                              # entry fee, qty0 = 1
        q = 1.0
        parts = 0
        best = e
        t_e = idx[ie].value
        fund_r = 0.0
        last_t = t_e
        reason, x_i, x_fill = None, None, None
        part_done = p.part_r <= 0 or p.part_pct <= 0
        part_t = pd.NaT
        j = i
        while j < n:
            if j > ie:
                if p.tstop and (j - ie) >= p.tstop:
                    reason, x_i, px, t_x = "time_stop", j, o[j], idx[j].value
                    break
                reached = (e - best) / dist
                if p.be_r > 0 and reached >= p.be_r:
                    be = e * (1 - 2 * fee - 2 * slip)
                    stop = min(stop, be)
            hit = o[j] >= stop or h[j] >= stop
            if not hit and not part_done:
                lvl = e - p.part_r * dist
                if l[j] <= lvl:
                    part_done = True
                    qp = p.part_pct
                    if 0 < qp < q:
                        pr = min(lvl, o[j])
                        fill = pr * (1 + slip)
                        tp = idx[j].value + (0 if o[j] <= lvl else 43_200_000_000_000)
                        if mode == "engine":
                            fcost = e * qp * flat * (idx[j].value - t_e) / 3.6e12 / 8
                        else:
                            fcost = -e * qp * fsum(t_e, tp) if fg is not None else e * qp * flat * (tp - t_e) / 2.88e13
                        pnl += (e - fill) * qp - fee * fill * qp - fcost
                        fund_r += fcost
                        q -= qp
                        part_t = idx[j]
                        parts += 1
            if o[j] >= stop:
                reason, x_i, px, t_x = "stop_gap", j, o[j], idx[j].value
                break
            if h[j] >= stop:
                reason, x_i, px, t_x = "stop", j, stop, idx[j].value + 43_200_000_000_000
                break
            if l[j] <= target:
                reason, x_i, px = "target", j, (min(target, o[j]) if o[j] <= target else target)
                t_x = idx[j].value + (0 if o[j] <= target else 43_200_000_000_000)
                break
            best = min(best, l[j])
            j += 1
        if reason is None:                           # end of data: the last close
            reason, x_i, px, t_x = "end_of_data", n - 1, c[n - 1], idx[n - 1].value
        fill = px * (1 + slip)
        if mode == "engine":
            fcost = e * q * flat * (idx[x_i].value - t_e) / 3.6e12 / 8
        else:
            fcost = -e * q * fsum(t_e, t_x) if fg is not None else e * q * flat * (t_x - t_e) / 2.88e13
        pnl += (e - fill) * q - fee * fill * q - fcost
        fund_r += fcost
        out.append({"sym": sym, "time": idx[ie], "exit_time": pd.Timestamp(t_x, tz="UTC"), "sig_day": idx[ie - 1],
                    "entry": e, "exit": fill, "dist": dist, "S": dist / e, "R": pnl / dist, "why": reason,
                    "bars": x_i - ie + 1, "partials": parts, "part_t": part_t, "fund_R": -fund_r / dist, "age": age[ie - 1],
                    "ret1": c[ie - 1] / c[ie - 2] - 1 if ie >= 2 else np.nan})
        # engine: an exit at the open (time stop) leaves no entry on that bar; an intrabar exit allows the next bar
        i = x_i + 1
    return out
