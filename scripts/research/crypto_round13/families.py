"""Round 13 W4 plan builders for M1-M4 and their controls (PREREG.md). A plan row = one intended trade:
m_entry / m_exit (int minutes since epoch, UTC), side (+1 long / -1 short), S (stop distance, fraction), tgt (target
price, nan = 2S from the fill), cell, tags. Every input to a row is known at m_entry (closes of bars that started
before it, ATR from 1h bars closed before it, the last funding settled before it)."""

from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from lib import ROOT, Bars, to_min

NY, CHI = "America/New_York", "America/Chicago"
DAY = 1440


def _row(m_entry, m_exit, side, S, tgt=np.nan, **tags) -> dict:
    return {"m_entry": int(m_entry), "m_exit": int(m_exit), "side": int(side), "S": float(S), "tgt": tgt, **tags}


# ── M1 macro releases ─────────────────────────────────────────────────────────────────────────────────────────
M1_CELLS = [{"k": k, "dir": d, "H": H} for k, d, H in itertools.product((5, 15), ("follow", "fade"), (60, 240))]


def events() -> pd.DataFrame:
    ev = pd.read_csv(ROOT / "data" / "results" / "research" / "crypto_round13" / "events.csv")
    ev["t_utc"] = pd.to_datetime(ev["t_utc"], utc=True)
    ev = ev.drop_duplicates("t_utc")
    ev["m"] = [to_min(t) for t in ev["t_utc"]]
    return ev


def m1_rows(b: Bars, times: list[int], cell: dict, kinds: list[str] | None = None) -> list[dict]:
    out = []
    for n, T0 in enumerate(times):
        p0, pk = b.close_before(T0), b.close_before(T0 + cell["k"])
        S = 1.5 * b.atr_at(T0)
        if not (np.isfinite(p0) and np.isfinite(pk) and np.isfinite(S)) or pk == p0:
            continue
        mv = pk / p0 - 1
        side = int(np.sign(mv)) * (1 if cell["dir"] == "follow" else -1)
        m_in = T0 + cell["k"]
        out.append(_row(m_in, m_in + cell["H"], side, S, kind=(kinds[n] if kinds else "ctrl"), move=mv))
    return out


def m1_shifted_times(ev: pd.DataFrame) -> tuple[list[int], list[str]]:
    """Control (b): the same New York clock minute on weekdays +-1..4 weeks that hold no event of any kind."""
    ev_days = set(pd.to_datetime(ev["date"]).dt.date)
    out, kinds = [], []
    for r in ev.itertuples():
        local = pd.Timestamp(r.t_utc).tz_convert(NY)
        for w in (-4, -3, -2, -1, 1, 2, 3, 4):
            d = (local + pd.Timedelta(days=7 * w))
            d = pd.Timestamp(f"{d.date()} {local:%H:%M}").tz_localize(NY)
            if d.weekday() < 5 and d.date() not in ev_days:
                out.append(to_min(d))
                kinds.append(r.kind)
    return out, kinds


# ── M2 CME weekend gap ────────────────────────────────────────────────────────────────────────────────────────
M2_CELLS = [{"g": g, "dir": d, "H": H} for g, d, H in itertools.product((0.01, 0.02), ("fade", "follow"), (24, 48))]
GOOD_FRIDAY = {"2020-04-10", "2021-04-02", "2022-04-15", "2023-04-07", "2024-03-29", "2025-04-18", "2026-04-03"}
FRI_CLOSED = GOOD_FRIDAY | {"2020-12-25", "2021-01-01", "2021-12-24"}           # Friday closures (observed incl.)
MON_CLOSED = {"2022-12-26", "2023-01-02", "2023-12-25", "2024-01-01"}            # Monday closures (observed incl.)
ETH_CME = pd.Timestamp("2021-02-08", tz="UTC")


def weekends(start: str = "2020-01-01", end: str = "2026-12-11") -> list[tuple[int, int]]:
    out = []
    for fri in pd.date_range(start, end, freq="W-FRI"):
        f = fri.date()
        close_day = fri - pd.Timedelta(days=1) if str(f) in FRI_CLOSED else fri
        mon = fri + pd.Timedelta(days=3)
        open_day = mon if str(mon.date()) in MON_CLOSED else fri + pd.Timedelta(days=2)
        fc = pd.Timestamp(f"{close_day.date()} 16:00").tz_localize(CHI)
        ro = pd.Timestamp(f"{open_day.date()} 17:00").tz_localize(CHI)
        out.append((to_min(fc), to_min(ro)))
    return out


def m2_rows(b: Bars, spans: list[tuple[int, int]], cell: dict) -> list[dict]:
    out = []
    eth_from = to_min(ETH_CME)
    for fc, ro in spans:
        if b.sym == "ETHUSDT" and fc < eth_from:
            continue
        pf, po = b.close_before(fc), b.close_before(ro)
        if not (np.isfinite(pf) and np.isfinite(po)):
            continue
        g = po / pf - 1
        if abs(g) < cell["g"]:
            continue
        S = abs(g) / 2
        if cell["dir"] == "fade":
            out.append(_row(ro, ro + 60 * cell["H"], -int(np.sign(g)), S, tgt=pf, gap=g))
        else:
            out.append(_row(ro, ro + 60 * cell["H"], int(np.sign(g)), S, gap=g))
    return out


