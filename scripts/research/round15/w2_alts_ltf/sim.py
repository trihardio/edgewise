"""Vectorised trade walker, engine conventions (src/edgewise/backtest/engine.py; reconciled in reconcile.py).

`walk` simulates many independent signals on one coin at once. Entry types: "E1" market at the next open (slipped),
"E2" resting limit (signal close -/+ lim_off; maker fee, no slippage, fills only when the bar trades THROUGH the limit
by one tick; stop and target keep the signal's prices; cancelled when a bar opens past the stop or the target trades
first; no target on the fill bar), "E3" stop entry through the signal bar's high/low (+/- one tick; market fill,
slipped; stop and target from the fill at the signal distance). Exits: stop first inside a bar, a gap through the
stop fills at the open, target at its price (or the open when gapped past), time exit at the open H bars after the
fill bar, optional break-even at +1R (engine formula) and 50% partial at +1R. Every taker fill pays FEE + slippage.
R = (side x (exit - entry) - fees - funding) / |entry - stop|.
"""
from __future__ import annotations

import numpy as np

import common as C


def walk(bars: dict, sym: str, t: np.ndarray, side: np.ndarray, dist: np.ndarray, etype: str, H: int,
         live: int = 0, lim_off: np.ndarray | None = None, target_r: float = 2.0, be: bool = False,
         partial: bool = False, cost_mult: float = 1.0) -> dict:
    o, h, l, c, tk, seg, tns = bars["o"], bars["h"], bars["l"], bars["c"], bars["tick"], bars["seg"], bars["t"]
    n_b = len(o)
    fee, slip, fee_mk = C.FEE * cost_mult, C.SLIP * cost_mult, C.FEE_MAKER * cost_mult
    t = np.asarray(t, np.int64)
    s = np.asarray(side, float)
    dist = np.asarray(dist, float)
    n = len(t)
    last = t + live + H + 1
    ok = (last < n_b) & np.isfinite(dist) & (dist > 0)
    ok[ok] &= seg[t[ok]] == seg[last[ok]]
    filled = np.zeros(n, bool)
    f = np.full(n, -1, np.int64)
    entry = np.full(n, np.nan)
    stop = np.full(n, np.nan)
    tg = np.full(n, np.nan)
    fee_in = np.full(n, fee)
    fb_lim = np.zeros(n, bool)
    oi0 = np.full(n, np.nan)  # the price the fill bar's exits see as its open
    ti = np.where(ok, t, 0)
    if etype == "E1":
        j = ti + 1
        entry = o[j] * (1 + s * slip)
        stop, tg = entry - s * dist, entry + s * target_r * dist
        f, filled, oi0 = np.where(ok, j, -1), ok.copy(), o[j]
    elif etype == "E2":
        lv = c[ti] - s * lim_off
        st, tg_s = c[ti] - s * dist, c[ti] + s * target_r * dist
        alive = ok.copy()
        for k in range(1, live + 1):
            j = np.minimum(ti + k, n_b - 1)
            gone = alive & np.where(s > 0, o[j] <= st, o[j] >= st)
            alive &= ~gone
            fill = alive & np.where(s > 0, l[j] < lv - tk[j], h[j] > lv + tk[j])
            px = np.where(s > 0, np.minimum(o[j], lv), np.maximum(o[j], lv))
            entry[fill], f[fill], filled[fill] = px[fill], j[fill], True
            alive &= ~fill
            ran = alive & np.where(s > 0, h[j] >= tg_s, l[j] <= tg_s)
            alive &= ~ran
        stop, tg = np.where(filled, st, np.nan), np.where(filled, tg_s, np.nan)
        fee_in[:] = fee_mk
        fb_lim = filled.copy()
        oi0 = np.where(filled, o[np.maximum(f, 0)], np.nan)
    elif etype == "E3":
        sp = np.where(s > 0, h[ti] + tk[ti], l[ti] - tk[ti])
        alive = ok.copy()
        for k in range(1, live + 1):
            j = np.minimum(ti + k, n_b - 1)
            fill = alive & np.where(s > 0, h[j] >= sp, l[j] <= sp)
            raw = np.where(s > 0, np.maximum(o[j], sp), np.minimum(o[j], sp))
            e = raw * (1 + s * slip)
            entry[fill], f[fill], filled[fill], oi0[fill] = e[fill], j[fill], True, raw[fill]
            alive &= ~fill
        stop, tg = entry - s * dist, entry + s * target_r * dist
    else:
        raise ValueError(etype)

    # exit walk
    act = filled.copy()
    fi = np.where(filled, f, 0)
    d0 = np.abs(entry - stop)
    cur_stop = stop.copy()
    best = entry.copy()
    qty = np.ones(n)
    part_pnl = np.zeros(n)
    part_done = np.zeros(n, bool)
    x_px = np.full(n, np.nan)
    x_bar = np.full(n, -1, np.int64)
    x_intra = np.zeros(n, bool)
    reason = np.zeros(n, np.int8)  # 1 stop, 2 gap, 3 target, 4 time
    for k in range(0, H + 1):
        j = np.minimum(fi + k, n_b - 1)
        if k >= H:
            m = act.copy()
            x_px[m], x_bar[m], reason[m] = o[j][m], j[m], 4
            act &= ~m
            break
        if be and k > 0:
            reached = s * (best - entry) / d0
            bel = entry * (1 + s * (fee + fee) + s * 2 * slip)
            mv = act & (reached >= 1.0)
            cur_stop[mv] = np.where(s[mv] > 0, np.maximum(cur_stop[mv], bel[mv]), np.minimum(cur_stop[mv], bel[mv]))
        oi = np.where(k == 0, oi0, o[j])
        fbl = fb_lim & (k == 0)
        hit = act & np.where(s > 0, (oi <= cur_stop) | (l[j] <= cur_stop), (oi >= cur_stop) | (h[j] >= cur_stop))
        if partial:
            lvl = entry + s * d0
            pt = act & ~hit & ~fbl & ~part_done & np.where(s > 0, h[j] >= lvl, l[j] <= lvl)
            raw = np.where(s > 0, np.maximum(lvl, oi), np.minimum(lvl, oi))
            px = raw * (1 - s * slip)
            part_pnl[pt] = 0.5 * (s[pt] * (px[pt] - entry[pt]) - fee * px[pt])
            qty[pt], part_done[pt] = 0.5, True
        gap = hit & np.where(s > 0, oi <= cur_stop, oi >= cur_stop)
        st_hit = hit & ~gap
        x_px[gap], reason[gap] = oi[gap], 2
        x_px[st_hit], reason[st_hit] = cur_stop[st_hit], 1
        x_bar[hit], x_intra[hit] = j[hit], True
        act &= ~hit
        tgh = act & ~fbl & np.isfinite(tg) & np.where(s > 0, h[j] >= tg, l[j] <= tg)
        tpx = np.where(s > 0, np.where(oi >= tg, oi, tg), np.where(oi <= tg, oi, tg))
        x_px[tgh], x_bar[tgh], x_intra[tgh], reason[tgh] = tpx[tgh], j[tgh], True, 3
        act &= ~tgh
        hb = np.where(fbl, np.maximum(c[j], entry), h[j])
        lb = np.where(fbl, np.minimum(c[j], entry), l[j])
        best = np.where(act, np.where(s > 0, np.maximum(best, hb), np.minimum(best, lb)), best)

    xf = x_px * (1 - s * slip)  # exit fill slipped
    t_in = tns[fi]
    t_out = tns[np.maximum(x_bar, 0)] + np.where(x_intra, 450 * 10**9, 0)
    fsum, flat = C.funding_sum(sym, t_in, t_out)
    pnl = qty * (s * (xf - entry) - fee * xf) - fee_in * entry - s * fsum * entry + part_pnl
    R = np.where(filled, pnl / d0, 0.0)
    return {"ok": ok, "filled": filled, "f": f, "x": x_bar, "R": R, "reason": reason, "entry": entry,
            "d_pct": d0 / entry, "flat_funding": flat & filled, "net_pct": np.where(filled, pnl / entry, 0.0)}


