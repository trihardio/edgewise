"""Rassam's two extra versions of a FINALIST (2026-12-04, not a search dimension; frozen rules otherwise):
  (a) stop moved past the nearest equal-lows pool (equal highs for shorts): a pool = 2+ confirmed 2-bar pivots whose prices lie
      within 0.1 ATR of each other (pivots from the last 60 bars); it counts when it sits 0..2 ATR past the plain stop; the
      new stop = the pool's extreme price -/+ 0.25 ATR; the target PRICE stays the plain version's; R is measured on the new,
      wider stop (what the app sizes by), a plan with no pool keeps the plain stop.
  (b) a limit entry at the 0.618 (and 0.75) retracement of the signal's impulse leg: leg = last confirmed 2-bar pivot low
      before the signal (origin) up to the highest high since (extreme); for shorts mirrored. The order lives for the next
      daily bar only (24 h). Fill at the limit, or at the open if it opens through it (no slippage, fee still paid); the
      fill bar counts its stop side only. Stop = origin -/+ 0.25 ATR, target price = the plain version's. Unfilled = 0 R.
`one_trade` is a unified copy of the sim.py loop (both sides, explicit entry/stop/target prices); `selfcheck` reproduces
sim.simulate / simulate_short exactly for the plain entry.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim  # noqa: E402
import versions as V  # noqa: E402

LOOK = 60


def one_trade(P, i: int, d: int, entry: float, stop: float, tgt: float, xl, tstop, man, slip: float, limit_fill: bool) -> tuple[float, int]:
    """(pnl per unit quantity, exit bar) for a trade filled at bar i. d = +1 long, -1 short. `limit_fill`: the fill bar
    checks its stop side only (its target and partials may have come before the fill)."""
    o, h, l, c = P.o, P.h, P.l, P.c
    parts, be_r, locks, _, tr = sim._spec_man(man)
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = P.atr_list(int(tr.get("length", 14))) if tr_mult > 0 else None
    fee, fund = sim.FEE, sim.FUND_DAY
    dist = d * (entry - stop)
    end = P.end[i]
    best = entry
    nxt, qrem, realized = 0, 1.0, 0.0
    k = i
    while True:
        if k > i:
            kk = k - 1
            if xl is not None and xl[kk]:
                exit_k, exit_px = k, o[k]
                break
            if tstop and (k - i) >= tstop:
                exit_k, exit_px = k, o[k]
                break
            if be_r is not None or locks or tr_atr is not None:
                reached = d * (best - entry) / dist
                if be_r is not None and reached >= be_r:
                    ns = entry * (1 + d * (2 * fee + 2 * slip))
                    stop = max(stop, ns) if d > 0 else min(stop, ns)
                for at, to in locks:
                    if reached >= at:
                        ns = entry + d * to * dist
                        stop = max(stop, ns) if d > 0 else min(stop, ns)
                if tr_atr is not None and reached >= tr_after and tr_atr[kk] == tr_atr[kk]:
                    ns = best - d * tr_mult * tr_atr[kk]
                    stop = max(stop, ns) if d > 0 else min(stop, ns)
        oi, hi, li = o[k], h[k], l[k]
        hit_stop = (oi <= stop or li <= stop) if d > 0 else (oi >= stop or hi >= stop)
        first = limit_fill and k == i
        while not first and not hit_stop and nxt < len(parts):
            at, pct = parts[nxt]
            lvl = entry + d * at * dist
            if not ((hi >= lvl) if d > 0 else (li <= lvl)):
                break
            q = min(pct, qrem)
            nxt += 1
            if 0 < q < qrem - 1e-12:
                fill = (max(lvl, oi) * (1 - slip)) if d > 0 else (min(lvl, oi) * (1 + slip))
                realized += q * (d * (fill - entry) - fill * fee - entry * fund * (k - i))
                qrem -= q
        if (d > 0 and oi <= stop) or (d < 0 and oi >= stop):
            exit_k, exit_px = k, oi
            break
        if (d > 0 and li <= stop) or (d < 0 and hi >= stop):
            exit_k, exit_px = k, stop
            break
        if not first and ((d > 0 and hi >= tgt) or (d < 0 and li <= tgt)):
            exit_k, exit_px = k, (max(tgt, oi) if oi >= tgt else tgt) if d > 0 else (min(tgt, oi) if oi <= tgt else tgt)
            break
        best = max(best, hi) if d > 0 else min(best, li)
        if k >= end:
            exit_k, exit_px = k, c[k]
            break
        k += 1
    fill = exit_px * (1 - slip) if d > 0 else exit_px * (1 + slip)
    rem = d * (fill - entry) - fill * fee - entry * fund * (exit_k - i)
    return realized + qrem * rem - entry * fee, exit_k


def _pivots(P, s0: int, j: int, kind: str) -> list[tuple[int, float]]:
    """Confirmed 2-bar pivots (strict) inside the listing between s0 and j, known at j's close (pivot bar p <= j - 2)."""
    a = np.asarray(P.l if kind == "low" else P.h)
    out = []
    for p in range(max(s0 + 2, j - LOOK), j - 1):
        w = a[p - 2:p + 3]
        if kind == "low" and a[p] < min(w[0], w[1], w[3], w[4]) or kind == "high" and a[p] > max(w[0], w[1], w[3], w[4]):
            out.append((p, a[p]))
    return out


