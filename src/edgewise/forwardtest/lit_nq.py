"""LIT NQ on paper: the NQ inducement F-BOS stack of the LIT AMD research, an unpassed forward test (D-198).

Rassam, 2026-12-13: "put LIT NQ on paper", after the stack failed 2 of round 3's 13 paper-route items (D-197). It runs
as D-173's delisting short and D-190's V36 do: a forward test without a passed gate, every signal taken, at
config/risk.yaml's paper_route risk, stopped by its kill rule; promotion is flagged, never automatic.

The rule is `scripts/research/lit_amd/` (rules.py, levers.py `poi` and `cost_share`, sim.py with break-even; PREREG.md
and round 2's NQ stack), copied here and not changed (tests/test_lit_nq.py runs both on the same bars):
- Structure on 5-minute bars built from CME NQ 1m bars. A break below a confirmed swing low (2 bars each side) with a
  leg of 1.5 ATR(14) or more starts a distribution leg; the inducement is a confirmed swing high inside the middle half
  (25-75%) of the leg's range; the leg lives 48 bars and dies at the protected high or at a gap over 30 minutes.
  Longs are the same rule on mirrored prices.
- Sweep: the first 1m bar trading a tick past the inducement, inside 08:30-11:00 New York, before the protected high.
- Entry (F-BOS): within 30 bars a close back past the sweep bar's low; a market order at the next bar's open.
- Stop: the extreme since the sweep plus max(tick, 0.05 ATR). Target: the leg's extreme (the draw on liquidity).
  Skipped under 1R.
- Filters: an unfilled leg FVG or the 18:00 New York session open lies between the inducement and the protected high,
  and the sweep reached it; round-trip costs are at most 10% of the risk.
- Management: the stop moves to the entry once a close is +1R; out after 8 hours, or at the last close before a break
  (the 17:00 New York halt). The stop counts first when stop and target share a bar; a target needs a trade through it.
- Costs as tested: one tick of slippage plus $2.25 a side on NQ ($20 a point). R = P&L / planned risk.

Data: LSE Data `futures/NASDAQ100` 1m, the backtest's own source (the app's candles read returned the research
download's bars exactly, 1,680 of 1,680, 2026-12-13). Yahoo's NQ=F was measured and not used: on 2026-12-07..11 it
matched LSE to the tick on 36% of bars and shared 72 of 82 events. LSE stores a day only after it ends, so a session
is judged from 00:30 UTC the next day: results come the evening after, never live, and a day missed while the app is
shut is read later (LSE keeps ten years), so the record has no holes. Each New York session date is judged once, from
its own bars (12:00 New York of the weekday before to 12:00 of the weekday after): the rule's state resets at the
daily halt, and replaying the 2017-2026 history day by day this way gave the research's trades (D-198).

Size: config/risk.yaml paper_route.risk_pct of the commodity paper account; the P&L is R x that risk (fractional
contracts, as the research's demo account). Nothing here reaches a broker and the paper broker's ledger is not edited:
the state is `lit_nq.json` in the crypto forward-bot folder, under the bot's lock, as V36's options.json. The job runs
from the bot's loop only while the crypto bot plays and the Mac is fully awake (`tick`).
"""

from __future__ import annotations

import copy
import logging
import math
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from edgewise.data import lse
from edgewise.data.market import _clean
from edgewise.forwardtest import bot, broker

log = logging.getLogger(__name__)
RULE, SINCE, FILE = "nq-lit-amd-inducement", "2026-12-13", "lit_nq.json"
NY = ZoneInfo("America/New_York")
LSE_MARKET, LSE_SYMBOL = "futures", "NASDAQ100"
# the tested rule (rules.py), unchanged
S_RULE, K, DISP_ATR, LEG_LIFE, POS_LO, POS_HI = "5min", 2, 1.5, 48, 0.25, 0.75
TRIGGER_BARS, GAP_MIN, MIN_RR, HOLD = 30, 30.0, 1.0, pd.Timedelta(hours=8)
TICK = 0.25                   # NQ index points
COST_SIDE = 0.25 + 2.25 / 20  # lib.side_cost("nq"): one tick + $2.25 a side, $20 a point
COST_CAP, BE_AT_R = 0.10, 1.0  # round 2's kept levers L7 (costs at most 10% of the risk) and L6 (break-even at +1R)
RETRY = 1800                  # seconds before asking LSE again for a day it has not stored, or after a failed call
WAIT_DAYS = 4                 # a session still without its closing hour this long after it is judged on what LSE has
BLANK: dict[str, Any] = {"days": [], "trades": [], "next_try": 0.0, "waiting": None, "error": None}


