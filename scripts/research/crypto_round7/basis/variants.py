"""Basis search: Rassam's two extra versions for EACH finalist (2026-12-04 relay), reported beside the plain one on
validation at 1x costs. They never change which version is the finalist. Fast simulator (engine-equivalent).

(a) Stop past the nearest equal-lows pool (equal highs for shorts): confirmed 2-bar pivots (the DSL's swing_low(2) /
    swing_high(2) rule: the bar's low is the lowest of the 5 bars around it, known 2 bars later), looked for in the 100
    bars up to the signal bar. A pool = 2+ pivots within 0.1 ATR(14) of each other; its level = the lowest low of the
    pool (highest high for shorts). The nearest pool past the plain stop and within 2 ATR of it moves the stop to
    0.25 ATR past the pool level. The target PRICE stays the plain version's. Partials, break-even and trail steps are
    counted in R of the new stop. No pool: the trade is the plain one.
(b) Limit entry at the 0.618 and at the 0.75 retracement of the signal's impulse leg: long = last confirmed 2-bar
    swing low (origin) to the highest high since (extreme); short = last confirmed swing high to the lowest low since.
    The order waits one daily bar (24 h): filled at the open if the open is through the limit, else at the limit if
    the bar trades through it, else the plan is unfilled (0R, the coin stays free). Stop 0.25 ATR past the origin;
    the version's own target rule (k R) from the fill and the new stop; time stop and exit rule unchanged. On an
    intrabar fill the fill bar counts the stop but no target or partial (the bar's extreme may precede the fill).
    Same fees, slippage and funding as the plain version.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as CK  # noqa: E402
import sim  # noqa: E402
import versions as V  # noqa: E402

LOOK = 100


def _pivots(P: sim.Panel, lo: bool) -> np.ndarray:
    """Pivot flag at the pivot bar (confirmed 2 bars later), per listing."""
    x = np.asarray(P.l if lo else P.h)
    seg = P.seg
    piv = np.zeros(P.n, bool)
    for k in range(2, P.n - 2):
        if seg[k - 2] != seg[k + 2]:
            continue
        w = x[k - 2:k + 3]
        piv[k] = x[k] == (w.min() if lo else w.max())
    return piv


def pool_stop(P: sim.Panel, j: int, d: int, stop: float, a: float, piv: np.ndarray) -> float | None:
    x = P.l if d == 1 else P.h
    lo = max(j - LOOK, 0)
    ks = [k for k in range(lo, j - 1) if piv[k] and P.seg[k] == P.seg[j] and k + 2 <= j]
    lv = np.asarray([x[k] for k in ks])
    best = None
    for v in lv:
        grp = lv[np.abs(lv - v) <= 0.1 * a]
        if len(grp) < 2:
            continue
        level = grp.min() if d == 1 else grp.max()
        past = (stop - 2 * a <= level < stop) if d == 1 else (stop < level <= stop + 2 * a)
        if past and (best is None or (level > best if d == 1 else level < best)):
            best = level
    return None if best is None else best - d * 0.25 * a


def leg(P: sim.Panel, j: int, d: int, piv: np.ndarray) -> tuple[float, float] | None:
    """(origin, extreme) of the impulse leg at signal row j: last confirmed pivot (low for longs) to the extreme since."""
    k = j - 2
    while k >= 0 and P.seg[k] == P.seg[j] and not piv[k]:
        k -= 1
    if k < 0 or P.seg[k] != P.seg[j]:
        return None
    origin = P.l[k] if d == 1 else P.h[k]
    ext = max(P.h[k:j + 1]) if d == 1 else min(P.l[k:j + 1])
    return origin, ext


def run(P: sim.Panel, v: dict, which: str = "val") -> dict:
    d = 1 if v["side"] == "L" else -1
    x = v["x"]
    target, man = sim.cfg_parts(x)
    xr = sim.exit_rule(P, d, x["xr"])
    xr = None if xr is None else xr.tolist()
    sig = np.flatnonzero(V.entry_mask(P, v))
    piv_lo, piv_hi = _pivots(P, True), _pivots(P, False)
    piv = piv_lo if d == 1 else piv_hi
    in_val = np.zeros(P.n, bool)
    in_val[CK.in_set(P, np.arange(P.n - 1), v["uni"], which)] = True   # signal rows whose entry is a validation member
    out = {}
    # plain
    R0, X0 = sim.build_map(P, x, d, rows=sig)
    tk = sim.sequence(sig, R0, X0)
    tv = tk[in_val[tk]]
    out["plain"] = {"plans": len(tv), "fills": len(tv), "r_plan": float(R0[tv].mean()), "win": float((R0[tv] > 0).mean())}
    # (a) stop past the equal-lows / equal-highs pool
    R, XK, moved = np.full(P.n, np.nan), np.full(P.n, -1, np.int64), np.zeros(P.n, bool)
    for j in sig:
        a = P.atr[j]
        i = j + 1
        entry = P.o[i] * (1 + d * P.slip[i])
        dist0 = x["m"] * a
        ns = pool_stop(P, j, d, entry - d * dist0, a, piv)
        dist = dist0 if ns is None else d * (entry - ns)
        moved[j] = ns is not None
        tg = None if target is None else ("price", entry + d * target[1] * dist0)
        R[j], XK[j] = sim.one(P, int(j), d, dist, xr, x["ts"], man, tg)
    tk = sim.sequence(sig, R, XK)
    tv = tk[in_val[tk]]
    out["a_pool_stop"] = {"plans": len(tv), "fills": len(tv), "moved": int(moved[tv].sum()),
                          "r_plan": float(R[tv].mean()), "win": float((R[tv] > 0).mean())}
    # (b) limit at 0.618 / 0.75 of the impulse leg
    for f in (0.618, 0.75):
        plans, fills, rs, rf, free, at_open, invalid = 0, 0, [], [], -1, 0, 0
        for j in sig.tolist():
            i = j + 1
            if i < free:
                continue
            lg = leg(P, j, d, piv)
            if lg is None:
                continue
            origin, ext = lg
            lim = ext - d * f * (ext - origin)
            a = P.atr[j]
            stop = origin - d * 0.25 * a
            o_, h_, l_ = P.o[i], P.h[i], P.l[i]
            through_open = o_ <= lim if d == 1 else o_ >= lim
            touched = l_ <= lim if d == 1 else h_ >= lim
            counted = in_val[j]
            if counted:
                plans += 1
            if not (through_open or touched):
                if counted:
                    rs.append(0.0)
                continue
            px = o_ if through_open else lim
            entry = px * (1 + d * P.slip[i])
            dist = d * (entry - stop)
            if not dist > 0:   # filled beyond the origin (stop already through): no trade, plan counts 0R
                if counted:
                    rs.append(0.0)
                    invalid += 1
                continue
            r, xk = sim.one(P, j, d, dist, xr, x["ts"], man, target, 1.0, entry_px=px, skip_first=not through_open)
            free = xk + 1
            if counted:
                fills += 1
                at_open += int(through_open)
                rs.append(r)
                rf.append(r)
        out[f"b_limit_{f:g}"] = {"plans": plans, "fills": fills, "r_plan": float(np.mean(rs)) if rs else None,
                                 "r_fill": float(np.mean(rf)) if rf else None, "filled_at_open": at_open,
                                 "stop_through_entry": invalid,
                                 "win": float(np.mean(np.asarray(rf) > 0)) if rf else None}
    return out
