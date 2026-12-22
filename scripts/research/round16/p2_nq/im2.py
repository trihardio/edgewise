"""Phase 2 (p2_nq): W1's im_rule.py copied unchanged, plus the phase 2 levers in DEFAULT (all off by default, so the
defaults reproduce W1's I1g3 trades exactly: repro.py). Every lever uses only data known at its decision time.

F-IM finalist I1g3 as one deterministic function over 1m bars (standalone: pandas + numpy only).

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
               cost_side=0.3625, cost_frac=None, skip_dates=None,
               # phase 2 levers (defaults = W1's I1g3 exactly): size weights, intrabar stops
               w=1.0, w_long=1.0, w_short=1.0, gap_lo=None, gap_w=1.0, hard_stop=None, be_after=None,
               forced=None, target_r=None, tick=0.25, w_first=1.0, add_at_r=None, entry_buf=None,
               skip_first_against_gap=False, w_tod=False, skip_checks=None)  # forced = {session date: [(check minute, side)]}: control entries only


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
    bh, bl = b.high.to_numpy(float), b.low.to_numpy(float)
    stops_on = p["hard_stop"] is not None or p["be_after"] is not None or p["target_r"] is not None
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
        if p["forced"] is not None:
            if days[d] not in p["forced"]:
                continue
            fset = dict(p["forced"][days[d]])
        cl, Pd = M["close"][d], P[d]
        last = Pd[n - 1] if Pd[n - 1] >= 0 else Pd[Pd >= 0].max()
        nxt_ok = last + 1 < len(bt) and (bt[last + 1] - bt[last]).value <= 2 * 60e9
        eod_px, eod_t = (bo[last + 1], bt[last + 1]) if nxt_ok else (cl[n - 1], bt[last])
        pos, e = 0, None
        for m in range(p["first_check"], p["last_check"] + 1, p["step"]):
            if pos != 0 and stops_on and Pd[m - 1] >= 0:
                hit = _scan(e, Pd[m - 1], bo, bh, bl, bt, p)
                if hit is not None:
                    out.append(_close(e, hit[0], hit[1], hit[2], cost))
                    pos, e = 0, None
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
            if (pos != 0 and p["add_at_r"] is not None and "add_px" not in e and m <= p["last_entry"]
                    and (x - e["entry"]) * pos >= p["add_at_r"] * e["risk"]):
                assert not stops_on, "add_at_r is coded for the 30-minute exits only"
                e["add_px"], e["add_t"] = px, tt  # one more unit, same 1R, scaled into the same position
            if pos == 0:
                if p["forced"] is not None:
                    want = fset.pop(m, 0)  # a control takes only its forced entry; exits follow the rule (W1 im.py)
                elif want == 0:
                    want = 1 if x > ub else (-1 if x < lb else 0)
                if want != 0 and m > p["last_entry"]:
                    want = 0
                if want != 0 and p["forced"] is None and p["skip_checks"] and m in p["skip_checks"]:
                    want = 0
                if want != 0 and p["forced"] is None and p["entry_buf"] is not None:
                    b_ = p["entry_buf"] * O[d] * sig[d, m - 1]
                    if not ((want > 0 and x > ub + b_) or (want < 0 and x < lb - b_)):
                        want = 0
                if (want != 0 and p["forced"] is None and p["skip_first_against_gap"] and m == p["first_check"]
                        and np.sign(O[d] - Cp[d]) == -want):
                    want = 0
                if want != 0:
                    gs = abs(O[d] / Cp[d] - 1) / sig[d, m - 1] if Cp[d] > 0 else np.nan
                    w = p["w"] * (p["w_long"] if want > 0 else p["w_short"])
                    if p["gap_lo"] is not None and not gs >= p["gap_lo"]:
                        w *= p["gap_w"]
                    if m == p["first_check"]:
                        w *= p["w_first"]
                    if p["w_tod"]:  # the paper sizes by notional, not by the band: weight = band now / the day's mean
                        ck = np.arange(p["first_check"], p["last_entry"] + 1, p["step"]) - 1
                        w *= sig[d, m - 1] / np.nanmean(sig[d, ck])
                    e = dict(day=days[d], sig_t=bt[Pd[m - 1]], entry_t=tt, side=want, entry=px,
                             risk=O[d] * sig[d, m - 1], ub=ub, lb=lb, vwap=vw,
                             stop=max(ub, vw) if want > 0 else min(lb, vw), w=w, gap_sig=gs,
                             _k=k, _best=px)
                    pos = want
        if pos != 0 and stops_on:
            hit = _scan(e, last, bo, bh, bl, bt, p)
            if hit is not None:
                out.append(_close(e, hit[0], hit[1], hit[2], cost))
                pos, e = 0, None
        if pos != 0:
            out.append(_close(e, eod_px, eod_t, "time", cost))
    df = pd.DataFrame(out)
    return df.drop(columns=[c for c in ("_k", "_best") if c in df])


def _scan(e, j_last, bo, bh, bl, bt, p):
    """Intrabar protective stops on 1m bars e['_k'] .. j_last (inclusive), in time order (phase 2 levers).
    hard_stop: entry -/+ hard_stop x 1R from the entry bar. be_after: once a bar's high (long) has reached
    entry + be_after x 1R, the stop moves to the entry price from the NEXT bar. Fill: the stop, or the bar's open if it
    opens through it. target_r: a resting limit at entry +/- target_r x 1R, filled at the target only when a bar trades
    through it by one tick (sim.py rule); stop first when both are in one bar. Returns (price, time, why) or None;
    advances e['_k'] so a bar is never scanned twice."""
    s, x0, R = e["side"], e["entry"], e["risk"]
    hard = x0 - s * p["hard_stop"] * R if p["hard_stop"] is not None else None
    for j in range(e["_k"], j_last + 1):
        stop = hard
        if p["be_after"] is not None and (e["_best"] - x0) * s >= p["be_after"] * R:
            stop = x0 if stop is None else (max(stop, x0) if s > 0 else min(stop, x0))
        if stop is not None and ((s > 0 and bl[j] <= stop) or (s < 0 and bh[j] >= stop)):
            e["_k"] = j_last + 1
            return (min(bo[j], stop) if s > 0 else max(bo[j], stop)), bt[j], "stop"
        if p["target_r"] is not None:
            tg = x0 + s * p["target_r"] * R
            if (s > 0 and bh[j] >= tg + p["tick"]) or (s < 0 and bl[j] <= tg - p["tick"]):
                e["_k"] = j_last + 1
                return tg, bt[j], "target"
        e["_best"] = max(e["_best"], bh[j]) if s > 0 else min(e["_best"], bl[j])
    e["_k"] = j_last + 1
    return None


def _close(e, px, tt, why, cost):
    c = cost(e["entry"]) + cost(px)
    pnl = (px - e["entry"]) * e["side"] - c
    gross = (px - e["entry"]) * e["side"]
    out = dict(e, exit_t=tt, exit=px, why=why, target=np.nan, r=pnl / e["risk"],
               r_gross=gross / e["risk"], pct=pnl / e["entry"])
    if "add_px" in e:  # the added unit exits with the position; r = both units, in the first unit's 1R
        a_pnl = (px - e["add_px"]) * e["side"] - cost(e["add_px"]) - cost(px)
        out.update(r_base=out["r"], r=(pnl + a_pnl) / e["risk"],
                   r_gross=(gross + (px - e["add_px"]) * e["side"]) / e["risk"])
    return out