# ── the rule: rules.detect ───────────────────────────────────
@dataclass
class Event:
    side: int    # -1 short (bearish leg), +1 long (mirrored)
    I: float     # inducement level
    H: float     # protected extreme
    LL: float    # draw on liquidity (leg extreme at confirmation)
    atr: float
    m_conf: int  # S bar whose close confirmed the inducement
    p: int       # S pivot bar of the inducement
    j0: int      # S bar of the break of structure
    hbar: int    # S bar of the protected extreme
    e_start: int  # first E bar after the confirmation
    e_end: int   # E bar (exclusive) where the leg dies by age or a gap


def _resample(E: pd.DataFrame) -> pd.DataFrame:
    r = E.resample(S_RULE, label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    return r.dropna(subset=["open"])


def _atr(h: np.ndarray, lo: np.ndarray, c: np.ndarray, n: int = 14) -> np.ndarray:
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - lo, np.maximum(np.abs(h - pc), np.abs(lo - pc)))
    return pd.Series(tr).rolling(n, min_periods=n).mean().to_numpy()


def _bear_events(Sh: np.ndarray, Sl: np.ndarray, Sc: np.ndarray, Sgap: np.ndarray, atr: np.ndarray) -> list[dict]:
    """The bearish state machine on S arrays (already mirrored for longs), in S indices."""
    out: list[dict] = []
    last_sl = None  # (level, pivot index, used)
    leg: dict | None = None
    for m in range(len(Sc)):
        if Sgap[m]:  # a gap before bar m: structure restarts
            leg, last_sl = None, None
        if leg is not None:
            if Sh[m] >= leg["H"] or m > leg["exp"]:
                leg = None
            else:
                leg["LL"] = min(leg["LL"], Sl[m])
        if last_sl is not None and not last_sl[2] and Sc[m] < last_sl[0] and not np.isnan(atr[m]):
            p0 = last_sl[1]
            seg = Sh[p0:m + 1]
            H, hbar = float(seg.max()), p0 + int(seg.argmax())
            last_sl = (last_sl[0], p0, True)
            if H - Sc[m] >= DISP_ATR * atr[m]:
                leg = {"j0": m, "H": H, "hbar": hbar, "LL": float(Sl[m]), "exp": m + LEG_LIFE}
        p = m - K  # pivots confirmed at bar m, no gap inside p-K..m
        if p - K >= 0 and not Sgap[p - K + 1:m + 1].any():
            hp, lp = Sh[p], Sl[p]
            if lp < Sl[p - 1] and lp < Sl[p - 2] and lp <= Sl[p + 1] and lp <= Sl[p + 2]:
                last_sl = (float(lp), p, False)
            if (leg is not None and p > leg["j0"] and hp > Sh[p - 1] and hp > Sh[p - 2] and hp >= Sh[p + 1]
                    and hp >= Sh[p + 2] and hp < leg["H"]):
                rng = leg["H"] - leg["LL"]
                pos = (hp - leg["LL"]) / rng if rng > 0 else -1
                if POS_LO <= pos <= POS_HI:
                    out.append({"I": float(hp), "H": leg["H"], "LL": leg["LL"], "atr": float(atr[m]), "m_conf": m, "p": p,
                                    "j0": leg["j0"], "hbar": leg["hbar"], "exp": leg["exp"]})
    return out


