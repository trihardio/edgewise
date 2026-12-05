"""Vectorised 1 h trade simulator mirroring edgewise.backtest.engine.run, as round 7's listing/sim.py does (a search
tool; finalists are re-run on the real engine).

Per trade: entry at the open of bar i (the bar after the signal) with slippage; stop = entry -/+ dist (dist is the
stop distance in price units from the signal bar, as the DSL's atr/expr stops); bars 0..ts-1 are checked for the stop
(gap through = fill at the open), partial take-profits, then the target; the stop moves only from bar 1, using the
best price up to the bar before (break-even = entry plus 2 fees and 2 slippages, SL+ locks, ATR trail behind the best
price after `after_r`); at bar ts the trade closes at the open (time stop). A missing hour ends the trade at the last
close before it. One position per coin at a time (a signal while in a trade is dropped).

Costs, as the app charges a Binance `.P` symbol: taker 0.05% a side, slippage 2 bps (BTC, ETH) or 10 bps (alts), all
x `cm`. Funding: the coin's real settlements (a long pays a positive rate, a short receives it) on the open price of the
settlement's hour, a payment x `cm` (a receipt is never scaled up); before the coin's first settlement, the engine's flat 0.01% per 8 h charged to both sides.
Settlements in bars 0 .. exit-1 are charged, and in the exit bar too when the exit is intrabar.
R = net P&L per unit / dist.
"""

from __future__ import annotations

import numpy as np

FEE = 0.0005
SLIP_MAJOR, SLIP_ALT = 0.0002, 0.0010
FLAT_H = 0.0001 / 8


def first_true(m: np.ndarray, default: int) -> np.ndarray:
    any_ = m.any(axis=1)
    return np.where(any_, m.argmax(axis=1), default)