def pool_stop(P, j: int, d: int, stop0: float, atr: float) -> float | None:
    """The new stop price past the nearest equal pool beyond `stop0`, or None."""
    s0 = j - int(P.X["bar"][j]) if "bar" in P.X else j
    piv = _pivots(P, s0, j, "low" if d > 0 else "high")
    if len(piv) < 2:
        return None
    px = sorted(x for _, x in piv)
    best = None
    for a_i in range(len(px)):
        grp = [px[a_i]]
        for b_i in range(a_i + 1, len(px)):
            if px[b_i] - px[a_i] <= 0.1 * atr:
                grp.append(px[b_i])
        if len(grp) >= 2:
            lvl = min(grp) if d > 0 else max(grp)
            gap = (stop0 - lvl) if d > 0 else (lvl - stop0)    # how far past the stop the pool sits
            if 0 < gap <= 2 * atr:
                cand = lvl - 0.25 * atr if d > 0 else lvl + 0.25 * atr
                if best is None or ((d > 0 and lvl > best[0]) or (d < 0 and lvl < best[0])):
                    best = (lvl, cand)
    return None if best is None else best[1]


def variants(P, v: dict, win: str = "val", cm: float = 1.0) -> dict:
    """Plain, (a) pool stop, (b618), (b75) over the version's engine-equivalent signals (the whole history, so blocking is as
    in the engine), then the universe and window masks on the entry bar. One trade per coin at a time, per variant."""
    d = -1 if v["side"] == "short" else 1
    sig = V.signals(P, v, "full", True)
    sdv = V.stop_dist(P, v, sig)
    xl, _ = V.exit_arrays(P, v)
    tg = v.get("tgt")
    tkind, tval = (tg[0], float(tg[1])) if tg else (None, 0.0)
    rows = {k: [] for k in ("plain", "pool", "f618", "f75")}   # (i, k, r, pct, status) status 0 filled, 1 unfilled, 2 invalid, 3 filled+stop moved
    free = {k: -1 for k in rows}
    for n_, j in enumerate(sig):
        i = j + 1
        dist = sdv[n_]
        if not (dist > 0 and np.isfinite(dist)) or P.is_last[j]:
            continue
        slip = P.slip[i] * cm
        entry = P.o[i] * (1 + d * slip)
        stop0 = entry - d * dist
        if tkind is None:
            tgt0 = d * np.inf
        elif tkind == "rr":
            tgt0 = entry + d * dist * tval
        else:
            tgt0 = entry + d * P.atr[j] * tval
        atr = P.atr[j]
        if i >= free["plain"]:
            pnl, k = one_trade(P, i, d, entry, stop0, tgt0, xl, v["ts"], v.get("man"), slip, False)
            rows["plain"].append((i, k, pnl / dist, pnl / entry, 0))
            free["plain"] = k + 1
        if i >= free["pool"]:
            ns = pool_stop(P, j, d, stop0, atr)
            st = stop0 if ns is None else ns
            nd = d * (entry - st)
            pnl, k = one_trade(P, i, d, entry, st, tgt0, xl, v["ts"], v.get("man"), slip, False)
            rows["pool"].append((i, k, pnl / nd, pnl / entry, 0 if ns is None else 3))
            free["pool"] = k + 1
        s0 = j - int(P.X["bar"][j])
        piv = _pivots(P, s0, j, "low" if d > 0 else "high")
        for name, f in (("f618", 0.618), ("f75", 0.75)):
            if i < free[name]:
                continue
            if not piv:
                rows[name].append((i, i, 0.0, 0.0, 2))
                continue
            p, origin = piv[-1]
            ext = max(P.h[p:j + 1]) if d > 0 else min(P.l[p:j + 1])
            lim = ext - f * (ext - origin) if d > 0 else ext + f * (origin - ext)
            st = origin - 0.25 * atr if d > 0 else origin + 0.25 * atr
            oi, li, hi = P.o[i], P.l[i], P.h[i]
            filled = (li <= lim) if d > 0 else (hi >= lim)
            if not filled:
                rows[name].append((i, i, 0.0, 0.0, 1))
                continue
            fp = min(lim, oi) if d > 0 else max(lim, oi)
            nd = d * (fp - st)
            if not nd > 0:
                rows[name].append((i, i, 0.0, 0.0, 2))
                continue
            pnl, k = one_trade(P, i, d, fp, st, tgt0, xl, v["ts"], v.get("man"), slip, True)
            rows[name].append((i, k, pnl / nd, pnl / fp, 0))
            free[name] = k + 1
    out = {}
    for name, rr in rows.items():
        a = np.asarray(rr, float).reshape(-1, 5)
        if len(a):
            ii = a[:, 0].astype(int)
            a = a[P.X[v["uni"]][ii] & V.lib_window(P, win)[ii]]
        st = a[:, 4] if len(a) else np.zeros(0)
        plan = st != 2                      # invalid (no pivot / stop on the wrong side) = no order placed
        fil = (st == 0) | (st == 3)
        r = a[plan, 2] if len(a) else np.zeros(0)
        out[name] = {"plans": int(plan.sum()), "fills": int(fil.sum()), "invalid": int((st == 2).sum()), "stop_moved": int((st == 3).sum()),
                     "mean_r_plan": float(r.mean()) if len(r) else None,
                     "mean_r_fill": float(a[fil, 2].mean()) if fil.any() else None,
                     "win_pct_fills": float(100 * (a[fil, 2] > 0).mean()) if fil.any() else None,
                     "win_pct_plans": float(100 * (r > 0).mean()) if len(r) else None,
                     "mean_net_pct_fill": float(100 * a[fil, 3].mean()) if fil.any() else None,
                     "mean_net_pct_plan": float(100 * a[plan, 3].mean()) if len(r) else None}
    return out