def detect(E: pd.DataFrame) -> list[Event]:
    """Inducement events of both sides on 1m bars E (UTC index in ns)."""
    S = _resample(E)
    slen = pd.Timedelta(S_RULE)
    St, Et = S.index, E.index
    Sgap = np.r_[False, np.diff(St.asi8) > (pd.Timedelta(minutes=GAP_MIN) + slen).value]
    dE = np.searchsorted(Et.asi8, (St + slen).asi8, side="left") - 1  # the E bar whose close is S bar m's close
    Egap_idx = np.flatnonzero(np.diff(Et.asi8) > pd.Timedelta(minutes=GAP_MIN).value)  # last E bar before a gap
    events = []
    for side in (-1, 1):
        sgn = 1.0 if side == -1 else -1.0
        if side == -1:
            Sh, Sl, Sc = (S[k].to_numpy(float) for k in ("high", "low", "close"))
        else:  # a bullish leg is a bearish leg of the negated prices
            Sh, Sl, Sc = -S["low"].to_numpy(float), -S["high"].to_numpy(float), -S["close"].to_numpy(float)
        atr = _atr(Sh, Sl, Sc)
        for r in _bear_events(Sh, Sl, Sc, Sgap, atr):
            m = r["m_conf"]
            e_start = int(dE[m]) + 1
            if e_start >= len(Et):
                continue
            exp_s = min(r["exp"], len(St) - 1)
            e_end = int(np.searchsorted(Et.asi8, (St[exp_s] + slen).value, side="left"))
            g = np.searchsorted(Egap_idx, e_start - 1, side="left")
            if g < len(Egap_idx) and Egap_idx[g] == e_start - 1:
                continue  # a gap right after the confirmation: the leg died at the break
            if g < len(Egap_idx):
                e_end = min(e_end, int(Egap_idx[g]) + 1)
            if e_end <= e_start:
                continue
            events.append(Event(side=side, I=sgn * r["I"], H=sgn * r["H"], LL=sgn * r["LL"], atr=r["atr"], m_conf=m,
                                p=r["p"], j0=r["j0"], hbar=r["hbar"], e_start=e_start, e_end=e_end))
    return events


# ── the rule: rules.signals (E2, the New York window) ────────
@dataclass
class Signal:
    i: int       # decision bar (closed)
    side: int    # +1 long, -1 short
    stop: float
    target: float
    meta: dict


def window(Et: pd.DatetimeIndex) -> np.ndarray:
    """True on 1m bars starting 08:30-11:00 New York."""
    ny = Et.tz_convert(NY)
    mins = ny.hour * 60 + ny.minute
    return np.asarray((mins >= 8 * 60 + 30) & (mins < 11 * 60))


def signals(E: pd.DataFrame, events: list[Event]) -> list[Signal]:
    h, lo, c = (E[k].to_numpy(float) for k in ("high", "low", "close"))
    win = window(E.index)
    out = []
    for ev in events:
        s, sg = ev.side, -ev.side  # work in short space: x' = -x for longs
        I, H, LL = sg * ev.I, sg * ev.H, sg * ev.LL
        a, b = ev.e_start, ev.e_end
        hh = h[a:b] if sg > 0 else -lo[a:b]
        ll = lo[a:b] if sg > 0 else -h[a:b]
        cc = c[a:b] * sg
        w = win[a:b]
        buf = max(TICK, 0.05 * ev.atr)
        if not w.any():
            continue
        up, dead = hh > I + TICK, hh >= H
        if not up.any():
            continue
        e = int(np.argmax(up))  # the sweep
        if dead[:e + 1].any() or not w[e]:
            continue  # killed first, or swept outside the window
        sh = hh[e]
        for f in range(e + 1, min(e + 1 + TRIGGER_BARS, len(hh))):
            if dead[f]:
                break
            sh = max(sh, hh[f])
            if cc[f] < ll[e]:
                stop = sh + buf
                rr = (cc[f] - LL) / (stop - cc[f])
                if rr >= MIN_RR:
                    out.append(Signal(i=a + f, side=s, stop=sg * stop, target=sg * LL,
                                      meta={"I": ev.I, "H": ev.H, "LL": ev.LL, "atr": ev.atr, "m_conf": ev.m_conf, "p": ev.p,
                                                "j0": ev.j0, "hbar": ev.hbar, "est_entry": sg * cc[f], "est_rr": rr,
                                                "sweep_i": a + e, "dec_i": a + f, "sweep_x": sg * sh}))
                break
    return out


