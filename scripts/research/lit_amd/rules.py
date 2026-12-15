"""LIT AMD inducement model, codified as PREREG.md states it (short side; longs run the same code on inverted prices).

detect(E, s_rule, ...) → inducement events found on structure bars S (E resampled), each with the E-bar indices and
levels the three entries need. signals(...) turns events into sim.Signal objects for one entry type and window.
Everything an event or a signal uses is known at its decision bar's close: S pivots are confirmed 2 S bars later, S
bars are used only after their last E bar closed, and the E scan starts at the first E bar after the confirmation.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from sim import Signal

K = 2              # pivot bars each side
DISP_ATR = 1.5     # displacement of the distribution leg, in S ATRs
LEG_LIFE = 48      # S bars a leg stays live
POS_LO, POS_HI = 0.25, 0.75  # inducement position in the leg range ("middle of the range")
TRIGGER_BARS = 30  # E bars after the sweep for E2/E3
GAP_MIN = 30.0     # a gap longer than this (minutes) ends legs and trades
MIN_RR = 1.0
HOLD = pd.Timedelta(hours=8)
NY = "America/New_York"


@dataclass
class Event:
    side: int          # -1 short (bearish leg), +1 long (mirrored)
    I: float           # inducement level (original prices)
    H: float           # protected extreme
    LL: float          # draw on liquidity (leg extreme at confirmation)
    atr: float
    m_conf: int        # S bar whose close confirmed the inducement
    p: int             # S pivot bar of the inducement
    j0: int            # S BOS bar
    hbar: int          # S bar of the protected extreme
    e_start: int       # first E bar after the confirmation
    e_end: int         # E bar index (exclusive) where the leg dies by age or a gap
    extra: dict = field(default_factory=dict)


def _resample(E: pd.DataFrame, rule: str) -> pd.DataFrame:
    r = E.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"})
    return r.dropna(subset=["open"])


def _atr(h, lo, c, n=14):
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - pc), np.abs(lo - pc)))
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()


def _bear_events(So, Sh, Sl, Sc, Sgap, atr):
    """The bearish state machine on S arrays (already inverted for longs). Returns raw event dicts in S indices."""
    n = len(Sc)
    out = []
    last_sl = None        # (level, pivot index, used)
    leg = None            # dict(j0, H, hbar, LL, exp)
    for m in range(n):
        if Sgap[m]:                       # a gap before bar m: structure restarts
            leg, last_sl = None, None
        # 1. the live leg sees bar m
        if leg is not None:
            if Sh[m] >= leg["H"] or m > leg["exp"]:
                leg = None
            else:
                leg["LL"] = min(leg["LL"], Sl[m])
        # 2. bearish BOS with the swing low confirmed before bar m
        if last_sl is not None and not last_sl[2] and Sc[m] < last_sl[0] and not np.isnan(atr[m]):
            p0 = last_sl[1]
            seg = Sh[p0:m + 1]
            H = float(seg.max())
            hbar = p0 + int(seg.argmax())
            last_sl = (last_sl[0], p0, True)
            if H - Sc[m] >= DISP_ATR * atr[m]:
                leg = dict(j0=m, H=H, hbar=hbar, LL=float(Sl[m]), exp=m + LEG_LIFE)
        # 3. pivots confirmed at bar m (pivot bar p = m - K), no gap inside p-K..m
        p = m - K
        if p - K >= 0 and not Sgap[p - K + 1:m + 1].any():
            hp, lp = Sh[p], Sl[p]
            if lp < Sl[p - 1] and lp < Sl[p - 2] and lp <= Sl[p + 1] and lp <= Sl[p + 2]:
                last_sl = (float(lp), p, False)
            if (leg is not None and p > leg["j0"] and hp > Sh[p - 1] and hp > Sh[p - 2] and hp >= Sh[p + 1]
                    and hp >= Sh[p + 2] and hp < leg["H"]):
                rng = leg["H"] - leg["LL"]
                pos = (hp - leg["LL"]) / rng if rng > 0 else -1
                if POS_LO <= pos <= POS_HI:
                    out.append(dict(I=float(hp), H=leg["H"], LL=leg["LL"], atr=float(atr[m]), m_conf=m, p=p,
                                    j0=leg["j0"], hbar=leg["hbar"], exp=leg["exp"]))
    return out


def detect(E: pd.DataFrame, s_rule: str) -> tuple[list[Event], pd.DataFrame]:
    """Inducement events for both sides on E bars with structure bars `s_rule` (e.g. '5min', '1h')."""
    E = E.set_axis(E.index.as_unit("ns"))  # every time test below is in ns (pandas 3 may hand us ms or us)
    S = _resample(E, s_rule)
    slen = pd.Timedelta(s_rule)
    St = S.index
    Et = E.index
    gap_ns = (pd.Timedelta(minutes=GAP_MIN) + slen).value
    Sgap = np.r_[False, np.diff(St.asi8) > gap_ns]
    # the E bar whose close is S bar m's close (its last E bar)
    dE = np.searchsorted(Et.asi8, (St + slen).asi8, side="left") - 1
    Egap_idx = np.flatnonzero(np.diff(Et.asi8) > pd.Timedelta(minutes=GAP_MIN).value)  # bar g is last before a gap
    events = []
    for side in (-1, 1):
        sgn = 1.0 if side == -1 else -1.0
        if side == -1:
            So, Sh, Sl, Sc = (S[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        else:   # mirror: a bullish leg is a bearish leg of the negated prices
            So, Sh, Sl, Sc = (-S["open"].to_numpy(float), -S["low"].to_numpy(float),
                              -S["high"].to_numpy(float), -S["close"].to_numpy(float))
        atr = _atr(Sh, Sl, Sc)
        for r in _bear_events(So, Sh, Sl, Sc, Sgap, atr):
            m = r["m_conf"]
            e_start = int(dE[m]) + 1
            if e_start >= len(Et):
                continue
            # leg death by age: the E bar after S bar `exp` closes
            exp_s = min(r["exp"], len(St) - 1)
            e_end = int(np.searchsorted(Et.asi8, (St[exp_s] + slen).value, side="left"))
            g = np.searchsorted(Egap_idx, e_start - 1, side="left")
            if g < len(Egap_idx) and Egap_idx[g] == e_start - 1:
                continue  # a gap right after the confirmation: the leg died at the break (PREREG rule 1)
            if g < len(Egap_idx):
                e_end = min(e_end, int(Egap_idx[g]) + 1)
            if e_end <= e_start:
                continue
            events.append(Event(side=side, I=sgn * r["I"], H=sgn * r["H"], LL=sgn * r["LL"], atr=r["atr"],
                                m_conf=m, p=r["p"], j0=r["j0"], hbar=r["hbar"], e_start=e_start, e_end=e_end))
    return events, S


def window_mask(Et: pd.DatetimeIndex, window: str) -> np.ndarray:
    """True on E bars whose New York start time is inside the window."""
    if window == "all":
        return np.ones(len(Et), bool)
    ny = Et.tz_convert(NY)
    mins = ny.hour * 60 + ny.minute
    ny_am = (mins >= 8 * 60 + 30) & (mins < 11 * 60)
    if window == "ny":
        return np.asarray(ny_am)
    if window == "lon_ny":
        return np.asarray(ny_am | ((mins >= 2 * 60) & (mins < 5 * 60)))
    raise ValueError(window)


def signals(E: pd.DataFrame, events: list[Event], entry: str, window: str, tick: float,
            min_rr: float = MIN_RR, tick_rel: bool = False) -> list[Signal]:
    """One Signal per event that triggers `entry` (E1 limit / E2 fbos / E3 exhaustion) inside `window`.
    tick_rel: `tick` is a fraction of price, taken at the close of the bar before the event's scan starts."""
    tick0 = tick
    Et = E.index
    o, h, lo, c = (E[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    win = window_mask(Et, window)
    far = Et[-1] + pd.Timedelta(days=3650)
    out = []
    for ev in events:
        s = ev.side
        # work in "short" space: x' = -x for longs, so every comparison below is the bearish one
        sg = -s  # +1 for shorts, -1 for longs
        I, H, LL = sg * ev.I, sg * ev.H, sg * ev.LL
        a, b = ev.e_start, ev.e_end
        tick = tick0 * c[a - 1] if tick_rel else tick0
        hh = h[a:b] if sg > 0 else -lo[a:b]
        ll = lo[a:b] if sg > 0 else -h[a:b]
        cc = c[a:b] * sg
        oo = o[a:b] * sg
        w = win[a:b]
        buf = max(tick, 0.05 * ev.atr)
        if not w.any():
            continue
        meta = dict(I=ev.I, H=ev.H, LL=ev.LL, atr=ev.atr, m_conf=ev.m_conf, p=ev.p, j0=ev.j0, hbar=ev.hbar)
        if entry == "E1":
            # the limit rests from the first in-window bar after the confirmation until the window (or leg) ends
            f0 = int(np.argmax(w))
            if (hh[:f0] > I + tick).any() or (hh[:f0] >= H).any():
                continue  # swept (or killed) before the window opened: the inducement is spent
            run = np.flatnonzero(~w[f0:])
            f1 = f0 + (int(run[0]) if len(run) else len(w))
            stop = H + buf
            if (I - LL) / (stop - I) < min_rr:
                continue
            expire = Et[a + f1] if a + f1 < len(Et) else far
            out.append(Signal(i=a + f0 - 1, side=s, kind="limit", level=sg * I, stop=sg * stop, target=sg * LL,
                              flat_by=far, expire=expire, max_hold=HOLD, tag="E1",
                              meta=dict(meta, est_entry=sg * I, est_rr=(I - LL) / (stop - I), dec_i=a + f0 - 1)))
            continue
        # sweep: first bar trading above I by a tick; a bar that reaches H first (or with it) kills the event
        up = hh > I + tick
        dead = hh >= H
        if not up.any():
            continue
        e = int(np.argmax(up))
        if dead[:e + 1].any() or not w[e]:
            continue  # killed first, or swept outside the window (the inducement is spent)
        if entry == "E2":
            sh = hh[e]
            for f in range(e + 1, min(e + 1 + TRIGGER_BARS, len(hh))):
                if dead[f]:
                    break
                sh = max(sh, hh[f])
                if cc[f] < ll[e]:
                    stop = sh + buf
                    rr = (cc[f] - LL) / (stop - cc[f])
                    if rr >= min_rr:
                        out.append(Signal(i=a + f, side=s, kind="market", level=np.nan, stop=sg * stop,
                                          target=sg * LL, flat_by=far, max_hold=HOLD, tag="E2",
                                          meta=dict(meta, est_entry=sg * cc[f], est_rr=rr, sweep_i=a + e,
                                                    dec_i=a + f, sweep_x=sg * sh)))
                    break
        elif entry == "E3":
            for g in range(e, min(e + 1 + TRIGGER_BARS, len(hh))):
                if dead[g]:
                    break
                rng = hh[g] - ll[g]
                body_top = max(oo[g], cc[g])
                if hh[g] > I + tick and cc[g] < I and rng > 0 and (hh[g] - body_top) >= 0.5 * rng:
                    stop = hh[g] + buf
                    rr = (cc[g] - LL) / (stop - cc[g])
                    if rr >= min_rr:
                        out.append(Signal(i=a + g, side=s, kind="market", level=np.nan, stop=sg * stop,
                                          target=sg * LL, flat_by=far, max_hold=HOLD, tag="E3",
                                          meta=dict(meta, est_entry=sg * cc[g], est_rr=rr, sweep_i=a + e,
                                                    dec_i=a + g, sweep_x=sg * hh[g])))
                    break
        else:
            raise ValueError(entry)
    return out


def causality_check(E: pd.DataFrame, s_rule: str, tick: float, entry: str, window: str, sample: int = 25,
                    seed: int = 3) -> int:
    """Cut E at each sampled signal's decision bar, recompute, and require the same signal. Returns how many checked."""
    ev, _ = detect(E, s_rule)
    sig = signals(E, ev, entry, window, tick)
    if not sig:
        return 0
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(sig), size=min(sample, len(sig)), replace=False)
    for k in pick:
        s0 = sig[k]
        d = s0.meta["dec_i"]
        cut = E.iloc[: d + 1]
        ev2, _ = detect(cut, s_rule)
        # the truncated run cannot see the order's future (E1 rests past d), so compare the decision itself
        same = lambda x: (x.i == s0.i and x.side == s0.side and x.meta["p"] == s0.meta["p"]  # noqa: E731
                          and x.meta["m_conf"] == s0.meta["m_conf"])
        s2 = [x for x in signals(cut, ev2, entry, window, tick) if same(x)]
        if entry == "E1" and not s2:
            # an E1 order starts resting on bar d+1, so the cut keeps that one bar (its levels were set at bar d)
            s2 = [x for x in signals(E.iloc[: d + 2], detect(E.iloc[: d + 2], s_rule)[0], entry, window, tick)
                  if same(x)]
        assert s2, f"signal at {E.index[s0.i]} side {s0.side} not found on bars cut at its decision bar"
        x = s2[0]
        assert abs(x.stop - s0.stop) < 1e-9 and abs(x.target - s0.target) < 1e-9, (s0, x)
        assert (np.isnan(x.level) and np.isnan(s0.level)) or abs(x.level - s0.level) < 1e-9, (s0, x)
    return len(pick)