def walk_hedged(cb: dict, bb: dict, sym: str, t: np.ndarray, side: np.ndarray, beta: np.ndarray, unit: np.ndarray,
                etype: str, H: int, lim_off: np.ndarray | None = None, cost_mult: float = 1.0) -> dict:
    """F3: coin leg `side` plus a BTC leg of -side x beta notional, 1h bars on one common grid (cb coin, bb BTC).
    Exit at the open H bars after the fill bar, or at the next open after an hourly close where the hedged mark is at
    or below -unit (a fraction of coin notional; also the R unit). E1 both legs at the next open; E2 coin limit for one
    bar (through by a tick, maker fee), BTC hedge at that bar's close."""
    o, h, l, c, tk, ok_b = cb["o"], cb["h"], cb["l"], cb["c"], cb["tick"], cb["ok"]
    bo, bc_ = bb["o"], bb["c"]
    n_b = len(o)
    fee, slip, fee_mk = C.FEE * cost_mult, C.SLIP * cost_mult, C.FEE_MAKER * cost_mult
    fb_, sb_ = C.FEE * cost_mult, C.SLIP_BTC * cost_mult
    s = np.asarray(side, float)
    t = np.asarray(t, np.int64)
    n = len(t)
    ok = (t + H + 2 < n_b) & np.isfinite(beta) & np.isfinite(unit) & (unit > 0)
    ti = np.where(ok, t, 0)
    ok &= ok_b[np.minimum(ti + H + 2, n_b - 1)] & ok_b[ti + 1]
    j = np.minimum(ti + 1, n_b - 1)
    if etype == "E1":
        filled = ok.copy()
        ec = o[j] * (1 + s * slip)
        eb = bo[j] * (1 - s * sb_)
        fin = np.full(n, fee)
        mark_from = j  # first close checked: the fill bar's close
    else:
        lv = c[ti] - s * lim_off
        filled = ok & np.where(s > 0, l[j] < lv - tk[j], h[j] > lv + tk[j])
        ec = np.where(s > 0, np.minimum(o[j], lv), np.maximum(o[j], lv))
        eb = bc_[j] * (1 - s * sb_)
        fin = np.full(n, fee_mk)
        mark_from = j
    act = filled.copy()
    xb = np.full(n, -1, np.int64)
    for k in range(0, H):
        jj = np.minimum(mark_from + k, n_b - 2)
        mk = s * (c[jj] / ec - 1) - s * beta * (bc_[jj] / eb - 1)
        hit = act & (mk <= -unit) & (k < H - 1)
        xb[hit] = jj[hit] + 1
        act &= ~hit
    xb[act] = np.minimum(mark_from[act] + H, n_b - 1)
    xbi = np.maximum(xb, 0)
    xc = o[xbi] * (1 - s * slip)
    xbt = bo[xbi] * (1 + s * sb_)
    tns = cb["t"]
    t_in, t_out = tns[np.maximum(j, 0)], tns[xbi]
    fc, flat_c = C.funding_sum(sym, t_in, t_out)
    fbtc, _ = C.funding_sum("BTCUSDT", t_in, t_out)
    net = (s * (xc / ec - 1) - fin - fee * xc / ec
           - s * beta * (xbt / eb - 1) - beta * (fb_ + fb_ * xbt / eb)
           - s * fc + s * beta * fbtc)
    R = np.where(filled, net / unit, 0.0)
    return {"ok": ok, "filled": filled, "f": np.where(filled, j, -1), "x": xb, "R": R, "net_pct": np.where(filled, net, 0.0),
            "flat_funding": flat_c & filled, "d_pct": unit}


