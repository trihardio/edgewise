"""Signal generators for every PREREG family (F-SB-P, F-SB-S, F-ORB, F-MIM). F-IM lives in im.py (its own exit loop).

Each generator returns sim.Signal lists per instrument; decisions use closed bars only (minute m's bar has closed at
the decision). RTH minute m = bar starting 09:30 + m minutes, New York time.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import common as C
from common import TICK, sim

FAR = None


def _sig(i, side, kind, level, stop, target, flat_by, expire=None, **meta):
    return sim.Signal(i=int(i), side=int(side), kind=kind, level=float(level), stop=float(stop),
                      target=float(target), flat_by=flat_by, expire=expire, meta=meta)


def _days(inst, day_filter=None):
    g = C.grid(inst)
    for d in np.flatnonzero(g["tradable"]):
        if day_filter is not None and not day_filter(inst, d):
            continue
        yield g, d


# ── F-ORB ───────────────────────────────────────────────────────
def orb(inst: str, n: int, form: str, day_filter=None, rr: float = 10.0) -> list:
    out = []
    for g, d in _days(inst, day_filter):
        o0, cN = g["open"][d, 0], g["close"][d, n - 1]
        hi, lo = np.nanmax(g["high"][d, :n]), np.nanmin(g["low"][d, :n])
        i = g["P"][d, n - 1]
        if i < 0 or np.isnan(o0) or np.isnan(cN) or cN == o0:
            continue
        side = 1 if cN > o0 else -1
        flat = C.at(inst, d, "16:00")
        if form == "A":
            stop = lo - TICK if side > 0 else hi + TICK
            ref = cN
            risk = abs(ref - stop)
            if risk <= 0:
                continue
            out.append(_sig(i, side, "market", np.nan, stop, ref + side * rr * risk, flat, adr=g["ADR"][d]))
        else:
            lvl = hi if side > 0 else lo
            stop = lvl - side * 0.10 * g["ADR"][d]
            out.append(_sig(i, side, "stop", lvl, stop, np.nan, flat, expire=flat, adr=g["ADR"][d]))
    return out


# ── F-MIM ───────────────────────────────────────────────────────
def _a30(g):
    rng = np.nanmax(g["high"][:, 360:], axis=1) - np.nanmin(g["low"][:, 360:], axis=1)
    return pd.Series(rng).rolling(14, min_periods=14).mean().shift(1).to_numpy()


def _ret_sd(g):
    r = pd.Series(g["C"]).pct_change()
    return r.rolling(14, min_periods=14).std().shift(1).to_numpy()


def mim(inst: str, version: str, day_filter=None) -> list:
    out = []
    g0 = C.grid(inst)
    a30, sd = _a30(g0), _ret_sd(g0)
    for g, d in _days(inst, day_filter):
        cp = g["Cp"][d]
        dm = 379 if version == "M4" else 359
        x = g["close"][d, dm]
        i = g["P"][d, dm]
        if i < 0 or np.isnan(x) or np.isnan(cp) or np.isnan(a30[d]):
            continue
        r = x / cp - 1
        if version in ("M1", "M4"):
            side = np.sign(r)
        elif version == "M2":
            r1 = g["close"][d, 29] / cp - 1
            r12 = x / g["close"][d, 329] - 1
            side = np.sign(r1) if np.sign(r1) == np.sign(r12) else 0
        elif version == "M3":
            side = np.sign(r) if abs(r) > sd[d] else 0
        if not side or np.isnan(side):
            continue
        out.append(_sig(i, side, "market", np.nan, x - side * a30[d], np.nan, C.at(inst, d, "16:00"), adr=g["ADR"][d]))
    return out


# ── F-SB-P: Powell 10 AM key open ─────────────────────────────────
def _news_sets():
    n = C.news()
    return n["FOMC"], n["NFP"], n["CPI"]


def powell_filter(inst, d, side, m) -> bool:
    """His four 'bad price action' filters (PREREG): Monday, overnight expansion, FOMC / day before NFP, ES correlation."""
    g = C.grid(inst)
    day = pd.Timestamp(g["days"][d])
    if day.weekday() == 0:
        return False
    if not np.isnan(g["ONR_med20"][d]) and g["ONR"][d] > 2 * g["ONR_med20"][d]:
        return False
    fomc, nfp, _ = _news_sets()
    if day.date() in fomc:
        return False
    nxt = g["days"][d + 1] if d + 1 < len(g["days"]) else None
    if nxt is not None and nxt in nfp:
        return False
    e = C.grid("ES")
    j = e["days"].get_indexer([g["days"][d]])[0]
    if j < 0:
        return False
    k = e["open"][j, 30]
    if side < 0:
        return bool(np.nanmax(e["high"][j, 30:m + 1]) > k)
    return bool(np.nanmin(e["low"][j, 30:m + 1]) < k)


def _dol(g, d, side, upto, ref):
    """Nearest untaken draw on liquidity beyond `ref` (09:30-10:00 extreme, overnight extreme, prior RTH extreme)."""
    if side < 0:
        low_since = np.nanmin(g["low"][d, :upto + 1])
        low_10 = np.nanmin(g["low"][d, 30:upto + 1])
        c = []
        or_lo = np.nanmin(g["low"][d, :30])
        if low_10 > or_lo:
            c.append(or_lo)
        for v in (g["ONL"][d], g["Lp"][d]):
            if not np.isnan(v) and low_since > v:
                c.append(v)
        c = [v for v in c if v < ref]
        return max(c) if c else np.nan
    high_since = np.nanmax(g["high"][d, :upto + 1])
    high_10 = np.nanmax(g["high"][d, 30:upto + 1])
    c = []
    or_hi = np.nanmax(g["high"][d, :30])
    if high_10 < or_hi:
        c.append(or_hi)
    for v in (g["ONH"][d], g["Hp"][d]):
        if not np.isnan(v) and high_since < v:
            c.append(v)
    c = [v for v in c if v > ref]
    return min(c) if c else np.nan


def powell(inst: str, entry: str = "E1", filters: bool = False, stop_mode: str = "high",
           window_end: int = 89, flat_hhmm: str = "14:00", day_filter=None, target_mode: str = "dol") -> list:
    out = []
    for g, d in _days(inst, day_filter):
        K = g["open"][d, 30]
        if np.isnan(K):
            continue
        M = 0.05 * g["ADR"][d]
        flat = C.at(inst, d, flat_hhmm)
        exp = C.at(inst, d, "11:00") if window_end == 89 else C.ts(inst, d, window_end + 1)
        for side in (-1, 1):
            hi, lo, cl = g["high"][d], g["low"][d], g["close"][d]
            for m in range(34, window_end + 1, 5):
                if np.isnan(cl[m]):
                    continue
                if side < 0:
                    seg = hi[30:m + 1]
                    H = np.nanmax(seg)
                    if not (cl[m] < K and H - K >= M):
                        continue
                    kh = 30 + int(np.nanargmax(seg))
                    if np.sum(cl[kh:m + 1] < K) < 2:
                        continue
                    ext = H
                else:
                    seg = lo[30:m + 1]
                    L = np.nanmin(seg)
                    if not (cl[m] > K and K - L >= M):
                        continue
                    kl = 30 + int(np.nanargmin(seg))
                    if np.sum(cl[kl:m + 1] > K) < 2:
                        continue
                    ext = L
                if filters and not powell_filter(inst, d, side, m):
                    break
                sig = _powell_entry(g, inst, d, side, m, K, ext, entry, stop_mode, window_end, flat, exp, target_mode)
                if sig is not None:
                    out.append(sig)
                break  # the first trigger per side only
    return out


def _powell_entry(g, inst, d, side, m, K, ext, entry, stop_mode, window_end, flat, exp, target_mode="dol"):
    i = g["P"][d, m]
    if i < 0:
        return None
    meta = dict(adr=g["ADR"][d], K=K)
    if entry == "E1":
        ref, kind, lvl, upto = K, "limit", K, m
        stop = ext + TICK if side < 0 else ext - TICK
    elif entry == "E2":
        ref, kind, lvl, upto = g["close"][d, m], "market", np.nan, m
        stop = ext + TICK if side < 0 else ext - TICK
    else:  # E3 rejection block
        hi, lo, cl, op = g["high"][d], g["low"][d], g["close"][d], g["open"][d]
        j = None
        for k in range(m + 1, window_end + 1):
            if np.isnan(cl[k]):
                continue
            if side < 0 and hi[k] >= K and cl[k] < K and cl[k] < op[k]:
                j = k
                break
            if side > 0 and lo[k] <= K and cl[k] > K and cl[k] > op[k]:
                j = k
                break
        if j is None or g["P"][d, j] < 0:
            return None
        i, ref, kind, lvl, upto = g["P"][d, j], cl[j], "market", np.nan, j
        stop = hi[j] + TICK if side < 0 else lo[j] - TICK
    risk = abs(ref - stop)
    if risk <= 0 or (stop - ref) * side >= 0:
        return None
    tgt = _dol(g, d, side, upto, ref) if target_mode == "dol" else ref + side * 2 * risk
    if stop_mode == "rr5":
        if np.isnan(tgt):
            return None  # DEVIATIONS D2: P5 needs a draw on liquidity to size from
        dist = max(abs(ref - tgt) / 5, 0.03 * g["ADR"][d])
        stop = ref - side * dist
        risk = dist
    if np.isnan(tgt):
        tgt = ref + side * 5 * risk
    elif abs(tgt - ref) / risk < 1.0:
        return None
    return _sig(i, side, kind, lvl, stop, tgt, flat, expire=exp if kind == "limit" else None, **meta)


# ── F-SB-S: ICT Silver Bullet ────────────────────────────────────
def silver_bullet(inst: str, windows=("10:00",), tf: str = "1m", target: str = "dol", day_filter=None) -> list:
    b = C.bars(inst)
    t = b.index.asi8
    h, lo, c = (b[k].to_numpy(float) for k in ("high", "low", "close"))
    out = []
    for g, d in _days(inst, day_filter):
        for w in windows:
            w0 = C.at(inst, d, w)
            a0, a1 = np.searchsorted(t, (w0 - pd.Timedelta("60min")).value), np.searchsorted(t, w0.value)
            e1 = np.searchsorted(t, (w0 + pd.Timedelta("60min")).value)
            if a1 - a0 < 50:  # the prior hour must be there; the window's own bars are not known in advance
                continue      # (an `e1 - a1 < 50` check here was lookahead, caught by proof.py truncation)
            PH, PL = h[a0:a1].max(), lo[a0:a1].min()
            wend = w0 + pd.Timedelta("60min")
            flat = wend + pd.Timedelta("60min")
            for side in (-1, 1):
                sw = np.flatnonzero(h[a1:e1] > PH) if side < 0 else np.flatnonzero(lo[a1:e1] < PL)
                if len(sw) == 0:
                    continue
                s = a1 + sw[0]
                sig = _sb_fvg(t, h, lo, c, s, e1, side, tf, PH, PL, target, flat, wend, g["ADR"][d])
                if sig is not None:
                    out.append(sig)
    return out


def _sb_fvg(t, h, lo, c, s, e1, side, tf, PH, PL, target, flat, wend, adr):
    if tf == "1m":
        bars = [(k, h[k], lo[k], k) for k in range(s, e1)]
    else:  # 5m clock-aligned bars, built from the 1m bars of the window from the 5m bar holding the sweep
        st = pd.DatetimeIndex(t[s:e1]).floor("5min").asi8
        bars = []
        for key in np.unique(st):
            ks = np.flatnonzero(st == key) + s
            if pd.Timestamp(key) < pd.Timestamp(t[s]).floor("5min"):
                continue
            bars.append((ks[0], h[ks].max(), lo[ks].min(), ks[-1]))
        # the 5m bar holding the sweep starts before the sweep minute: include its earlier minutes
        if bars:
            k0 = int(np.searchsorted(t, pd.Timestamp(t[s]).floor("5min").value))
            bars[0] = (k0, h[k0:bars[0][3] + 1].max(), lo[k0:bars[0][3] + 1].min(), bars[0][3])
    for j in range(2, len(bars)):
        a, cc = bars[j - 2], bars[j]
        dec = cc[3]
        if side < 0 and a[2] - cc[1] >= TICK:
            lvl = cc[1]
            stop = h[s:dec + 1].max() + TICK
            tgt = PL if target == "dol" else lvl - 2 * (stop - lvl)
            if c[dec] <= PL and target == "dol":
                return None
        elif side > 0 and cc[2] - a[1] >= TICK:
            lvl = cc[2]
            stop = lo[s:dec + 1].min() - TICK
            tgt = PH if target == "dol" else lvl + 2 * (lvl - stop)
            if c[dec] >= PH and target == "dol":
                return None
        else:
            continue
        risk = abs(lvl - stop)
        if risk <= 0 or abs(tgt - lvl) / risk < 1.0 or (tgt - lvl) * side <= 0:
            return None
        return _sig(dec, side, "limit", lvl, stop, tgt, flat, expire=wend, adr=adr)
    return None
