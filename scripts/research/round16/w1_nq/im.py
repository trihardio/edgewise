"""F-IM: intraday momentum with noise bands (Zarattini, Aziz, Barbon 2024), its own exit loop (PREREG F-IM).

Fills and costs follow sim.py: entries and exits at the open of the bar after the decision bar; costs one fill each
side (common.cost_side); R = net P&L / (O x sigma at the entry check). Checks only at the check minutes; flat at 16:00
(the open of the 16:00 bar, as sim.py's flat_by). `trail=False` holds to 16:00 (used to reconcile with sim.run).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import common as C


def bands(inst: str):
    g = C.grid(inst)
    O = g["O"]
    mv = np.abs(g["close"] / O[:, None] - 1)
    s = pd.DataFrame(mv).rolling(14, min_periods=10).mean().shift(1).to_numpy()  # prior 14 days, per minute
    base_hi = np.fmax(O, g["Cp"])
    base_lo = np.fmin(O, g["Cp"])
    UB = base_hi[:, None] * (1 + s)
    LB = base_lo[:, None] * (1 - s)
    tp = (g["high"] + g["low"] + g["close"]) / 3
    v = np.nan_to_num(g["volume"])
    vw = np.nancumsum(np.nan_to_num(tp) * v, axis=1) / np.where(np.cumsum(v, axis=1) > 0, np.cumsum(v, axis=1), np.nan)
    return s, UB, LB, vw


def checks(step: int) -> list[int]:
    """Check minutes (09:30 = 0): 10:00 .. 15:30 every `step` minutes; the decision bar is check - 1."""
    return list(range(30, 361, step))


def run(inst: str, step: int = 30, cost_mult: float = 1.0, trail: bool = True, day_filter=None,
        forced: list | None = None, regime_agree: bool = False, last_check: int = 360) -> pd.DataFrame:
    """`forced` = [(day, check_minute, side)]: control entries; the same exit rule applies from there."""
    g = C.grid(inst)
    b = C.bars(inst)
    bo = b.open.to_numpy(float)
    bt = b.index
    s, UB, LB, vw = bands(inst)
    cs = C.cost_side(inst)
    out = []
    ck = checks(step)
    forced_by_day = {}
    if forced is not None:
        for d, m, sd in forced:
            forced_by_day.setdefault(d, []).append((m, sd))
    days = sorted(forced_by_day) if forced is not None else np.flatnonzero(g["tradable"])
    for d in days:
        if day_filter is not None and not day_filter(inst, d):
            continue
        cl, P = g["close"][d], g["P"][d]
        last = P[389] if P[389] >= 0 else P[P >= 0].max()
        eod_i = last + 1 if last + 1 < len(bt) and (bt[last + 1] - bt[last]).value <= 60e9 * 2 else None
        eod_px, eod_t = (bo[eod_i], bt[eod_i]) if eod_i is not None else (cl[389], bt[last])
        pos, entry = 0, None
        fset = dict(forced_by_day.get(d, []))
        for m in ck:
            x = cl[m - 1]
            if np.isnan(x) or np.isnan(UB[d, m - 1]) or P[m - 1] < 0 or P[m - 1] + 1 >= len(bo):
                continue
            nxt = P[m - 1] + 1
            px, tt = bo[nxt], bt[nxt]
            ub, lb, v = UB[d, m - 1], LB[d, m - 1], vw[d, m - 1]
            want = 0
            if pos != 0 and trail:
                stop_lvl = max(ub, v) if pos > 0 else min(lb, v)
                rev = (pos > 0 and x < lb) or (pos < 0 and x > ub)
                if rev or (pos > 0 and x < stop_lvl) or (pos < 0 and x > stop_lvl):
                    out.append(_close(entry, px, tt, "trail" if not rev else "reverse", cs, cost_mult))
                    pos, entry = 0, None
                    if rev:
                        want = -1 if x < lb else 1
            if pos == 0:
                if forced is not None:
                    want = fset.pop(m, 0)  # a control takes only its forced entry; exits follow the rule
                elif want == 0:
                    want = 1 if x > ub else (-1 if x < lb else 0)
                if want != 0 and (m > last_check or (regime_agree and not side_ok(g["regime"][d], want))):
                    want = 0
                if want != 0:
                    risk = g["O"][d] * s[d, m - 1]
                    entry = dict(sig_t=bt[P[m - 1]], entry_t=tt, side=want, entry=px, risk=risk, inst=inst,
                                 dec_close=x, check=m, day=d, adr=g["ADR"][d])
                    pos = want
        if pos != 0:
            out.append(_close(entry, eod_px, eod_t, "time", cs, cost_mult))
    tr = pd.DataFrame(out)
    if len(tr):
        tr["filled"] = True
    return tr


def side_ok(regime: str, side: int) -> bool:
    """G1: longs only in bull or mixed, shorts only in bear or mixed ("none" before 200 days: both)."""
    return regime in ("mixed", "none") or (regime == "bull" and side > 0) or (regime == "bear" and side < 0)


def _close(e, px, tt, why, cs, mult):
    cost = (cs(e["entry"]) + cs(px)) * mult
    pnl = (px - e["entry"]) * e["side"] - cost
    return dict(e, exit_t=tt, exit=px, why=why, r=pnl / e["risk"], r_gross=(px - e["entry"]) * e["side"] / e["risk"],
                cost_r=cost / e["risk"], pct=pnl / e["entry"], stop=np.nan, target=np.nan, tag="IM")