# ── the rule: levers.poi and levers.cost_share ───────────────
def session_open(E: pd.DataFrame) -> np.ndarray:
    """The current session's opening price at every bar; a session starts at 18:00 New York."""
    key = (E.index.tz_convert(NY) - pd.Timedelta(hours=18)).normalize()
    k = pd.Series(np.asarray(key.asi8))
    first = (k != k.shift()).to_numpy()
    return pd.Series(np.where(first, E.open.to_numpy(float), np.nan)).ffill().to_numpy()


def poi(E: pd.DataFrame, sigs: list[Signal]) -> list[Signal]:
    """An unfilled leg FVG on S or the session open lies between I and H at the confirmation, and the sweep reached it."""
    S = _resample(E)
    Sh, Sl = S.high.to_numpy(float), S.low.to_numpy(float)
    sop = session_open(E)
    keep = []
    for s in sigs:
        m, hb, side = s.meta["m_conf"], s.meta["hbar"], s.side
        I, H = s.meta["I"], s.meta["H"]
        levels = []
        for q in range(hb + 2, m + 1):
            if side < 0 and Sl[q - 2] > Sh[q]:  # bearish FVG [Sh[q], Sl[q-2]]
                bot_, top = Sh[q], Sl[q - 2]
                if (q < m and Sh[q + 1:m + 1].max() >= top) or not (I < bot_ < H):
                    continue
                levels.append(bot_)
            elif side > 0 and Sh[q - 2] < Sl[q]:  # bullish FVG [Sh[q-2], Sl[q]]
                top, bot_ = Sl[q], Sh[q - 2]
                if (q < m and Sl[q + 1:m + 1].min() <= bot_) or not (H < top < I):
                    continue
                levels.append(top)
        i_conf = int(np.searchsorted(E.index.asi8, (S.index[m] + pd.Timedelta(S_RULE)).value)) - 1
        do = sop[i_conf]
        if (side < 0 and I < do < H) or (side > 0 and H < do < I):
            levels.append(do)
        if not levels:
            continue
        lvl = min(levels) if side < 0 else max(levels)
        x = s.meta["sweep_x"]
        if (side < 0 and x < lvl) or (side > 0 and x > lvl):
            continue
        keep.append(s)
    return keep


def cheap(sigs: list[Signal]) -> list[Signal]:
    return [s for s in sigs if 2 * COST_SIDE <= COST_CAP * abs(s.meta["est_entry"] - s.stop)]


