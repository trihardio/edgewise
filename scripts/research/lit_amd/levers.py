"""Round 2 levers (PREREG.md): filters applied to signals at their decision bar, before the simulator.

Each filter takes (name, E, sigs, split) and returns the kept signals. Everything read is known at the decision bar:
the partner's bars up to that bar (SMT), S bars up to the confirmation (POI), the session's opening price (daily open),
the prior completed day's close and 50-day mean (trend), the date (news).
News dates: data/cache/lit_amd/news_dates.json = round 13's volume-checked CPI/NFP/FOMC dates (2020-2026) united with
LSE Data's US calendar (2017-2026; where both have a month they agree; LSE fills the months round 13 could not date).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import lib
import rules

ROOT = Path(__file__).resolve().parents[3]
NY = "America/New_York"
PARTNER = {"NQ": ("lse", "ES"), "EURUSD": ("lse", "GBPUSD"), "GBPUSD": ("lse", "EURUSD"),
           "BTCUSDT": ("c1m", "ETHUSDT"), "ETHUSDT": ("c1m", "BTCUSDT")}
_cache: dict = {}


def _partner(name: str) -> pd.DataFrame | None:
    if name not in PARTNER:
        return None
    if name not in _cache:
        kind, p = PARTNER[name]
        _cache[name] = lib.load_lse(p) if kind == "lse" else lib.load_crypto(p, "1m")
    return _cache[name]


def news_days() -> set[str]:
    d = json.loads((ROOT / "data" / "cache" / "lit_amd" / "news_dates.json").read_text())
    return {x for v in d.values() for x in v}


def smt(s_rule: str):
    """L1: at the decision bar the partner has NOT exceeded its own extreme of the inducement's pivot S bar."""
    slen = pd.Timedelta(s_rule)

    def f(name, E, sigs, split):
        P = _partner(name)
        if P is None:
            return []
        S = rules._resample(E, s_rule)
        ph, pl = P.high.to_numpy(float), P.low.to_numpy(float)
        pt = P.index.asi8
        keep = []
        for s in sigs:
            if s.kind != "market":
                continue  # SMT needs the sweep to have happened: market entries only (E2/E3)
            p0 = S.index[s.meta["p"]]
            a, b = np.searchsorted(pt, p0.value), np.searchsorted(pt, (p0 + slen).value)
            c = np.searchsorted(pt, E.index[s.i].value, side="right")  # partner bars up to the decision bar
            if b <= a or c <= b:
                continue
            if s.side < 0 and ph[b:c].max() <= ph[a:b].max():
                keep.append(s)
            elif s.side > 0 and pl[b:c].min() >= pl[a:b].min():
                keep.append(s)
        return keep
    return f


def session_open(E: pd.DataFrame, group: str) -> np.ndarray:
    """The current session's opening price at every E bar: 18:00 New York (NQ), 17:00 New York (FX), 00:00 UTC (crypto)."""
    t = E.index
    if group in ("nq", "fx"):
        ny = t.tz_convert(NY)
        hour = 18 if group == "nq" else 17
        key = (ny - pd.Timedelta(hours=hour)).normalize()  # the session date: a new one starts at `hour` New York
    else:
        key = t.normalize()
    k = pd.Series(np.asarray(key.asi8))
    first = (k != k.shift()).to_numpy()
    op = pd.Series(np.where(first, E.open.to_numpy(float), np.nan)).ffill().to_numpy()
    return op


