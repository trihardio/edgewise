"""Rassam's two level versions (2026-12-04), run for each FINALIST only, beside the plain version, validation window,
1x costs. They are never part of the search and never change which version is the finalist.

(a) Stop past the nearest equal-pool: for a long, equal lows = 2+ confirmed 2-bar pivot lows within 0.1 ATR of each other
    (last 60 bars of the listing, confirmed = 2 closed bars after the pivot); the pool must lie within 2 ATR past the
    plain stop (below it for a long, above it for a short). New stop = the pool minus (long) / plus (short) 0.25 ATR.
    No pool: the plain stop. Entry, target price and time stop unchanged. ATR(14) at the signal close; before 14 bars
    there is no ATR, so the plain stop stays.
(b) Limit entry at the 0.618 and at the 0.75 retracement of the signal's impulse leg: the leg runs from the last confirmed
    2-bar swing origin (the last pivot high for a short, pivot low for a long) to the extreme since (lowest low / highest
    high from the origin bar to the signal bar). The limit rests for the next daily bar (24 h); a fill at the limit, or at the
    open when the bar opens through it, with no slippage. Unfilled = 0R. Stop 0.25 ATR past the origin; the target keeps the
    price the signal set (signal close +/- rr x the plain distance); the time stop counts from the fill bar. On the fill bar
    only the stop counts (a target or partial there may have printed before the fill), its best price is the close.
R in the table is per plan (an unfilled limit is a plan with 0R), in units of that version's own initial risk, with the
plain version's risk unit beside it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import space  # noqa: E402
import val  # noqa: E402
from sim import FEE, FUND_DAY, spec_man  # noqa: E402


def _pivots(P):
    """is_pivot_high / is_pivot_low per row (2 bars each side, same segment); known 2 bars later."""
    h, l = np.asarray(P.h), np.asarray(P.l)
    n = P.n
    seg = P.seg
    ok = np.zeros(n, bool)
    ok[2:n - 2] = (seg[:n - 4] == seg[4:]) & (seg[:n - 4] == seg[2:n - 2]) if n > 4 else ok[2:n - 2]
    hh, ll = h, l
    cond_h = np.zeros(n, bool)
    cond_l = np.zeros(n, bool)
    cond_h[2:n - 2] = (hh[2:n - 2] > hh[1:n - 3]) & (hh[2:n - 2] > hh[:n - 4]) & (hh[2:n - 2] > hh[3:n - 1]) & (hh[2:n - 2] > hh[4:])
    cond_l[2:n - 2] = (ll[2:n - 2] < ll[1:n - 3]) & (ll[2:n - 2] < ll[:n - 4]) & (ll[2:n - 2] < ll[3:n - 1]) & (ll[2:n - 2] < ll[4:])
    return cond_h & ok, cond_l & ok


def _nearest_pool(P, ph, pl, j, d, stop, atr):
    """Pool level for signal bar j (flat index), or None."""
    seg0 = j - int(P.age[j])
    lo = max(seg0, j - 60)
    idx = np.arange(lo, j - 1)                     # pivot bar p needs p + 2 <= j
    if d == -1:
        lv = np.asarray(P.h)[idx[ph[idx]]]
    else:
        lv = np.asarray(P.l)[idx[pl[idx]]]
    if len(lv) < 2:
        return None
    lv = np.sort(lv)
    pools = []
    for a in range(len(lv)):
        grp = lv[(lv >= lv[a]) & (lv <= lv[a] + 0.1 * atr)]
        if len(grp) >= 2:
            pools.append(float(grp.mean()))
    pools = [p for p in pools if (stop < p <= stop + 2 * atr)] if d == -1 else [p for p in pools if (stop - 2 * atr <= p < stop)]
    if not pools:
        return None
    return min(pools) if d == -1 else max(pools)


def run_plan(P, v, mode: str, f: float = 0.618, cost_mult: float = 1.0):
    """mode: 'plain' | 'pool' | 'limit'. Returns dict(n_plans, n_fills, r (per plan, own risk), r_plain_units, wins)."""
    ph, pl = _pivots(P)
    sig, dist = space.signals(P, v)
    sig = sig[(P.day[sig] >= val.V0) & (P.day[sig] <= val.V1)]
    d = v["side"]
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, tr = spec_man(v.get("man"))
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = FEE * cost_mult, FUND_DAY * cost_mult
    tg = v.get("tgt")
    tval = float(tg[1]) if tg else 0.0
    tstop = v["hold"]
    free_from = -1
    out = []                                         # (r_own, r_plain_units, filled, moved)
    for j in sig:
        i = j + 1
        if i < free_from or P.is_last[j]:
            continue
        dd0 = dist[j]
        if not (dd0 > 0 and np.isfinite(dd0)):
            continue
        slip = P.slip[i] * cost_mult
        atr = P.atr[j]
        fb, moved = False, False
        if mode == "limit":
            seg0 = j - int(P.age[j])
            lo = max(seg0, j - 120)
            idx = np.arange(lo, j - 1)
            pv = idx[ph[idx]] if d == -1 else idx[pl[idx]]
            if not len(pv) or not np.isfinite(atr):
                continue                                   # no confirmed origin or no ATR: no plan
            p = int(pv[-1])
            if d == -1:
                origin, ext = float(h[p]), float(np.min(np.asarray(l)[p:j + 1]))
                lim = ext + f * (origin - ext)
                stop = origin + 0.25 * atr
            else:
                origin, ext = float(l[p]), float(np.max(np.asarray(h)[p:j + 1]))
                lim = ext - f * (ext - origin)
                stop = origin - 0.25 * atr
            if not (d == -1 and origin > ext or d == 1 and origin < ext):
                continue
            oi = o[i]
            if (oi >= stop) if d == -1 else (oi <= stop):  # opened past the stop: setup gone
                out.append((0.0, 0.0, False, False))
                free_from = -1
                continue
            touched = (h[i] >= lim) if d == -1 else (l[i] <= lim)
            if not touched:
                out.append((0.0, 0.0, False, False))
                continue
            entry = max(oi, lim) if d == -1 else min(oi, lim)
            dd = abs(entry - stop)
            if not dd > 0:
                continue
            tgt = c[j] + d * dd0 * tval if tg else np.nan
            fb = True
        else:
            entry = o[i] * (1 + d * slip)
            stop = entry - d * dd0
            dd = dd0
            if mode == "pool" and np.isfinite(atr):
                pool = _nearest_pool(P, ph, pl, j, d, stop, atr)
                if pool is not None:
                    new = pool + 0.25 * atr if d == -1 else pool - 0.25 * atr
                    if d * (entry - new) > 0:
                        stop, dd, moved = new, abs(entry - new), True
            tgt = entry + d * dd0 * tval if tg else np.nan
        end = P.end[i]
        best = min(entry, c[i]) if (fb and d == -1) else max(entry, c[i]) if fb else entry
        nxt, qrem, realized = 0, 1.0, 0.0
        k = i
        exit_k, exit_px = -1, 0.0
        while True:
            if k > i:
                kk = k - 1
                if tstop and (k - i) >= tstop:
                    exit_k, exit_px = k, o[k]
                    break
                if be_r is not None or locks or tr_atr is not None:
                    reached = d * (best - entry) / dd
                    if be_r is not None and reached >= be_r:
                        be = entry * (1 + d * (2 * fee + 2 * slip))
                        stop = max(stop, be) if d == 1 else min(stop, be)
                    for at, to in locks:
                        if reached >= at:
                            lk = entry + d * to * dd
                            stop = max(stop, lk) if d == 1 else min(stop, lk)
                    if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                        t_ = best - d * tr_mult * tr_atr[kk]
                        stop = max(stop, t_) if d == 1 else min(stop, t_)
            oi, hi, li = o[k], h[k], l[k]
            first = (k == i)
            hit_stop = (oi <= stop or li <= stop) if d == 1 else (oi >= stop or hi >= stop)
            while not hit_stop and not (fb and first) and nxt < len(parts):
                at, pct = parts[nxt]
                lvl = entry + d * at * dd
                if not ((hi >= lvl) if d == 1 else (li <= lvl)):
                    break
                q = min(pct, qrem)
                nxt += 1
                if 0 < q < qrem - 1e-12:
                    fill = (max(lvl, oi) if d == 1 else min(lvl, oi)) * (1 - d * slip)
                    realized += q * (d * (fill - entry) - fill * fee - entry * fund * (k - i))
                    qrem -= q
            if d == 1:
                if oi <= stop:
                    exit_k, exit_px = k, oi
                    break
                if li <= stop:
                    exit_k, exit_px = k, stop
                    break
                if not (fb and first) and np.isfinite(tgt) and hi >= tgt:
                    exit_k, exit_px = k, (max(tgt, oi) if oi >= tgt else tgt)
                    break
                best = max(best, hi if not (fb and first) else best)
            else:
                if oi >= stop:
                    exit_k, exit_px = k, oi
                    break
                if hi >= stop:
                    exit_k, exit_px = k, stop
                    break
                if not (fb and first) and np.isfinite(tgt) and li <= tgt:
                    exit_k, exit_px = k, (min(tgt, oi) if oi <= tgt else tgt)
                    break
                best = min(best, li if not (fb and first) else best)
            if k >= end:
                exit_k, exit_px = k, c[k]
                break
            k += 1
        fill = exit_px * (1 - d * slip)
        days = exit_k - i
        pnl = realized + qrem * (d * (fill - entry) - fill * fee - entry * fund * days) - entry * fee
        out.append((pnl / dd, pnl / dd0, True, moved))
        free_from = exit_k + 1
    if not out:
        return {"plans": 0}
    a = np.asarray([(x[0], x[1]) for x in out], float)
    fills = int(sum(x[2] for x in out))
    f_ = np.asarray([x[0] for x in out if x[2]], float)
    return {"plans": len(out), "fills": fills, "r_per_fill": round(float(f_.mean()), 4) if len(f_) else None,
            "win_per_fill": round(100 * float((f_ > 0).mean()), 1) if len(f_) else None, "moved": int(sum(x[3] for x in out)), "r_per_plan": round(float(a[:, 0].mean()), 4),
            "r_plain_units": round(float(a[:, 1].mean()), 4), "win": round(100 * float((a[:, 0] > 0).mean()), 1)}