def simulate(P, ent: np.ndarray, d: int, dist: np.ndarray, x: dict, cm: float = 1.0,
             real_funding: bool = True) -> dict[str, np.ndarray]:
    """Trades entering at flat rows `ent` (no sequencing here). x: ts (time stop bars), tg ('rr2', 'rr3', 'none'),
    parts [(at_r, frac)], be (R or None), locks [(at_r, to_r)], trail (mult, after_r) or None.
    Returns r (net R, NaN = no trade), k (exit offset), why (0 stop, 2 time, 3 gap/end, 5 target)."""
    ent = np.asarray(ent, np.int64)
    dist = np.asarray(dist, float)
    N, H = len(ent), int(x["ts"])
    out_r = np.full(N, np.nan)
    if N == 0:
        return {"r": out_r, "k": np.zeros(0, np.int64), "why": np.zeros(0, np.int8)}
    off = np.arange(H + 1)
    idx = ent[:, None] + off[None, :]
    lim = P.end[ent][:, None]
    inside = idx <= lim
    idc = np.minimum(idx, lim)
    O, Hh, L, C = P.o[idc], P.h[idc], P.l[idc], P.c[idc]
    bad = ~inside | np.isnan(O)
    slip = np.where(P.major[ent], SLIP_MAJOR, SLIP_ALT) * cm
    fee = FEE * cm
    e = O[:, 0] * (1 + d * slip)
    ok = np.isfinite(e) & (dist > 0) & np.isfinite(dist) & (e - d * dist > 0)
    dd = np.where(ok, dist, 1.0)[:, None]
    E = e[:, None]
    uo = d * (O - E) / dd
    ub = (Hh - E) / dd if d == 1 else (E - L) / dd
    uw = (L - E) / dd if d == 1 else (E - Hh) / dd
    uc = d * (C - E) / dd
    ub_f = np.where(bad, -np.inf, ub)
    reached = np.maximum(0.0, np.maximum.accumulate(ub_f, axis=1))
    reached = np.concatenate([np.zeros((N, 1)), reached[:, :-1]], axis=1)       # best up to the bar before
    stop = np.full((N, H + 1), -1.0)
    if x.get("be") is not None:
        be_lvl = (e * (2 * fee + 2 * slip) / np.where(ok, dist, 1.0))[:, None]
        stop = np.where(reached >= x["be"], np.maximum(stop, be_lvl), stop)
    for at, to in x.get("locks") or []:
        stop = np.where(reached >= at, np.maximum(stop, to), stop)
    if x.get("trail"):
        m, after = x["trail"]
        prev_atr = P.atr14[np.maximum(idc - 1, 0)] / dd
        tr = reached - m * prev_atr
        stop = np.where((reached >= after) & np.isfinite(tr), np.maximum(stop, tr), stop)
    stop[:, 0] = -1.0
    stop = np.maximum.accumulate(stop, axis=1)          # the engine never loosens a stop
    hs = ((uo <= stop) | (uw <= stop)) & ~bad
    hs[:, H] = False
    tg = x.get("tg", "none")
    T = float(tg[2:]) if tg.startswith("rr") else np.inf
    ht = (ub >= T) & ~hs & ~bad
    ht[:, H] = False
    kb = first_true(bad, H + 1)
    ks = first_true(hs, H + 1)
    kt = first_true(ht, H + 1)
    kx = np.minimum(np.minimum(ks, kt), H)
    gap = kb <= kx                                        # a missing hour (or the coin's end) before the exit
    rows = np.arange(N)
    why = np.where(ks <= kt, 0, 5).astype(np.int8)
    why = np.where(kx == H, 2, why)
    xr = np.where(why == 0, np.where(uo[rows, np.minimum(ks, H)] <= stop[rows, np.minimum(ks, H)],
                                     uo[rows, np.minimum(ks, H)], stop[rows, np.minimum(ks, H)]), 0.0)
    xr = np.where(why == 5, np.maximum(T if np.isfinite(T) else 0.0, uo[rows, np.minimum(kt, H)]), xr)
    xr = np.where(why == 2, uo[rows, H], xr)
    kgap = np.maximum(kb - 1, 0)
    xr = np.where(gap, uc[rows, kgap], xr)
    kx = np.where(gap, kgap, kx)
    why = np.where(gap, 3, why)
    ok &= kb > 0
    # partials
    q_rem = np.ones(N)
    part_pnl = np.zeros(N)
    kp_first = np.full(N, H + 1)
    allowed = (off[None, :] <= kx[:, None]) & ~hs & ~bad & ~((why == 2)[:, None] & (off[None, :] == H))
    for at, frac in x.get("parts") or []:
        hp = (ub >= at) & allowed
        kp = first_true(hp, H + 1)
        took = (kp <= kx) & (q_rem > frac + 1e-12)
        q = np.where(took, np.minimum(frac, q_rem), 0.0)
        fr_ = np.maximum(at, uo[rows, np.minimum(kp, H)])
        px = E[:, 0] + d * fr_ * dd[:, 0]
        fill = px * (1 - d * slip)
        part_pnl += q * (d * (fill - E[:, 0]) - fill * fee)
        q_rem -= q
        kp_first = np.where(took, np.minimum(kp_first, kp), kp_first)
    # exit
    xpx = E[:, 0] + d * xr * dd[:, 0]
    xfill = xpx * (1 - d * slip)
    pnl = part_pnl + q_rem * (d * (xfill - E[:, 0]) - xfill * fee) - E[:, 0] * fee
    # funding
    fr = P.fr[idc]
    fok = P.fok[idc]
    per_bar = np.where(fok, d * fr * O, FLAT_H * O)               # cost to the position, per unit
    per_bar = np.where(per_bar > 0, per_bar * cm, per_bar)         # cost stress scales what is paid, never a receipt
    if not real_funding:                                          # the engine's flat charge on the entry notional
        per_bar = np.broadcast_to(FLAT_H * E * cm, O.shape)
    per_bar = np.where(bad, 0.0, per_bar)
    last_charged = np.where(np.isin(why, (0, 5, 3)), kx, kx - 1)  # exit at the open: that bar's settlement not charged
    charged = off[None, :] <= last_charged[:, None]
    full_q = off[None, :] <= np.minimum(kp_first, H + 1)[:, None]
    w = np.where(full_q, 1.0, q_rem[:, None])
    pnl -= np.nansum(np.where(charged, per_bar * w, 0.0), axis=1)
    out_r = np.where(ok, pnl / np.where(ok, dist, 1.0), np.nan)
    return {"r": out_r, "k": kx, "why": why, "e": e, "pct": 100 * pnl / np.where(ok, e, 1.0)}


def sequence(P, ent: np.ndarray, k: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Boolean mask of trades taken one at a time per coin (ent sorted by coin then time)."""
    order = np.lexsort((ent, P.code[ent]))
    keep = np.zeros(len(ent), bool)
    free = {}
    for j in order:
        if not np.isfinite(r[j]):
            continue
        c = P.code[ent[j]]
        if ent[j] >= free.get(c, -1):
            keep[j] = True
            free[c] = ent[j] + k[j] + 1
    return keep