def self_check() -> None:
    """Hand-made bars: a long E1 trade that hits its 2R target, one that stops, one that times out."""
    n = 30
    t_ns = (np.arange(n, dtype=np.int64) * 900 + 1_700_000_000) * 10**9
    o = np.full(n, 100.0)
    h, l, c = o + 0.5, o - 0.5, o.copy()
    h[3] = 104.0  # bar 3 trades to the target region
    bars = {"o": o, "h": h, "l": l, "c": c, "tick": np.full(n, 0.01), "seg": np.zeros(n, int), "t": t_ns}
    r = walk(bars, "NOFUNDINGUSDT", np.array([1]), np.array([1]), np.array([1.5]), "E1", H=8)
    e = 100 * (1 + C.SLIP)
    tg = e + 3.0
    xf = tg * (1 - C.SLIP)
    want = (xf - e - C.FEE * xf - C.FEE * e - C.FLAT * 0 * e) / 1.5
    assert r["reason"][0] == 3 and abs(r["R"][0] - want) < 1e-9, (r, want)
    l2 = l.copy()
    l2[6] = 97.0
    bars2 = dict(bars, l=l2)
    r2 = walk(bars2, "NOFUNDINGUSDT", np.array([4]), np.array([1]), np.array([1.5]), "E1", H=8)
    assert r2["reason"][0] == 1 and r2["R"][0] < -1.0
    r3 = walk(bars, "NOFUNDINGUSDT", np.array([5]), np.array([1]), np.array([1.5]), "E1", H=4)
    assert r3["reason"][0] == 4 and r3["x"][0] == 6 + 4
    print("sim self-check ok")


if __name__ == "__main__":
    self_check()
