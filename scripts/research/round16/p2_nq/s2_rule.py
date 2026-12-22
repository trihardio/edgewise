"""S2 v5 (= v1): opening-range break with the cost cap and the first-bar body filter, as one deterministic function
over 1m bars (standalone: pandas + numpy only). Status: CANDIDATE, NOT A FINALIST (fails 2 of 13 paper-route items).

    run(params, bars_1m, start, end) -> trades DataFrame

The rule (W1 O1g4 = Zarattini & Aziz 2023 form A + W1's 10% cost cap; phase 2 pass 1 adds body_min):
- Session (New York clock): open 09:30, 390 one-minute bars. A session date = any New York date with a bar in
  [09:30, 16:00). Not traded: CME expiry weeks (Mon-Fri of the third-Friday week of Mar/Jun/Sep/Dec), sessions with
  < 300 bars, the first 14 sessions (ADR14 warm-up, as W1's grid).
- First n = 5 bars (09:30-09:34): o0 = the 09:30 open, c = the 09:34 close, hi / lo = their high / low.
  No trade if the 09:34 bar is missing, c == o0 (doji), or |c - o0| < body_min x (hi - lo).
- Side = sign(c - o0). Stop = lo - tick (long) / hi + tick (short). 1R = |c - stop| (planned at the decision close).
  No trade unless 2 x cost_side / 1R <= cap. Target = c + side x rr x 1R.
- Entry: market at the open of the bar after the 09:34 bar (not across a gap > 30 min; not at/after 16:00).
- Exit (lit_amd sim.py rules): stop if a bar's low <= stop (long; at min(open, stop) after the fill bar, at the stop on
  the fill bar); target if a bar's high > target + tick (at max(open, target)); stop first when both; else the open
  of the first bar at/after 16:00 New York; a gap > 30 min after a bar exits at that bar's close.
- R = (exit - entry) x side - 2 fills of cost_side, over 1R.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

DEFAULT = dict(tz="America/New_York", session_open="09:30", session_bars=390, n=5, min_bars=300, adr_n=14,
               tick=0.25, cost_side=0.3625, cap=0.10, rr=10.0, body_min=0.25, max_gap_min=30.0, roll_weeks=True)


def cme_expiry_weeks(y0: int = 2016, y1: int = 2028) -> set:
    out = set()
    for y in range(y0, y1):
        for m in (3, 6, 9, 12):
            d = pd.Timestamp(y, m, 1)
            f = d + pd.Timedelta(days=(4 - d.weekday()) % 7 + 14)
            out |= {(f - pd.Timedelta(days=4 - k)).date() for k in range(5)}
    return out


def run(params: dict | None, bars_1m: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """bars_1m: UTC DatetimeIndex; open, high, low, close. start / end: session dates [start, end)."""
    p = dict(DEFAULT, **(params or {}))
    b = bars_1m.sort_index()
    t = b.index.as_unit("ns")
    tv = t.asi8
    o, h, lo, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    gap_after = np.r_[np.diff(tv) / 6e10 > p["max_gap_min"], True]
    hh, mm = map(int, p["session_open"].split(":"))
    ny = t.tz_convert(p["tz"])
    mod = ny.hour * 60 + ny.minute - (hh * 60 + mm)
    ok = (mod >= 0) & (mod < p["session_bars"])
    pos = np.flatnonzero(ok)
    dates = ny.date[pos]
    days = pd.Index(sorted(set(dates)))
    P = np.full((len(days), p["session_bars"]), -1, dtype=np.int64)
    P[days.get_indexer(pd.Index(dates)), mod[pos]] = pos
    has = P >= 0
    H = np.array([h[r[r >= 0]].max() if (r >= 0).any() else np.nan for r in P])
    L = np.array([lo[r[r >= 0]].min() if (r >= 0).any() else np.nan for r in P])
    adr = pd.Series(H - L).rolling(p["adr_n"], min_periods=p["adr_n"]).mean().shift(1).to_numpy()
    roll = cme_expiry_weeks() if p["roll_weeks"] else set()
    lo_d = pd.Timestamp(start).date() if start is not None else None
    hi_d = pd.Timestamp(end).date() if end is not None else None
    n, out = p["n"], []
    for d, day in enumerate(days):
        if day in roll or has[d].sum() < p["min_bars"] or np.isnan(adr[d]):
            continue
        if (lo_d is not None and day < lo_d) or (hi_d is not None and day >= hi_d):
            continue
        i, i0 = P[d, n - 1], P[d, 0]
        if i < 0 or i0 < 0:
            continue
        first = P[d, :n][P[d, :n] >= 0]
        o0, cn = o[i0], c[i]
        hi_, lo_ = h[first].max(), lo[first].min()
        if cn == o0 or not abs(cn - o0) >= p["body_min"] * (hi_ - lo_):
            continue
        side = 1 if cn > o0 else -1
        stop = lo_ - p["tick"] if side > 0 else hi_ + p["tick"]
        risk = abs(cn - stop)
        if not (risk > 0 and 2 * p["cost_side"] / risk <= p["cap"]):
            continue
        target = cn + side * p["rr"] * risk
        flat = (pd.Timestamp(day) + pd.Timedelta(hours=16)).tz_localize(p["tz"]).tz_convert("UTC").value
        if gap_after[i] or i + 1 >= len(t):
            continue
        k = i + 1
        if tv[k] >= flat:
            continue
        fill = o[k]
        if (side > 0 and stop >= fill) or (side < 0 and stop <= fill):
            cost = 2 * p["cost_side"]
            out.append(dict(day=day, entry_t=t[k], exit_t=t[k], side=side, entry=fill, stop=stop, target=target,
                            exit=fill, why="stop_at_fill", risk=risk, r=-cost / risk))
            continue
        j, px, why = k, np.nan, ""
        while j < len(t):
            if j > k and tv[j] >= flat:
                px, why = o[j], "time"
                break
            if side > 0:
                if lo[j] <= stop:
                    px, why = (min(o[j], stop) if j > k else stop), "stop"
                    break
                if h[j] > target + p["tick"]:
                    px, why = max(o[j], target), "target"
                    break
            else:
                if h[j] >= stop:
                    px, why = (max(o[j], stop) if j > k else stop), "stop"
                    break
                if lo[j] < target - p["tick"]:
                    px, why = min(o[j], target), "target"
                    break
            if gap_after[j]:
                px, why = c[j], "break"
                break
            j += 1
        if np.isnan(px):
            j = len(t) - 1
            px, why = c[j], "end"
        pnl = (px - fill) * side - 2 * p["cost_side"]
        out.append(dict(day=day, entry_t=t[k], exit_t=t[j], side=side, entry=fill, stop=stop, target=target,
                        exit=px, why=why, risk=risk, r=pnl / risk))
    return pd.DataFrame(out)