def m2_tue_thu(start: str = "2020-01-01", end: str = "2026-12-11") -> list[tuple[int, int]]:
    out = []
    for tue in pd.date_range(start, end, freq="W-TUE"):
        a = pd.Timestamp(f"{tue.date()} 16:00").tz_localize(CHI)
        z = pd.Timestamp(f"{(tue + pd.Timedelta(days=2)).date()} 17:00").tz_localize(CHI)
        out.append((to_min(a), to_min(z)))
    return out


# ── M3 US session into the fixing hour ────────────────────────────────────────────────────────────────────────
M3_CELLS = [{"id": "A", "sig": ("09:30", "15:00"), "trade": ("15:00", "16:00"), "min": 0.0},
            {"id": "B", "sig": ("09:30", "15:30"), "trade": ("15:30", "16:00"), "min": 0.0},
            {"id": "C", "sig": ("09:30", "10:00"), "trade": ("15:30", "16:00"), "min": 0.0},
            {"id": "D", "sig": ("09:30", "15:00"), "trade": ("15:00", "16:00"), "min": 0.01}]


def nyse_days() -> list[pd.Timestamp]:
    days = set()
    for f in (ROOT / "data" / "cache").glob("*-SPY_1d_*.csv"):
        d = pd.read_csv(f, usecols=[0])
        days |= set(pd.to_datetime(d.iloc[:, 0], utc=True).dt.date)
    days |= set(pd.date_range("2026-12-07", "2026-12-10").date)   # Mon-Thu after the last cached SPY bar (no holiday)
    out = []
    for d in sorted(days):
        ts = pd.Timestamp(d)
        thanks = ts.month == 11 and ts.weekday() == 4 and 22 <= ts.day - 1 <= 28 and (ts - pd.Timedelta(days=1)).weekday() == 3
        if thanks or (ts.month == 12 and ts.day == 24) or (ts.month == 7 and ts.day == 3):
            continue   # early closes (13:00 New York): no 15:00-16:00 fixing hour
        out.append(ts)
    return [d for d in out if pd.Timestamp("2020-01-01") <= d <= pd.Timestamp("2026-12-10")]


def _ny(day: pd.Timestamp, hhmm: str, shift_h: int = 0) -> int:
    return to_min(pd.Timestamp(f"{day.date()} {hhmm}").tz_localize(NY)) + 60 * shift_h


def m3_day(b: Bars, day: pd.Timestamp, cell: dict, shift_h: int = 0) -> dict | None:
    s0, s1 = _ny(day, cell["sig"][0], shift_h), _ny(day, cell["sig"][1], shift_h)
    e0, e1 = _ny(day, cell["trade"][0], shift_h), _ny(day, cell["trade"][1], shift_h)
    p0, p1, S = b.close_before(s0), b.close_before(s1), 1.5 * b.atr_at(e0)
    if not (np.isfinite(p0) and np.isfinite(p1) and np.isfinite(S)) or p1 == p0:
        return None
    r = p1 / p0 - 1
    if abs(r) < cell["min"]:
        return None
    return _row(e0, e1, int(np.sign(r)), S, sig=r)


def m3_rows(b: Bars, days: list[pd.Timestamp], cell: dict, shift_h: int = 0) -> list[dict]:
    return [x for d in days if (x := m3_day(b, d, cell, shift_h)) is not None]


# ── M4 funding stamps ─────────────────────────────────────────────────────────────────────────────────────────
M4_CELLS = [{"thr": th, "leg": lg} for th, lg in itertools.product((0.0003, 0.0005), ("pre", "post", "through"))]


def m4_rows(b: Bars, stamps: list[int], cell: dict) -> list[dict]:
    out = []
    for T in stamps:
        m_in, m_out = {"pre": (T - 60, T - 1), "post": (T + 1, T + 60), "through": (T - 60, T + 60)}[cell["leg"]]
        f = b.last_funding(m_in)
        if not np.isfinite(f) or abs(f) < cell["thr"]:
            continue
        S = 1.5 * b.atr_at(m_in)
        if not np.isfinite(S):
            continue
        side = int(np.sign(f)) if cell["leg"] == "post" else -int(np.sign(f))
        out.append(_row(m_in, m_out, side, S, fund_prev=f))
    return out


def stamps(hours=(0, 8, 16), start: str = "2020-01-02", end: str = "2026-12-11") -> list[int]:
    return [to_min(pd.Timestamp(d, tz="UTC") + pd.Timedelta(hours=h))
            for d in pd.date_range(start, end, freq="D", inclusive="left") for h in hours]
