"""X1 = noise-band trend-day capture (Zarattini, Aziz, Barbon 2024; W2's F1 V01) on N-minute bars for every coin.

W2's walker (w2_crypto/f1lib.py run_coin, 1m grid) generalised to a grid of `bm`-minute bars, no other rule change:
- a bar stamped j covers [j, j+1) bars; a decision at a mark reads the CLOSE of session bar j;
- on 1m bars W2 fills at the open of bar j+2 (one 1m bar of latency); here the fill is the open of bar j+1, the first
  bar that starts after the decision (the same minute W2's decision is taken, one minute earlier than W2's fill);
- marks every `interval` minutes, last entry decision strictly before (L - no_entry_last) minutes, as W2;
- after an exit filled in bar gx, the next decision bar is gx (its close comes after the exit), so a stop hit inside a
  bar is never followed by a fill earlier in that bar;
- funding: every stamp in (fill bar, exit bar], real rates; fallback 0.01% per 8h where a coin has no funding file;
- costs: taker fee per exchange, slippage per coin class (lib.SLIP), x k on fee and slippage.
Extra rule knobs (all off in v0) are added for the phase 2 passes; each is named in PASSES.md before it runs.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class Ver:
    name: str
    interval: int = 30          # minutes between decision marks
    trail: str = "vwap"         # "vwap" = max(band, VWAP); "band"
    entry: str = "mkt"
    A: int = 0                  # anchor, minutes after 00:00 UTC
    L: int = 1440               # session length, minutes
    look: int = 14
    target_r: float = 0.0
    cost_gate: float = 0.0      # sigma at the mark >= cost_gate x round trip
    sides: tuple = (1, -1)
    regimes: tuple | None = None
    fast_ok: tuple | None = None
    be: bool = False
    no_entry_last: int = 60
    weekdays: tuple | None = None
    # phase 2 knobs (off by default)
    band_mult: float = 1.0      # band = band_mult x sigma
    min_sig_rt: float = 0.0     # skip a day whose sigma at the first mark < min_sig_rt x round trip (decided at the mark)
    max_trades_day: int = 0     # 0 = no cap; else at most this many entries a session
    no_reverse: bool = False
    exit_every: int = 0         # minutes between trailing-exit checks (0 = the entry marks)
    tiers: tuple | None = None  # allowed liquidity tiers at entry (filled by the caller, see run_coin `tier_of_day`)
    extra: dict = field(default_factory=dict)


class Coin:
    def __init__(self, sym: str, df: pd.DataFrame, bm: int, fee: float, slip: float,
                 fund: pd.Series | None, reg: pd.DataFrame | None, exchange: str = "binance"):
        self.sym, self.bm, self.fee, self.slip, self.exchange = sym, bm, fee, slip, exchange
        bpd = 1440 // bm
        self.bpd = bpd
        df = df[["open", "high", "low", "close", "quote_volume"]].astype(float)
        df = df[~df.index.duplicated()].sort_index()
        i0 = df.index[0]
        first = i0.normalize() + (pd.Timedelta(days=1) if i0 != i0.normalize() else pd.Timedelta(0))
        last = df.index[-1].normalize()
        grid = pd.date_range(first, last, freq=f"{bm}min", inclusive="left", tz="UTC").as_unit("ns")
        df = df.reindex(grid)
        c = df["close"].ffill()
        for k in ("open", "high", "low"):
            df[k] = df[k].fillna(c)
        df["close"] = c
        df["quote_volume"] = df["quote_volume"].fillna(0.0)
        self.t0 = grid[0] if len(grid) else first
        self.ndays = len(grid) // bpd
        n = self.ndays * bpd
        self.o, self.h, self.l, self.c, self.qv = (df[k].to_numpy(float)[:n] for k in
                                                   ("open", "high", "low", "close", "quote_volume"))
        self.tpv = (self.h + self.l + self.c) / 3.0 * self.qv
        self.days = pd.date_range(self.t0, periods=self.ndays, freq="D")
        f = fund if fund is not None else pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC"))
        self.f_g = ((f.index - self.t0) / pd.Timedelta(minutes=bm)).to_numpy(float)
        self.f_v = f.to_numpy(float)
        self.f_cum = np.r_[0.0, np.cumsum(self.f_v)]
        if reg is None:
            self.reg = np.full(self.ndays, "none", dtype=object)
            self.fast = np.full(self.ndays, np.nan)
        else:
            prev = reg.reindex(self.days - pd.Timedelta(days=1))
            self.reg = prev["regime"].fillna("none").to_numpy(object)
            self.fast = prev["fast"].to_numpy(float)

    def funding_sum(self, g0: int, g1: int) -> float:
        a = np.searchsorted(self.f_g, g0, side="right")
        b = np.searchsorted(self.f_g, g1, side="right")
        return float(self.f_cum[b] - self.f_cum[a])


def session(cn: Coin, A: int, L: int, look: int, band_mult: float = 1.0):
    D, B = cn.ndays, cn.bpd
    C = cn.c.reshape(D, B)
    O = cn.o.reshape(D, B)
    if A + L > B:
        raise ValueError("session must end within the day grid")
    c = C[:, A:A + L]
    tpv = cn.tpv.reshape(D, B)[:, A:A + L]
    qv = cn.qv.reshape(D, B)[:, A:A + L]
    anchor = O[:, A]
    prev = anchor.copy() if (A == 0 and L == B) else np.r_[np.nan, C[:-1, A + L - 1]]
    mv = np.abs(c / anchor[:, None] - 1.0)
    cs = np.cumsum(np.vstack([np.zeros((1, L)), mv]), axis=0)
    sig = np.full_like(mv, np.nan)
    if D > look:
        sig[look:] = (cs[look:-1] - cs[:-look - 1]) / look
    sig = sig * band_mult
    hi_ref, lo_ref = np.fmax(anchor, prev), np.fmin(anchor, prev)
    ub = hi_ref[:, None] * (1 + sig)
    lb = lo_ref[:, None] * (1 - sig)
    cq = np.cumsum(qv, axis=1)
    vwap = np.where(cq > 0, np.cumsum(tpv, axis=1) / np.where(cq > 0, cq, 1), np.nan)
    vwap = pd.DataFrame(vwap).T.ffill().T.to_numpy()
    vwap = np.where(np.isnan(vwap), anchor[:, None], vwap)
    return anchor, prev, c, ub, lb, vwap, sig


def _first(mask: np.ndarray) -> int:
    return int(np.argmax(mask)) if mask.any() else -1


def run_coin(cn: Coin, v: Ver, k: float = 1.0, days: np.ndarray | None = None,
             forced: list[tuple[int, int, int]] | None = None, day_ok: np.ndarray | None = None) -> list[dict]:
    """All trades of one coin. `forced` (controls): (day, session bar j of the decision close, side), entering only
    there with no reversal, exiting by the version's rules. `day_ok`: optional bool per day (tier gate)."""
    bm = cn.bm
    assert v.entry == "mkt" and v.A % bm == 0 and v.L % bm == 0 and v.interval % bm == 0, "unsupported version"
    A, L = v.A // bm, v.L // bm
    iv = v.interval // bm
    anchor_a, prev_a, C, UB, LB, VW, SIG = session(cn, A, L, v.look, v.band_mult)
    slip, fee = cn.slip * k, cn.fee * k
    rt = 2 * (cn.fee + cn.slip)
    out: list[dict] = []
    marks = np.arange(iv, L + 1, iv) - 1
    marks = marks[marks <= L - 1]
    last_entry_j = (v.L - v.no_entry_last - 1) // bm - 1
    fdict: dict[int, list[tuple[int, int]]] = {}
    if forced is not None:
        for d, j, sd in forced:
            fdict.setdefault(d, []).append((j, sd))
    rng_days = range(cn.ndays) if days is None else days
    is_mark = np.zeros(L, bool)
    is_mark[marks] = True
    xm = marks if not v.exit_every else (np.arange(v.exit_every // bm, L + 1, v.exit_every // bm) - 1)
    for d in rng_days:
        if d + 1 >= cn.ndays and v.A + v.L >= 1440:
            continue
        if np.isnan(SIG[d, 0]) or np.isnan(prev_a[d]):
            continue
        if forced is None:
            if v.regimes is not None and cn.reg[d] not in v.regimes:
                continue
            if v.fast_ok is not None and cn.fast[d] not in v.fast_ok:
                continue
            if v.weekdays is not None and cn.days[d].dayofweek not in v.weekdays:
                continue
            if day_ok is not None and not day_ok[d]:
                continue
        elif d not in fdict:
            continue
        base = d * cn.bpd + A
        c, ub, lb, vw, sig = C[d], UB[d], LB[d], VW[d], SIG[d]
        anc = anchor_a[d]
        if v.trail == "vwap":
            trL, trS = np.maximum(ub, vw), np.minimum(lb, vw)
        else:
            trL, trS = ub, lb
        entL, entS = c > trL, c < trS
        if v.cost_gate > 0:
            ok = sig >= v.cost_gate * rt
            entL, entS = entL & ok, entS & ok
        if v.min_sig_rt > 0 and forced is None:
            ok = sig >= v.min_sig_rt * rt
            entL, entS = entL & ok, entS & ok
        exL, exS = c < trL, c > trS
        end_g = base + L
        queue = sorted(fdict[d]) if forced is not None else None
        j = 0
        pend_side, pend_j = 0, -1
        n_day = 0
        while True:
            if v.max_trades_day and n_day >= v.max_trades_day and queue is None:
                break
            if pend_side:
                je, side = pend_j, pend_side
                pend_side = 0
            elif queue is not None:
                queue = [q for q in queue if q[0] >= j]
                if not queue:
                    break
                je, side = queue.pop(0)
                if je > last_entry_j:
                    break
            else:
                cand = marks[(marks >= j) & (marks <= last_entry_j)]
                if not len(cand):
                    break
                hitL = entL[cand] if 1 in v.sides else np.zeros(len(cand), bool)
                hitS = entS[cand] if -1 in v.sides else np.zeros(len(cand), bool)
                i = _first(hitL | hitS)
                if i < 0:
                    break
                je = int(cand[i])
                side = 1 if hitL[i] else -1
            gf = base + je + 1
            e = cn.o[gf] * (1 + side * slip)
            S = side * (e / anc - 1)
            if not (S > 0):
                j = je + 1
                continue
            n_day += 1
            stop = anc
            target = e * (1 + side * v.target_r * S) if v.target_r > 0 else None
            jf = gf - base
            x_trail, why_trail, rev = end_g, "time", 0
            ex = exL if side == 1 else exS
            rng = xm[(xm >= jf) & (xm <= L - 1)]
            i = _first(ex[rng]) if len(rng) else -1
            if i >= 0:
                jx = int(rng[i])
                x_trail, why_trail = base + jx + 1, "trail"
                opp = entS[jx] if side == 1 else entL[jx]
                if (queue is None and not v.no_reverse and opp and jx <= last_entry_j and (-side) in v.sides
                        and is_mark[jx]):
                    rev = jx
            hi, lo, op = cn.h[gf:x_trail], cn.l[gf:x_trail], cn.o[gf:x_trail]
            s_hit = (lo <= stop) if side == 1 else (hi >= stop)
            stop_arr = None
            if v.be:
                one = (hi >= e * (1 + S)) if side == 1 else (lo <= e * (1 - S))
                ia = _first(one)
                if ia >= 0 and ia + 1 < len(hi):
                    st2 = e * (1 + side * rt * k)
                    s2 = (lo[ia + 1:] <= st2) if side == 1 else (hi[ia + 1:] >= st2)
                    s_hit = s_hit.copy()
                    s_hit[ia + 1:] |= s2
                    stop_arr = np.full(len(hi), stop)
                    stop_arr[ia + 1:] = st2
            js = _first(s_hit)
            jt = -1
            if target is not None:
                jt = _first((hi >= target) if side == 1 else (lo <= target))
            if js >= 0 and (jt < 0 or js <= jt):
                st = stop if stop_arr is None else stop_arr[js]
                gap = (op[js] <= st) if side == 1 else (op[js] >= st)
                x0, why, gx = (op[js] if (gap and js > 0) else st), ("stop" if st == stop else "be"), gf + js
                rev = 0
            elif jt >= 0:
                gap = (op[jt] >= target) if side == 1 else (op[jt] <= target)
                x0, why, gx = (op[jt] if (gap and jt > 0) else target), "target", gf + jt
                rev = 0
            else:
                gx = x_trail
                x0, why = cn.o[gx], why_trail
            x = x0 * (1 - side * slip)
            gross = side * (x / e - 1)
            fees = fee + fee * (x / e)
            fund = side * cn.funding_sum(gf, gx)
            net = gross - fees - fund
            out.append({"sym": cn.sym, "exchange": cn.exchange, "day": d, "j": je, "side": side, "g_fill": gf,
                        "g_exit": gx, "entry": e, "exit": x, "S": S, "why": why, "gross": gross, "fees": fees,
                        "fund": fund, "net": net, "R": net / S, "regime": cn.reg[d], "fast": cn.fast[d],
                        "sig": float(sig[je])})
            j = gx - base
            if rev:
                pend_side, pend_j = -side, rev
            if gx >= end_g:
                break
    return out


def frame(rows: list[dict], cn: Coin) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    if t.empty:
        return t
    t["time"] = cn.t0 + pd.to_timedelta(t["g_fill"] * cn.bm, unit="min")
    t["exit_time"] = cn.t0 + pd.to_timedelta(t["g_exit"] * cn.bm, unit="min")
    return t