def selfcheck(P, v: dict) -> float:
    """Max |R difference| between one_trade (plain entry) and sim.simulate on the same unblocked signals (should be ~0)."""
    d = -1 if v["side"] == "short" else 1
    sig = V.signals(P, v, "val", False)[:300]
    sd = np.full(P.n, np.nan)
    sd[sig] = V.stop_dist(P, v, sig)
    xl, _ = V.exit_arrays(P, v)
    tg = v.get("tgt")
    fn = sim.simulate_short if d < 0 else sim.simulate
    worst = 0.0
    for j in sig:
        if not (sd[j] > 0):
            continue
        one = fn(P, np.asarray([j]), sd, xl, v["ts"], v.get("man"), None, None if tg is None else {"type": tg[0], "value": tg[1]}, 1.0)
        if not len(one["r"]):
            continue
        i = j + 1
        slip = P.slip[i]
        entry = P.o[i] * (1 + d * slip)
        stop0 = entry - d * sd[j]
        tgt0 = d * np.inf if tg is None else (entry + d * sd[j] * tg[1] if tg[0] == "rr" else entry + d * P.atr[j] * tg[1])
        pnl, _k = one_trade(P, i, d, entry, stop0, tgt0, xl, v["ts"], v.get("man"), slip, False)
        worst = max(worst, abs(pnl / sd[j] - one["r"][0]))
    return worst
