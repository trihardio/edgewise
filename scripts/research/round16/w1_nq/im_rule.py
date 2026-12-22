"""F-IM finalist I1g3 as one deterministic function over 1m bars (standalone: pandas + numpy only).

    run(params, bars_1m, start, end) -> trades DataFrame

The rule (Zarattini, Aziz, Barbon 2024, noise-area intraday momentum; PREREG F-IM, R2 lever G3):
- Session (New York clock, params): open 09:30, 390 one-minute bars. A session date is any New York date with a bar in
  [open, open + 390 min). O = the first bar's open (the 09:30 bar must exist); Cp = the prior session's last close.
- sigma(m) = mean over the prior 14 sessions (at least 10 present) of |close(m) / O - 1|, per minute m of the session.
- UB = max(O, Cp) (1 + sigma), LB = min(O, Cp) (1 - sigma), both at the decision minute; VWAP = session typical price
  x volume from the open.
- Checks every 30 minutes from open + 30 to open + 360 (10:00 .. 15:30); decision = close of the bar ending at the check.
  Flat: long if close > UB, short if close < LB, only up to open + 330 (15:00, lever G3). Long: exit if close < LB
  (and reverse if still allowed), else exit if close < max(UB, VWAP). Short mirror. Fills at the open of the next bar.
- Flat at the session end: the open of the bar after the last session bar if it comes within 2 minutes, else that
  bar's close. 1R = O x sigma at the decision minute. Costs `cost_side` price units a fill (or `cost_frac` x price).
- Sessions not traded: fewer than `min_bars` bars, the first 14 sessions (warm-up), dates in `skip_dates`
  (CME expiry weeks for NQ / ES: `cme_expiry_weeks()`).
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

DEFAULT = dict(tz="America/New_York", session_open="09:30", session_bars=390, lookback=14, min_lookback=10,
               step=30, first_check=30, last_entry=330, last_check=360, min_bars=300, warmup_sessions=14,
               cost_side=0.3625, cost_frac=None, skip_dates=None)


def cme_expiry_weeks(y0: int = 2016, y1: int = 2028) -> set:
    out = set()
    for y in range(y0, y1):
        for m in (3, 6, 9, 12):
            d = pd.Timestamp(y, m, 1)
            f = d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
            out |= {(f - pd.Timedelta(days=4 - k)).date() for k in range(5)}
    return out


def _grid(bars: pd.DataFrame, p: dict):
    hh, mm = map(int, p["session_open"].split(":"))
    o_min, n = hh * 60 + mm, p["session_bars"]
    ny = bars.index.tz_convert(p["tz"])
    mod = ny.hour * 60 + ny.minute - o_min
    ok = (mod >= 0) & (mod < n)
    pos = np.flatnonzero(ok)
    dates = ny.date[pos]
    days = pd.Index(sorted(set(dates)))
    di = days.get_indexer(pd.Index(dates))
    P = np.full((len(days), n), -1, dtype=np.int64)
    P[di, mod[pos]] = pos
    M = {}
    for k in ("open", "high", "low", "close", "volume"):
        a = bars[k].to_numpy(float)
        x = np.full(P.shape, np.nan)
        x[P >= 0] = a[P[P >= 0]]
        M[k] = x
    return days, P, M


def run(params: dict | None, bars_1m: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """bars_1m: UTC DatetimeIndex, columns open, high, low, close, volume. start / end: session dates (inclusive /
    exclusive) to trade; earlier bars are used only as warm-up."""
    p = dict(DEFAULT, **(params or {}))
    b = bars_1m.sort_index()
    days, P, M = _grid(b, p)
    O = M["open"][:, 0]
    with np.errstate(all="ignore"):
        last_c = np.array([r[~np.isnan(r)][-1] if (~np.isnan(r)).any() else np.nan for r in M["close"]])
        Cp = np.r_[np.nan, last_c[:-1]]
        mv = np.abs(M["close"] / O[:, None] - 1)
        sig = pd.DataFrame(mv).rolling(p["lookback"], min_periods=p["min_lookback"]).mean().shift(1).to_numpy()
        UB = np.fmax(O, Cp)[:, None] * (1 + sig)
        LB = np.fmin(O, Cp)[:, None] * (1 - sig)
        tp = (M["high"] + M["low"] + M["close"]) / 3
        v = np.nan_to_num(M["volume"])
        cv = np.cumsum(v, axis=1)
        VW = np.nancumsum(np.nan_to_num(tp) * v, axis=1) / np.where(cv > 0, cv, np.nan)
    nb = (P >= 0).sum(axis=1)
    skip = p["skip_dates"] or set()
    bo, bt = b.open.to_numpy(float), b.index
    cost = (lambda px: p["cost_frac"] * px) if p["cost_frac"] is not None else (lambda px: p["cost_side"])
    lo_d = pd.Timestamp(start).date() if start is not None else dt.date.min
    hi_d = pd.Timestamp(end).date() if end is not None else dt.date.max
    n = p["session_bars"]
    out = []
    for d in range(len(days)):
        if d < p["warmup_sessions"] or nb[d] < p["min_bars"] or days[d] in skip or np.isnan(O[d]):
            continue
        if not (lo_d <= days[d] < hi_d):
            continue
        cl, Pd = M["close"][d], P[d]
        last = Pd[n - 1] if Pd[n - 1] >= 0 else Pd[Pd >= 0].max()
        nxt_ok = last + 1 < len(bt) and (bt[last + 1] - bt[last]).value <= 2 * 60e9
        eod_px, eod_t = (bo[last + 1], bt[last + 1]) if nxt_ok else (cl[n - 1], bt[last])
        pos, e = 0, None
        for m in range(p["first_check"], p["last_check"] + 1, p["step"]):
            x = cl[m - 1]
            if np.isnan(x) or np.isnan(UB[d, m - 1]) or Pd[m - 1] < 0 or Pd[m - 1] + 1 >= len(bo):
                continue
            k = Pd[m - 1] + 1
            px, tt = bo[k], bt[k]
            ub, lb, vw = UB[d, m - 1], LB[d, m - 1], VW[d, m - 1]
            want = 0
            if pos != 0:
                lvl = max(ub, vw) if pos > 0 else min(lb, vw)
                rev = (pos > 0 and x < lb) or (pos < 0 and x > ub)
                if rev or (pos > 0 and x < lvl) or (pos < 0 and x > lvl):
                    out.append(_close(e, px, tt, "reverse" if rev else "trail", cost))
                    pos, e = 0, None
                    if rev:
                        want = -1 if x < lb else 1
            if pos == 0:
                if want == 0:
                    want = 1 if x > ub else (-1 if x < lb else 0)
                if want != 0 and m > p["last_entry"]:
                    want = 0
                if want != 0:
                    e = dict(day=days[d], sig_t=bt[Pd[m - 1]], entry_t=tt, side=want, entry=px,
                             risk=O[d] * sig[d, m - 1], ub=ub, lb=lb, vwap=vw,
                             stop=max(ub, vw) if want > 0 else min(lb, vw))
                    pos = want
        if pos != 0:
            out.append(_close(e, eod_px, eod_t, "time", cost))
    return pd.DataFrame(out)


def _close(e, px, tt, why, cost):
    c = cost(e["entry"]) + cost(px)
    pnl = (px - e["entry"]) * e["side"] - c
    return dict(e, exit_t=tt, exit=px, why=why, target=np.nan, r=pnl / e["risk"],
                r_gross=(px - e["entry"]) * e["side"] / e["risk"], pct=pnl / e["entry"])