def poi(s_rule: str, group: str):
    """L2: an unfilled leg FVG on S or the session open lies between I and H at the confirmation; E2/E3 also need the
    sweep extreme to reach it."""

    def f(name, E, sigs, split):
        S = rules._resample(E, s_rule)
        Sh, Sl = S.high.to_numpy(float), S.low.to_numpy(float)
        sop = session_open(E, group)
        keep = []
        for s in sigs:
            m, hb, side = s.meta["m_conf"], s.meta["hbar"], s.side
            I, H = s.meta["I"], s.meta["H"]
            levels = []
            for q in range(hb + 2, m + 1):
                if side < 0 and Sl[q - 2] > Sh[q]:            # bearish FVG: [Sh[q], Sl[q-2]]
                    bot, top = Sh[q], Sl[q - 2]
                    if (q < m and Sh[q + 1:m + 1].max() >= top) or not (I < bot < H):
                        continue
                    levels.append(bot)
                elif side > 0 and Sh[q - 2] < Sl[q]:          # bullish FVG: [Sh[q-2], Sl[q]]
                    top, bot = Sl[q], Sh[q - 2]
                    if (q < m and Sl[q + 1:m + 1].min() <= bot) or not (H < top < I):
                        continue
                    levels.append(top)
            dec_conf = s.meta["dec_i"] if s.kind == "limit" else None
            i_conf = int(np.searchsorted(E.index.asi8, (S.index[m] + pd.Timedelta(s_rule)).value)) - 1
            do = sop[i_conf] if dec_conf is None else sop[dec_conf]
            if (side < 0 and I < do < H) or (side > 0 and H < do < I):
                levels.append(do)
            if not levels:
                continue
            lvl = min(levels) if side < 0 else max(levels)
            if s.kind == "market":
                x = s.meta["sweep_x"]
                if (side < 0 and x < lvl) or (side > 0 and x > lvl):
                    continue
            keep.append(s)
        return keep
    return f


def news():
    days = news_days()

    def f(name, E, sigs, split):
        return [s for s in sigs if E.index[s.i].tz_convert(NY).strftime("%Y-%m-%d") in days]
    return f


def min_rr(x: float):
    def f(name, E, sigs, split):
        return [s for s in sigs if s.meta["est_rr"] >= x]
    return f


def cost_share(cost_fn, cap: float = 0.10):
    def f(name, E, sigs, split):
        return [s for s in sigs
                if 2 * cost_fn(s.meta["est_entry"]) <= cap * abs(s.meta["est_entry"] - s.stop)]
    return f


def _daily_trend(E: pd.DataFrame, group: str) -> pd.DataFrame:
    """Per day: close and 50-day mean of closes. Days end 17:00 New York (NQ, FX) or 00:00 UTC (crypto)."""
    t = E.index
    if group in ("nq", "fx"):
        day = (t.tz_convert(NY) + pd.Timedelta(hours=7)).normalize().tz_localize(None)  # 17:00 NY closes the day
    else:
        day = t.normalize().tz_localize(None)
    c = E.close.groupby(np.asarray(day)).last()
    return pd.DataFrame({"close": c, "sma50": c.rolling(50, min_periods=50).mean()})


def trend(group: str):
    """L8: the prior completed day's close against its 50-day mean (NQ, FX, majors: own; alts/memes: BTC's regime)."""
    if group in ("alts", "memes"):
        reg = pd.read_csv(ROOT / "scripts" / "research" / "round14" / "regimes_crypto.csv", parse_dates=["time"])
        reg["d"] = reg.time.dt.tz_convert("UTC").dt.tz_localize(None).dt.normalize()
        lab = dict(zip(reg.d, reg.regime))

        def f(name, E, sigs, split):
            keep = []
            for s in sigs:
                d0 = E.index[s.i].tz_convert("UTC").tz_localize(None).normalize() - pd.Timedelta(days=1)
                r = lab.get(d0)
                if (r == "bull" and s.side > 0) or (r == "bear" and s.side < 0) or r == "mixed":
                    keep.append(s)
            return keep
        return f

    def g(name, E, sigs, split):
        tr = _daily_trend(E, group)
        days = tr.index.to_numpy()
        keep = []
        for s in sigs:
            t = E.index[s.i]
            if group in ("nq", "fx"):
                d = (t.tz_convert(NY) + pd.Timedelta(hours=7)).normalize().tz_localize(None)
            else:
                d = t.normalize().tz_localize(None)
            k = np.searchsorted(days, np.datetime64(d)) - 1   # the last completed day before the decision's day
            if k < 0 or np.isnan(tr.sma50.iloc[k]):
                continue
            up = tr.close.iloc[k] > tr.sma50.iloc[k]
            if (s.side > 0 and up) or (s.side < 0 and not up):
                keep.append(s)
        return keep
    return g


def chain(*fs):
    def f(name, E, sigs, split):
        for g in fs:
            sigs = g(name, E, sigs, split)
        return sigs
    return f
