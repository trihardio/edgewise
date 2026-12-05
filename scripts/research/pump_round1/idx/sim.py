"""Pump round 1, IDX agent: vectorised bar-by-bar trade simulator over the global panel (panel.py).

Mirrors the app engine (backtest/engine.py): signal on a closed bar -> fill at the NEXT open; stop checked intrabar, a gap
through it fills at the open; fees 0.15% buy / 0.25% sell; slippage per side; stop-first when a bar touches both; break-even
level = entry*(1 + fees + 2*slip); partials, BE and SL+ move stops from the NEXT bar on, from bars closed before.
Added here (protocol): IDX locks.
  * entry: the fill bar is the first bar after the signal that is not up-locked (panel.nxt_up), at its open; more than
    W bars of waiting = the entry never fills (dropped and counted).
  * exits: a sell (stop hit, rule exit, time exit) on a down-locked bar does not fill; it fills at the open of the first
    later bar that is not down-locked (panel.nxt_dn). Counted as blocked exits.
Cost model: slip per side = max(10 bps, one IDX tick / price) ("tick"), or 10 bps flat ("flat", what the app engine does);
`mult` scales fees and slippage (2.0 = the 2x-costs check). IDX tick table: <200 Rp1, <500 Rp2, <2000 Rp5, <5000 Rp10,
else Rp25 (prices are Yahoo-adjusted, so the tick is approximate).
Per-share accounting (qty = 1): pct = net pnl / entry, r = net pnl / (entry - stop0); the demo account re-sizes in lots.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

W_MAX = 5  # an entry that waits more than 5 sessions on an up-locked bar is dropped (stale signal)
REASONS = ["stop", "stop_gap", "rule", "time", "end_of_data", "target", "stop_blocked", "rule_blocked"]


@dataclass(frozen=True)
class Cost:
    buy: float = 0.0015
    sell: float = 0.0025
    slip: float = 0.001
    tick: bool = True
    mult: float = 1.0

    def s(self, p: np.ndarray) -> np.ndarray:
        t = np.where(p < 200, 1.0, np.where(p < 500, 2.0, np.where(p < 2000, 5.0, np.where(p < 5000, 10.0, 25.0))))
        base = np.maximum(self.slip, t / p) if self.tick else np.full_like(p, self.slip)
        return base * self.mult

    @property
    def bf(self) -> float:
        return self.buy * self.mult

    @property
    def sf(self) -> float:
        return self.sell * self.mult


@dataclass(frozen=True)
class Exit:
    stop: tuple = ("pct", 0.08)        # ("pct", p): distance p*close(signal bar) | ("atr", m): m*ATR14(signal bar)
    rules: tuple = ("lowbreak",)       # lowbreak | trail:<x> (close <= max close since entry*(1-x)) | sma:<n>
    tmax: int = 10                     # time exit at the open after tmax sessions held (engine: time_stop_bars)
    manage: str = "plain"              # plain | be | part_be | lock
    target_r: float | None = None

    def key(self) -> str:
        return f"{self.stop[0]}{self.stop[1]}|{'+'.join(self.rules)}|t{self.tmax}|{self.manage}|tg{self.target_r}"


def simulate(G, cand: np.ndarray, ex: Exit, cost: Cost = Cost()) -> dict[str, np.ndarray]:
    """One outcome per candidate signal bar (global index). Arrays aligned to `cand`; `ok` false = no trade."""
    nc = len(cand)
    out = {k: np.full(nc, np.nan) for k in ("E", "S", "pct", "r")}
    out |= {"ok": np.zeros(nc, bool), "e": np.full(nc, -1), "x": np.full(nc, -1), "bars": np.zeros(nc, int),
            "reason": np.full(nc, -1), "wait": np.zeros(nc, int), "why": np.zeros(nc, int), "xblock": np.zeros(nc, int)}
    # why: 0 trade, 1 no next bar, 2 entry never fills (up-locked > W), 3 bad stop
    t = np.asarray(cand)
    e1 = t + 1
    has = e1 <= G.end[t]
    e = np.where(has, G.nxt_up[np.minimum(e1, G.n - 1)], -1)
    out["why"][~has] = 1
    wait = e - e1
    nofill = has & ((e < 0) | (wait > W_MAX))
    out["why"][nofill] = 2
    ok = has & ~nofill
    out["wait"] = np.where(ok, wait, 0)
    ei = np.flatnonzero(ok)
    if len(ei) == 0:
        return out
    ee = e[ei]
    Eraw = G.o[ee]
    E = Eraw * (1 + cost.s(Eraw))
    # the engine's rule: stop = fill - distance, the distance measured at the signal bar (DSL stop type percent / atr)
    dist = ex.stop[1] * (G.c[t[ei]] if ex.stop[0] == "pct" else G.atr14[t[ei]])
    S = E - dist
    good = (S > 0) & (dist > 0) & np.isfinite(S) & (E > 0)
    out["why"][ei[~good]] = 3
    ei, ee, E, S = ei[good], ee[good], E[good], S[good]
    out["ok"][ei] = True
    out["e"][ei], out["E"][ei], out["S"][ei] = ee, E, S
    R = E - S
    be_lvl = E * (1 + cost.bf + cost.sf + 2 * cost.s(E))
    trails = [float(r.split(":")[1]) for r in ex.rules if r.startswith("trail")]
    smas = [int(r.split(":")[1]) for r in ex.rules if r.startswith("sma")]
    lowb = "lowbreak" in ex.rules
    # alive subset
    ix = np.arange(len(ei))           # position in the arrays above
    stop = S.copy()
    best = np.full(len(ei), -np.inf)
    maxc = np.full(len(ei), -np.inf)
    pend = np.zeros(len(ei), bool)
    taken = np.zeros(len(ei), bool)    # partial at +1R taken
    realized = np.zeros(len(ei))       # sum of q_i * (net sale price - entry) over partial legs
    qrem = np.ones(len(ei))
    fin = {k: np.zeros(len(ei)) for k in ("net", "x", "reason", "xblock")}
    done = np.zeros(len(ei), bool)

    def finish(sel: np.ndarray, j: np.ndarray, px: np.ndarray, reason: int | np.ndarray, blocked: np.ndarray | int = 0):
        """Close alive-subset rows `sel` (positions in the full arrays) selling at price px on bar j."""
        fill = px * (1 - cost.s(px))
        net = realized[sel] + qrem[sel] * (fill * (1 - cost.sf) - E[sel]) - E[sel] * cost.bf
        fin["net"][sel], fin["x"][sel], fin["reason"][sel], fin["xblock"][sel] = net, j, reason, blocked
        done[sel] = True

    alive = np.arange(len(ei))
    for k in range(0, ex.tmax + W_MAX + 12):
        if len(alive) == 0:
            break
        a = alive
        j = ee[a] + k
        endv = G.end[ee[a]]
        # past the data: close at the last close
        past = j > endv
        if past.any():
            finish(a[past], endv[past], G.c[endv[past]], 4)
        a, j = a[~past], j[~past]
        if len(a) == 0:
            break
        # 1) pending exit (rule decided on close j-1, or the time stop) -> open of this bar, or of the next unlocked one
        if k >= 1:
            go = pend[a] | (k >= ex.tmax)
            if go.any():
                s_, jj = a[go], j[go]
                m = G.nxt_dn[jj]
                bad = m < 0
                if bad.any():
                    finish(s_[bad], G.end[jj[bad]], G.c[G.end[jj[bad]]], 4)
                m_ok = ~bad
                if m_ok.any():
                    rs = np.where(pend[s_[m_ok]], 2, 3)
                    blk = (m[m_ok] - jj[m_ok])
                    finish(s_[m_ok], m[m_ok], G.o[m[m_ok]], rs, blk)
                a, j = a[~go], j[~go]
        if len(a) == 0:
            alive = a
            break
        # 2) management from bars closed before this one
        if k >= 1 and ex.manage != "plain":
            reached = (best[a] - E[a]) / R[a]
            if ex.manage in ("be", "part_be", "lock"):
                up = reached >= 1.0
                stop[a] = np.where(up, np.maximum(stop[a], be_lvl[a]), stop[a])
            if ex.manage == "lock":
                up2 = reached >= 2.0
                stop[a] = np.where(up2, np.maximum(stop[a], E[a] + 1.0 * R[a]), stop[a])
        # 3) intrabar: stop first, then a +1R partial, then a target
        oj, hj, lj = G.o[j], G.h[j], G.l[j]
        st = stop[a]
        hit = (oj <= st) | (lj <= st)
        if ex.manage == "part_be":
            lvl = E[a] + R[a]
            p_ = (~hit) & (~taken[a]) & (hj >= lvl)
            if p_.any():
                sp = a[p_]
                px = np.maximum(lvl[p_], oj[p_])
                fill = px * (1 - cost.s(px))
                realized[sp] += 0.5 * (fill * (1 - cost.sf) - E[sp])
                qrem[sp] = 0.5
                taken[sp] = True
        if hit.any():
            s_, jj = a[hit], j[hit]
            blocked = G.lock_dn[jj]
            if blocked.any():  # stop touched on a down-locked bar: no fill; the next unlocked open
                sb, jb = s_[blocked], jj[blocked]
                m = G.nxt_dn[np.minimum(jb + 1, G.n - 1)]
                m = np.where(jb + 1 <= G.end[jb], m, -1)
                bad = m < 0
                if bad.any():
                    finish(sb[bad], G.end[jb[bad]], G.c[G.end[jb[bad]]], 4)
                if (~bad).any():
                    finish(sb[~bad], m[~bad], G.o[m[~bad]], 6, m[~bad] - jb[~bad])
            ns = ~blocked
            if ns.any():
                sn, jn = s_[ns], jj[ns]
                gap = G.o[jn] <= stop[sn]
                px = np.where(gap, G.o[jn], stop[sn])
                finish(sn, jn, px, np.where(gap, 1, 0))
        keep = ~hit
        a, j, oj, hj = a[keep], j[keep], oj[keep], hj[keep]
        if ex.target_r is not None and len(a):
            tg = E[a] + ex.target_r * R[a]
            th = hj >= tg
            if th.any():
                finish(a[th], j[th], np.maximum(tg[th], oj[th]), 5)
                a, j, hj = a[~th], j[~th], hj[~th]
        if len(a) == 0:
            alive = a
            continue
        # 4) best / max close, 5) rule decisions at this close
        best[a] = np.maximum(best[a], hj)
        cj = G.c[j]
        maxc[a] = np.maximum(maxc[a], cj)
        d = np.zeros(len(a), bool)
        if lowb:
            d |= cj < G.l[j - 1]
        for x in trails:
            d |= cj <= maxc[a] * (1 - x)
        for n_ in smas:
            sm = G.sma3[j] if n_ == 3 else G.sma5[j]
            d |= cj < sm
        pend[a] = d
        alive = a
    assert done.all(), "unresolved trades"
    out["x"][ei] = fin["x"].astype(int)
    out["reason"][ei] = fin["reason"].astype(int)
    out["xblock"][ei] = fin["xblock"].astype(int)
    out["pct"][ei] = 100 * fin["net"] / E
    out["r"][ei] = fin["net"] / R
    out["bars"][ei] = fin["x"].astype(int) - ee + 1
    return out