# ── the rule: sim.run (market entries, break-even at +1R) ────
def simulate(E: pd.DataFrame, sigs: list[Signal]) -> list[dict[str, Any]]:
    """One trade at a time; a signal while a trade is open is skipped. `why` "end" = still open where the bars end."""
    t = E.index
    o, h, lo, c = (E[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    gap_after = np.r_[np.diff(t.asi8) / 6e10 > GAP_MIN, True]  # bar k is the last before a break
    tv = t.asi8
    out: list[dict[str, Any]] = []
    busy = -1
    for s in sorted(sigs, key=lambda z: z.i):
        if s.i <= busy or s.i + 1 >= len(t) or gap_after[s.i]:
            continue  # a decision on the last bar before a break never fills across it
        k = s.i + 1
        fill = o[k]
        risk = abs(c[s.i] - s.stop)  # the PLANNED risk: the size is set from the decision close
        if risk <= 0:
            continue
        row = dict(sig_t=t[s.i], entry_t=t[k], side=s.side, entry=fill, stop=s.stop, target=s.target, risk=risk,
                   **s.meta)
        if (s.side > 0 and s.stop >= fill) or (s.side < 0 and s.stop <= fill):  # filled through the stop
            cost = 2 * COST_SIDE
            out.append(row | {"exit_t": t[k], "exit": fill, "why": "stop_at_fill", "r": -cost / risk, "r_gross": 0.0,
                                  "cost_r": cost / risk})
            busy = k
            continue
        stop, flat_ns = s.stop, tv[k] + HOLD.value
        j, exit_px, why = k, math.nan, ""
        while j < len(t):
            if j > k and tv[j] >= flat_ns:
                exit_px, why = o[j], "time"
                break
            if s.side > 0:
                if lo[j] <= stop:
                    exit_px, why = (min(o[j], stop) if j > k else stop), "stop"
                    break
                if h[j] > s.target + TICK:  # a target needs a trade through it by a tick
                    exit_px, why = max(o[j], s.target), "target"
                    break
            else:
                if h[j] >= stop:
                    exit_px, why = (max(o[j], stop) if j > k else stop), "stop"
                    break
                if lo[j] < s.target - TICK:
                    exit_px, why = min(o[j], s.target), "target"
                    break
            if (c[j] - fill) * s.side >= BE_AT_R * risk:
                stop = fill if (stop - fill) * s.side < 0 else stop
            if gap_after[j]:
                exit_px, why = c[j], "break"
                break
            j += 1
        if math.isnan(exit_px):
            j = len(t) - 1
            exit_px, why = c[j], "end"
        cost = 2 * COST_SIDE
        out.append(row | {"exit_t": t[j], "exit": exit_px, "why": why, "r": ((exit_px - fill) * s.side - cost) / risk,
                              "r_gross": (exit_px - fill) * s.side / risk, "cost_r": cost / risk})
        busy = j
    return out


def judge(day: date, E: pd.DataFrame) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """The trades of New York session date `day` on bars that cover it, and the day's counts."""
    if E.empty:
        return [], {"bars": 0, "window_bars": 0, "signals": 0, "kept": 0}
    E = E.set_axis(E.index.as_unit("ns"))  # every time test here is in ns (pandas 3 may hand us ms or us)
    ny = E.index.tz_convert(NY)
    sess = np.asarray((ny - pd.Timedelta(hours=18)).date == day - timedelta(days=1))  # 18:00 the evening before to 17:00
    on_day = np.asarray(ny.date == day)
    sigs = [s for s in signals(E, detect(E)) if on_day[s.i]]
    kept = cheap(poi(E, sigs))
    trades = simulate(E, kept)
    return trades, {"bars": int(sess.sum()), "window_bars": int((window(E.index) & on_day).sum()),
                    "signals": len(sigs), "kept": len(kept)}


# ── the daily job ────────────────────────────────────────────
def _weekday(day: date, step: int) -> date:
    day += timedelta(days=step)
    while day.weekday() > 4:
        day += timedelta(days=step)
    return day


def bars(day: date) -> pd.DataFrame:
    """LSE's 1m NQ bars from 12:00 New York of the weekday before `day` to 12:00 of the weekday after (under 3,000)."""
    t0 = datetime.combine(_weekday(day, -1), clock(12), NY).astimezone(UTC)
    t1 = datetime.combine(_weekday(day, 1), clock(12), NY).astimezone(UTC)
    a, b = f"{t0:%Y-%m-%dT%H:%M:%SZ}", f"{t1:%Y-%m-%dT%H:%M:%SZ}"
    rows = lse._cached(("lit_nq", a, b), lse.TTL, lambda: lse.client().candles(
        LSE_SYMBOL, "1m", start=a, end=b, limit=5000, market=LSE_MARKET))  # one read at a time, the free plan's rule
    if not rows:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"],
                            index=pd.DatetimeIndex([], tz=UTC, name="time"))
    df = pd.DataFrame(rows)
    return _clean(df.assign(time=df["timestamp"])[["time", "open", "high", "low", "close", "volume"]])


def halt(day: date) -> datetime:
    return datetime.combine(day, clock(17), NY)


def stored(day: date, E: pd.DataFrame) -> bool:
    """LSE has the whole session: a bar from 16:00 New York on, or any bar after the 17:00 halt (an early close)."""
    ny = E.index.tz_convert(NY)
    return bool(np.asarray((ny.date == day) & (ny.hour >= 16)).any() or (E.index > halt(day)).any())


def first_try(day: date) -> float:
    """00:30 UTC after the session: LSE stores a UTC day once it ends, and the 17:00 New York halt is before that."""
    return datetime.combine(day + timedelta(days=1), clock(0, 30), UTC).timestamp()


def due(L: dict[str, Any], now: float) -> date | None:
    """The oldest weekday session from SINCE not judged yet whose first try has come."""
    done = {d["day"] for d in L["days"]}
    day = date.fromisoformat(SINCE)
    while first_try(day) <= now:
        if day.weekday() < 5 and day.isoformat() not in done:
            return day
        day += timedelta(days=1)
    return None


def route(L: dict[str, Any]) -> dict[str, Any]:
    """killed / promote / running by config/risk.yaml's paper_route, through the bot's own `route_record`."""
    return bot.route_record(RULE, SINCE, {"trades": [{"setup": {"spec": RULE}, "opened": t["opened"], "r": t["r"]}
                                                      for t in L["trades"]]})


def equity() -> float:
    """The commodity paper account (100,000 USD to start). The LIT P&L is not added: the broker never sees it."""
    a = broker.account(broker.load(bot.LEDGER), "commodity")
    return float(a["start"] + a["realized"])


def _row(t: dict[str, Any], day: date, risk_usd: float) -> dict[str, Any]:
    f = lambda x: round(float(x), 2)
    return {"id": f"{day.isoformat()}-{t['sig_t']:%H%M}-{'L' if t['side'] > 0 else 'S'}", "rule": RULE,
            "day": day.isoformat(), "side": "long" if t["side"] > 0 else "short",
            "signal": t["sig_t"].timestamp(), "opened": t["entry_t"].timestamp(), "closed": t["exit_t"].timestamp(),
            "entry": f(t["entry"]), "stop": f(t["stop"]), "target": f(t["target"]), "exit": f(t["exit"]),
            "why": t["why"], "risk_pts": f(t["risk"]), "r": round(float(t["r"]), 4),
            "r_gross": round(float(t["r_gross"]), 4), "cost_r": round(float(t["cost_r"]), 4),
            "inducement": f(t["I"]), "protected": f(t["H"]), "draw": f(t["LL"]), "sweep": f(t["sweep_x"]),
            "atr": f(t["atr"]), "risk_usd": f(risk_usd), "pnl_usd": f(float(t["r"]) * risk_usd)}


def _judge_day(L: dict[str, Any], day: date, now: float) -> None:
    if route(L)["state"] == "killed":  # the route stopped: the day is logged, LSE is not asked
        L["days"].append({"day": day.isoformat(), "killed": True, "judged": now})
        return
    E = bars(day)
    late = now >= halt(day).timestamp() + WAIT_DAYS * 86_400  # past this, what LSE has is what there is
    trades, counts = judge(day, E) if late or stored(day, E) else (None, {})
    if trades is None or (not late and any(t["why"] == "end" for t in trades)):
        L["next_try"], L["waiting"] = now + RETRY, day.isoformat()
        return
    risk_usd = equity() * route(L)["risk_pct"] / 100
    taken = 0
    for t in trades:
        if route(L)["state"] == "killed":
            break
        L["trades"].append(_row(t, day, risk_usd))
        taken += 1
    L["days"].append({"day": day.isoformat(), **counts, "trades": taken, "judged": now})
    L["next_try"], L["waiting"] = 0.0, None


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: judges the oldest session due, one a call. Only while the crypto bot plays and
    the Mac is fully awake. A day LSE has not stored, or a failed call, is tried again after RETRY seconds."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        day = due(L, now)
        if day is None or now < L["next_try"] or bot.lid_closed():
            return
        try:
            _judge_day(L, day, now)
            L["error"] = None
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("LIT NQ paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {lse._safe(e)[:150]}", now + RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API (GET /api/forward-bot, the crypto `lit_nq` block). Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    return {"rule": RULE, "since": SINCE, "source": f"LSE Data {LSE_MARKET}/{LSE_SYMBOL} 1m", "route": route(L),
            "error": L["error"], "waiting": L["waiting"], "judged_through": L["days"][-1]["day"] if L["days"] else None,
            "trades": L["trades"], "days": L["days"][-20:]}
