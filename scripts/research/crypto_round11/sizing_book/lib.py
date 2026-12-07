"""Crypto round 11, family `sizing_book`: shared paths, the trade walker and the account simulator.

No signal is computed here. The walker re-plays a Listing Decay Short trade the engine already found, with the
engine's exit logic (src/edgewise/backtest/engine.py, plain market entry, short side): stop checked first, gap fills at
the open, half off at 1R, break-even (entry minus both sides' costs) from the bar after 1R was reached, 2R target, a
60-bar time stop at the open. `walk` must reproduce the engine's R on every trade before its other cost settings are used.

The account simulator (`account`) marks every open trade at each daily close and sizes each trade on the equity marked
at the previous close: risk = size x equity, notional = risk / stop distance, capped at `cap` x equity.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESEARCH = ROOT / "scripts" / "research"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "sizing_book"
CACHE = ROOT / "data" / "cache" / "binance_vision"
R7 = RESEARCH / "crypto_round7" / "listing"
R10E = ROOT / "data" / "results" / "research" / "crypto_round10" / "event_shorts"
FROZEN = R7 / "finalists" / "listing-short-1.yaml"
FROZEN_SHA = "94f85346cfae1486f123363456dcdefff266f7cd1a130d4e2507ca777700fc69"
for p in (ROOT / "src", RESEARCH):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

SIZES = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0]       # % risk a trade, fixed in predeclared.md
CAP = {"LDS": 0.20, "DNS": 0.50}                   # strategy files' max_position_pct
DESIGN_CUT = pd.Timestamp("2024-07-01", tz="UTC")
VAL_START = pd.Timestamp("2022-08-01", tz="UTC")
DNS_CUT = pd.Timestamp("2025-01-01", tz="UTC")
HOLD_END_LDS = pd.Timestamp("2026-11-27", tz="UTC")
HOLD_END_DNS = pd.Timestamp("2026-10-31", tz="UTC")
SEED = 20261208


@dataclass
class Costs:
    fee: float              # fraction a side
    slip: float             # fraction a side
    flat8h: float = 0.0     # engine's flat funding, % of entry notional per 8 h (reproduction only)
    paid_mult: float = 1.0  # multiplier on funding PAID by the short (2x costs: 2)


def load_funding(psym: str | None, cut: pd.Timestamp) -> pd.Series | None:
    """Real funding rate per settlement, `funding/` and `funding_archive/` merged (round 10 convention), before cut."""
    if not psym:
        return None
    parts = [pd.read_parquet(p)["rate"] for p in (CACHE / "funding" / f"{psym}.parquet",
                                                  CACHE / "funding_archive" / f"{psym}.parquet") if p.exists()]
    if not parts:
        return None
    s = pd.concat(parts)
    s = s[~s.index.duplicated()].sort_index()
    s = s[s.index < cut]
    assert s.empty or s.index.max() < cut
    return s if len(s) else None


def walk(t: pd.DatetimeIndex, o, h, lo, c, i0: int, dist: float, k: Costs, fund: pd.Series | None = None,
         real_funding: bool = False, hourly: dict | None = None, tstop: int = 60) -> dict:
    """One short from bar i0's open (arrays = the listing segment's daily bars). Returns R, exit bar and reason, marks
    (R at each close while open; the exit bar's value = final R), notl (open notional / initial notional at each mark),
    funding in % of entry notional, and how far a stop fill was beyond the stop.

    real_funding: every settlement in [entry bar open, exit bar open) on the qty open at that day's start, notional at
    that day's open; a short receives a positive rate; no funding file = 0.01% per 8 h against the short.
    hourly: {bar index: (open, high, low) arrays of that day's 1h bars}; a day present there has its fills checked hour
    by hour (stop first, a stop fills at the worse of the stop and the hour's open). Decisions on closed bars
    (break-even, time stop) stay daily. Days missing from `hourly` use the daily bar."""
    d = -1
    n = len(o)
    entry = o[i0] * (1 - k.slip)
    stop = entry + dist
    target = entry - 2 * dist
    qty, realized, part_done = 1.0, 0.0, False
    entry_fee = entry * k.fee
    best = entry
    fund_got = 0.0
    marks: list[float] = []
    notl: list[float] = []
    over = 0.0

    def flat(i: int, q: float) -> float:
        return entry * q * k.flat8h / 100 * ((t[i] - t[i0]).total_seconds() / 3600) / 8

    def settle(j: int, q: float) -> float:
        if not real_funding:
            return 0.0
        if fund is None:
            g = -0.0001 * 3 * o[j] * q
        else:
            b = t[j + 1] if j + 1 < n else t[j] + pd.Timedelta(days=1)
            g = float(fund[(fund.index >= t[j]) & (fund.index < b)].sum()) * o[j] * q
        return g if g >= 0 else g * k.paid_mult

    reason, exit_i, exit_px, done = "end_of_data", n - 1, c[-1], False
    for i in range(i0, n):
        q_start = qty
        if i > i0:
            if i - i0 >= tstop:
                reason, exit_i, exit_px, done = "time_stop", i, o[i], True
                break
            if d * (best - entry) / dist >= 1.0:
                stop = min(stop, entry * (1 + d * 2 * k.fee + d * 2 * k.slip))
        bars = list(zip(*hourly[i])) if hourly is not None and i in hourly else [(o[i], h[i], lo[i])]
        for oi, hi_, li_ in bars:
            hit = oi >= stop or hi_ >= stop
            if not hit and not part_done and li_ <= entry - dist:
                part_done = True
                px = min(entry - dist, oi) * (1 + k.slip)
                realized += d * (px - entry) * 0.5 - px * 0.5 * k.fee - flat(i, 0.5)
                qty = 0.5
            if oi >= stop:
                reason, exit_i, exit_px, done = "stop_gap", i, oi, True
            elif hi_ >= stop:
                reason, exit_i, exit_px, done = "stop", i, stop, True
            elif li_ <= target:
                reason, exit_i, exit_px, done = "target", i, (oi if oi <= target else target), True
            if done:
                over = max(0.0, (exit_px - stop) / stop) if reason.startswith("stop") else 0.0
                break
        if done:
            break
        best = min(best, min(b[2] for b in bars))
        fund_got += settle(i, q_start)
        marks.append((d * (c[i] - entry) * qty + realized - entry_fee + fund_got - flat(i, qty)) / dist)
        notl.append(qty * c[i] / entry)
    fill = exit_px * (1 + k.slip)
    pnl = d * (fill - entry) * qty - entry_fee - fill * qty * k.fee - flat(exit_i, qty) + realized + fund_got
    marks.append(pnl / dist)
    notl.append(0.0)
    return {"r": pnl / dist, "exit_i": exit_i, "reason": reason, "exit_stop": stop, "partial": part_done,
            "marks": marks, "notl": notl, "fund_pct": 100 * fund_got / entry, "entry": entry,
            "stop_pct": dist / entry, "overshoot": over, "net_pct": 100 * pnl / entry}


# ── account ───────────────────────────────────────────────────────────────────────────────────────────────────────
def account(trades: pd.DataFrame, days: pd.DatetimeIndex, size_pct: float, cap: bool = True, e0: float = 100_000.0,
            r_shift: float = 0.0, one_per_coin: bool = True, gap_g: float | None = None, marks_col: str = "marks",
            notl_col: str = "notl", size_by_rule: dict | None = None) -> dict:
    """Daily-marked compounding account over `days` (UTC midnights). `trades` rows: coin, rule, entry_day (the day the
    position opens, at its open), marks (R at each daily close from the entry day on; the last = final R, booked on the
    exit day), notl (open notional / initial notional at each mark), stop_pct, cap (max notional / equity).
    Each trade: risk = min(size, cap x stop_pct if cap) x equity at the previous close. `r_shift` is added to every
    final R (edge decay). One position a coin: a trade on a coin with an open position is skipped.
    gap_g: same-day gap stress, the loss if every open position were taken out at its initial stop plus an overshoot of
    gap_g (fraction of the stop price) from that day's mark, in % of equity (break-even moves and partials ignored:
    an upper bound). size_by_rule: {rule: size %} in place of size_pct."""
    f0 = size_pct / 100
    T = trades.sort_values(["entry_day", "rule", "coin"]).reset_index(drop=True)
    pos_day = {d: i for i, d in enumerate(days)}
    nd = len(days)
    closed = np.zeros(nd)
    eq = np.full(nd, e0)
    open_n, open_risk, notional, stress = np.zeros(nd), np.zeros(nd), np.zeros(nd), np.zeros(nd)
    # the same figures at the day's open, right after the day's entries (positions opened and closed inside one day,
    # common for notice shorts, never show at a close)
    n_in, risk_in, notl_in = np.zeros(nd), np.zeros(nd), np.zeros(nd)
    by_day: dict[int, list[int]] = {}
    for i, d in enumerate(T["entry_day"]):
        assert d in pos_day, f"entry day {d} outside the grid"
        by_day.setdefault(pos_day[d], []).append(i)
    active: list[dict] = []
    taken = skipped = capped = 0
    sized = []
    eq_prev, realized = e0, 0.0
    for di in range(nd):
        for i in by_day.get(di, []):
            x = T.iloc[i]
            if one_per_coin and any(a["coin"] == x["coin"] for a in active):
                skipped += 1
                continue
            f = size_by_rule[x["rule"]] / 100 if size_by_rule else f0
            eff = min(f, x["cap"] * x["stop_pct"]) if cap else f
            capped += eff < f - 1e-12
            risk_amt = eff * eq_prev
            active.append({"coin": x["coin"], "risk": risk_amt, "marks": x[marks_col], "notl": x[notl_col], "k": 0,
                           "notional": risk_amt / x["stop_pct"], "sp": x["stop_pct"]})
            taken += 1
            sized.append({"row": i, "coin": x["coin"], "rule": x["rule"], "eff_risk": eff, "risk_amt": risk_amt})
        n_in[di] = len(active)
        risk_in[di] = 100 * sum(a["risk"] for a in active) / eq_prev
        notl_in[di] = 100 * sum(a["notional"] * (a["notl"][a["k"] - 1] if a["k"] else 1.0) for a in active) / eq_prev
        book, nrisk, notl, still, sl = 0.0, 0.0, 0.0, [], 0.0
        for a in active:
            m = a["marks"][a["k"]]
            if a["k"] == len(a["marks"]) - 1:
                realized += a["risk"] * (m + r_shift)
            else:
                book += a["risk"] * m
                nrisk += a["risk"]
                notl += a["notional"] * a["notl"][a["k"]]
                if gap_g is not None:
                    sl += a["risk"] * max(0.0, m + 1 + gap_g * (1 + a["sp"]) / a["sp"])
                a["k"] += 1
                still.append(a)
        active = still
        eq[di] = e0 + realized + book
        open_n[di], open_risk[di], notional[di], stress[di] = len(active), nrisk, notl, sl
        eq_prev = eq[di]
    assert not active, "a trade is still open at the end of the grid"
    return {"equity": pd.Series(eq, index=days), "open_n": open_n, "open_risk_pct": 100 * open_risk / eq,
            "notional_pct": 100 * notional / eq, "open_n_entry": n_in, "open_risk_entry_pct": risk_in,
            "notional_entry_pct": notl_in, "gap_stress_pct": 100 * stress / eq, "taken": taken, "skipped_coin": skipped, "capped": capped,
            "sized": pd.DataFrame(sized)}


def stats(acc: dict, e0: float = 100_000.0) -> dict:
    eq = acc["equity"]
    dd = eq / eq.cummax() - 1
    run = longest = 0
    for v in (dd < -1e-12).to_numpy():
        run = run + 1 if v else 0
        longest = max(longest, run)
    prev = eq.shift(1).fillna(e0)
    daily = eq / prev - 1
    wk = eq.resample("W-SUN").last()
    weekly = wk / wk.shift(1).fillna(e0) - 1
    yr = eq.resample("YE").last()
    yearly = yr / yr.shift(1).fillna(e0) - 1
    span_y = (eq.index[-1] - eq.index[0]).days / 365.25
    final = eq.iloc[-1] / e0
    return {"final_pct": round(100 * (final - 1), 2),
            "cagr_pct": round(100 * (final ** (1 / span_y) - 1), 2) if final > 0 else -100.0,
            "max_dd_pct": round(100 * dd.min(), 2), "worst_day_pct": round(100 * daily.min(), 2),
            "worst_week_pct": round(100 * weekly.min(), 2), "longest_under_water_days": int(longest),
            "by_year_pct": {int(k.year): round(100 * float(v), 2) for k, v in yearly.items()},
            "peak_open_positions": int(max(acc["open_n"].max(), acc["open_n_entry"].max())),
            "peak_open_risk_pct": round(float(max(acc["open_risk_pct"].max(), acc["open_risk_entry_pct"].max())), 2),
            "days_open_risk_over_5pct": int(((acc["open_risk_pct"] > 5 + 1e-9) | (acc["open_risk_entry_pct"] > 5 + 1e-9)).sum()),
            "peak_notional_pct": round(float(max(acc["notional_pct"].max(), acc["notional_entry_pct"].max())), 1),
            "days_notional_over_15pct": int(((acc["notional_pct"] > 15 + 1e-9) | (acc["notional_entry_pct"] > 15 + 1e-9)).sum()),
            "margin_at_3x_peak_pct": round(float(max(acc["notional_pct"].max(), acc["notional_entry_pct"].max())) / 3, 1),
            "trades": int(acc["taken"]), "capped_trades": int(acc["capped"]),
            "skipped_one_per_coin": int(acc["skipped_coin"])}
