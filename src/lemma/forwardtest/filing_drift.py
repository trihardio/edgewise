"""Filing Drift on paper (round 20, lab us_fundamentals): small US companies in the month after a report whose accounts rank very high.

Every evening the SEC's list names the companies that filed a 10-Q or 10-K. Each one's numbers, as first filed, are read from
data.sec.gov and scored. A copy of the lab's facts, evt, evt2, models and live_score (tests/test_filing_drift.py checks it against them):
- Event: the first 10-Q or 10-K of a period, of a company worth $50m or more with a price of $2 or more.
- Score: 98 facts (accounts, accounts over market value, price, timing of 8-K notices, insider buying) go into 12 models: trees and a
  ridge, on all facts and on the accounts alone, for the return over small caps in 10, 21 and 42 sessions. Each model's answer becomes
  its rank among the filings of the last 250 sessions; the 12 ranks are added and ranked again.
- Trade, the reviewer's simple form: over 0.98, worth $50m to $300m, price $2+, spread under 1.5% a side. Buy a twentieth of the account
  at the next close, the best score first, never more than 20 names. Sell at the close 21 sessions later. No stop. A stock without a
  trade that day is tried again for up to three sessions, then left. Idle money earns the T-bill rate.
The models were fitted once a year by the lab: `scripts/research/round20/wire_filing_drift.py` writes them to config/round20/filing_drift*.

The reviewer: it holds, but the real cost decides. It needs about 0.8% a side; at twice that it is no better than SPY. So the bid and ask
are read shortly before the close of every trade and that spread is charged. Where Yahoo shows none, or only a placeholder (8 of 14 past
picks on 23 December 2026), the tested estimate is charged and the fill says "spread not seen".

Not as in the test: every number comes from data.sec.gov, which also has items of the notes, so 64 of 71 picks of the last year pass the
cut again; insider buying is read only for stocks near the cut and counts as none for the rest (the same 73 of 73 picks); an 8-K sent in
the morning after the filing is not seen yet (1.6% of the filings).
"""

from __future__ import annotations

import copy
import json
import logging
import math
import os
import time
from collections.abc import Iterable
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

from lemma.forwardtest import bot
from lemma.forwardtest import insider_score as ins
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_discount as ud
from lemma.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round20"
CACHE = bot.ROOT / "data/cache/filing_drift"  # past.parquet: the scores of the last 260 sessions; state.json; pending.json: tonight's reading
FORMS = {"10-K", "10-Q", "10-KT", "10-QT"}
CUT, HOLD, SLOTS, TRIES = 0.98, 21, 20, 3
SMALL, BIG, MIN_PRICE, MAX_HALF = 5e7, 3e8, 2.0, 0.015
WINDOW, ENOUGH = 250, 800   # sessions of filings a score is ranked in, and how many scores that needs
NEAR = 0.90                 # insider filings are read only for a small company that ranks at least here without them
BITE = 20                   # seconds of reading a tick may take
GIVE_UP = 1800              # seconds before the last moment for orders: what is due is sold even if the filings are not all read
LATE = 0.25                 # share of an evening's reports that may still be missing from the SEC's data
GONE = 5                    # sessions without any bar after which a holding no longer trades
MAX_SEEN = 0.03             # half-spread a quote may show: the cap of the tested estimate. Yahoo has only placeholders, 25% off, for many small stocks
UNSEEN = "spread not seen"
# A year on a short of IWM, for every account that sells it. Measured by round 22's lab us_books_2 at 1.1 to 1.8%, from what short Russell funds
# pay by their own values and from Interactive Brokers' fee of 23 December 2026 (1.11%); its reviewer charged 1.5%. Before that 0.3% was assumed.
IWM_LOAN = 0.015


# ── the accounts, as first filed ──
@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads((CONFIG / "filing_drift.json").read_text(encoding="utf-8"))


def _at(day: Any) -> int:
    """Number of the first session on or after `day`."""
    return int(uf.sessions().searchsorted(pd.Timestamp(day)))


class _X:
    """One line of the accounts by month: the value, and the session on whose evening it was known. A result carries the later of the two."""

    def __init__(self, v: np.ndarray, a: np.ndarray):
        self.v, self.a = np.asarray(v, "f4"), a

    def _with(self, o: Any, fn: Any) -> _X:
        return _X(fn(self.v, o.v), np.maximum(self.a, o.a)) if isinstance(o, _X) else _X(fn(self.v, o), self.a)

    def __add__(self, o: Any) -> _X:
        return self._with(o, np.add)

    def __sub__(self, o: Any) -> _X:
        return self._with(o, np.subtract)

    def __mul__(self, o: Any) -> _X:
        return self._with(o, np.multiply)

    def __truediv__(self, o: Any) -> _X:
        return self._with(o, lambda x, y: np.where(np.abs(y) > 0, x / np.where(y == 0, np.nan, y), np.nan))

    def lag(self, months: int) -> _X:
        if not months:
            return self
        v, a = np.full_like(self.v, np.nan), np.zeros_like(self.a)
        v[months:], a[months:] = self.v[:-months], self.a[:-months]
        return _X(v, a)

    def orr(self, o: _X) -> _X:
        has = np.isfinite(self.v)
        return _X(np.where(has, self.v, o.v), np.where(has, self.a, o.a))

    def z(self) -> _X:
        """A missing item counts as nothing."""
        return _X(np.nan_to_num(self.v), self.a)

    def pos(self) -> _X:
        return _X(np.where(self.v > 0, self.v, np.nan), self.a)


def statements(data: dict[str, Any], upto: str) -> dict[tuple[str, int, int, str], tuple[int, float, str, str]]:
    """The items of every report filed by the day `upto`: {(report, month since 2008, quarters, item): (rank of the tag, value, form, day filed)}.
    `data` is the SEC's company facts. Where several tags give one item, the first of the list wins."""
    tags: dict[str, list[tuple[str, int]]] = {}
    for item, names in config()["tags"].items():
        for rank, tag in enumerate(names):
            tags.setdefault(tag, []).append((item, rank))
    best: dict[tuple[str, int, int, str], tuple[int, float, str, str]] = {}
    for space in ("us-gaap", "dei"):
        for tag, fact in data.get("facts", {}).get(space, {}).items():
            for item, rank in tags.get(tag, ()):
                for unit, values in fact["units"].items():
                    if unit not in ("USD", "shares", "USD/shares"):
                        continue
                    for x in values:
                        if x["filed"] > upto or not str(x.get("form", "")).startswith(("10-K", "10-Q")):
                            continue
                        end = date.fromisoformat(x["end"])
                        near = end + timedelta(days=15)  # the nearest month end, as in the SEC's own data sets
                        month = (near.year - 2008) * 12 + near.month - 2
                        quarters = round((end - date.fromisoformat(x["start"])).days / 91.3) if "start" in x else 0
                        key = (x["accn"], month, quarters, item)
                        if month >= 0 and quarters <= 4 and (key not in best or rank < best[key][0]):
                            best[key] = (rank, float(x["val"]), x["form"], x["filed"])
    return best


def accounts(data: dict[str, Any], report: str, upto: str) -> dict[str, float] | None:
    """The account facts known on the evening of `report`, or None when it is not the first 10-Q or 10-K of its period.
    Every value counts from the first filing that stated it; a later correction is not used."""
    best = statements(data, upto)
    months = int(upto[:4]) * 12 - 2008 * 12 + 24
    first: dict[tuple[str, int, int], tuple[str, str, float]] = {}
    period: dict[str, tuple[str, int]] = {}  # report -> (day filed, its latest month)
    for (accn, month, quarters, item), (_, value, form, filed) in best.items():
        if month >= months:
            continue
        for q in {quarters, -1}:  # -1: whatever the length of the period
            if (item, month, q) not in first or (filed, accn) < first[item, month, q][:2]:
                first[item, month, q] = (filed, accn, value)
        if form in FORMS and item in ("total_assets", "net_income"):
            period[accn] = (filed, max(month, period.get(accn, ("", -1))[1]))
    if report not in period:
        return None
    filed, at = period[report]
    seen: dict[int, str] = {}
    for day, month in period.values():
        seen[month] = min(day, seen.get(month, day))
    if seen[at] < filed:
        return None
    known, lines = _at(filed), {}
    for (item, month, q), (day, _, value) in first.items():
        if (item, q) not in lines:
            lines[item, q] = _X(np.full(months, np.nan, "f4"), np.zeros(months, "i8"))
        lines[item, q].v[month], lines[item, q].a[month] = value, _at(day)
    none = _X(np.full(months, np.nan, "f4"), np.zeros(months, "i8"))
    late = _X(np.full(months, np.nan), np.zeros(months, "i8"))
    for month, day in seen.items():
        end = date(2008 + (month + 1) // 12, (month + 1) % 12 + 1, 1) - timedelta(days=1)
        late.v[month], late.a[month] = (date.fromisoformat(day) - end).days, _at(day)
    with np.errstate(all="ignore"):
        f = _facts(lambda item, q=-1: lines.get((item, q), none), late)
    return {k: float(x.v[at]) if x.a[at] <= known else math.nan for k, x in f.items()}


def _facts(get: Any, late: _X) -> dict[str, _X]:
    """The lab's facts.py, line by line."""
    def flow(item: str) -> tuple[_X, _X]:
        """(trailing year, single quarter) from quarter, half-year, nine-month and year figures."""
        g = {q: get(item, q) for q in (1, 2, 3, 4)}
        y = g[4]
        for q in (3, 2, 1):
            y = y.orr(g[q] + g[4].lag(3 * q) - g[q].lag(12))
        s = g[1].orr(g[4] - g[3].lag(3)).orr(g[3] - g[2].lag(3)).orr(g[2] - g[1].lag(3))
        return y.orr(s + s.lag(3) + s.lag(6) + s.lag(9)), s

    def d4(x: _X) -> _X:
        return x - x.lag(12)

    def sue(q: _X) -> tuple[_X, _X]:
        """Seasonal change against the spread of its own last eight seasonal changes."""
        d = d4(q)
        h = np.stack([d.lag(3 * i).v for i in range(1, 9)])
        sd = np.where(np.isfinite(h).sum(0) >= 5, _nanstd(h), np.nan)
        sd = np.where(sd > 0, sd, np.nan)
        return _X(d.v / sd, d.a), _X((d.v - _nanmean(h)) / sd, d.a)

    ni, q_ni = flow("net_income")
    cfo, q_cfo = flow("operating_cash_flow")
    rev, q_rev = flow("revenue")
    cogs, q_cogs = flow("cost_of_revenue")
    gpd, q_gpd = flow("gross_profit")
    oi, q_oi = flow("operating_income")
    q_eps = flow("eps_diluted")[1]
    gp, q_gp = gpd.orr(rev - cogs), q_gpd.orr(q_rev - q_cogs)
    sga, rd, da, sbc = (flow(k)[0] for k in ("selling_general_administrative", "research_and_development", "depreciation_amortization",
                                             "share_based_compensation"))
    tax, q_tax = flow("income_tax_expense")
    pt, intx, capx, div, rep, iss, di, dr = (flow(k)[0] for k in ("pretax_income", "interest_expense", "capital_expenditure", "dividends_paid",
                                                                 "share_repurchase", "stock_issued", "debt_issued", "debt_repaid"))
    a = get("total_assets").pos()
    ar, inv, ap, ca, cl, ppe, gw, ltd, std, eq, liab, re = (get(k) for k in (
        "accounts_receivable", "inventory", "accounts_payable", "current_assets", "current_liabilities", "ppe_net", "goodwill", "long_term_debt",
        "short_term_debt", "total_equity", "total_liabilities", "retained_earnings"))
    eq = eq.orr(get("common_equity"))
    liab = liab.orr(a - eq)

    def fix(x: _X) -> _X:
        return _X(np.where(np.isfinite(a.v), x.v, np.nan), np.maximum(x.a, a.a))

    cash, debt = fix(get("cash_and_equivalents").z() + get("short_term_investments").z()), fix(ltd.z() + std.z())
    a4 = a.lag(12)
    aa = (a + a4) * 0.5
    nic = ni - cfo
    gm, om, nm, at = gp / rev.pos(), oi / rev.pos(), ni / rev.pos(), rev / aa
    qsg = q_rev / q_rev.lag(12).pos() - 1
    nil = _X(ni.v * 0, ni.a)
    f = {"roa": ni / a, "cfoa": cfo / a, "gpa": gp / a, "opa": oi / a, "fcfa": (cfo - capx.z()) / a,
         "cbop": (gp - sga.z() - d4(ar).z() - d4(inv).z() + d4(ap).z()) / a, "acc": nic / aa,
         "pacc": _X(nic.v / np.maximum(np.abs(ni.v), 0.01 * aa.v), np.maximum(ni.a, cfo.a)), "noa": (a - cash - liab + debt) / a4,
         "ag": a / a4 - 1, "eqg": d4(eq) / a4, "capxa": capx / a, "dcapx": d4(capx / a), "dinv": d4(inv).z() / aa, "dar": d4(ar).z() / aa,
         "dppe": d4(ppe) / a4, "dgw": d4(gw).z() / a4, "ddebt": d4(debt) / a4, "dcash": d4(cash) / a4, "ndi": (di.z() - dr.z()) / aa,
         "lev": debt / a, "liab": liab / a, "casha": cash / a, "cur": ca / cl.pos(), "rea": re / a, "intc": intx / a, "da": da / a,
         "gm": gm, "om": om, "at": at, "dgm": d4(gm), "dom": d4(om), "dnm": d4(nm), "dat": d4(at), "droa": d4(ni / aa), "dcfoa": d4(cfo / aa),
         "sg": rev / rev.lag(12).pos() - 1, "qsg": qsg, "dqsg": qsg - qsg.lag(3), "qdgm": d4(q_gp / q_rev.pos()), "qdom": d4(q_oi / q_rev.pos()),
         "qdni": d4(q_ni) / a4, "qdcfo": d4(q_cfo) / a4, "qdtax": d4(q_tax) / a4, "etr": tax / pt.pos(), "sbca": sbc / a, "rda": rd.z() / a,
         "rds": rd / rev.pos()}
    f["sue"], f["sued"] = sue(q_ni)
    f["sur"], f["surd"] = sue(q_rev)
    f["suc"], f["sug"], f["sueps"] = sue(q_cfo)[0], sue(q_gp)[0], sue(q_eps)[0]
    h = np.stack([(q_ni / a).lag(3 * i).v for i in range(8)])
    f["evol"] = _X(np.where(np.isfinite(h).sum(0) >= 6, _nanstd(h), np.nan), q_ni.a)
    up = d4(q_ni)
    f["streak"] = _X(np.where(np.isfinite(up.v), np.stack([up.lag(3 * i).v > 0 for i in range(4)]).cumprod(0).sum(0), np.nan), up.a)
    f |= {"late": late, "dlate": d4(late)}
    # amounts that meet the market value later
    return f | {"$NI": ni, "$CFO": cfo, "$REV": rev, "$GP": gp, "$OI": oi, "$FCF": cfo - capx.z(), "$EQ": eq, "$DEBT": debt, "$CASH": cash,
                "$REP": rep.z() + nil, "$DIV": div.z() + nil, "$ISS": iss.z() + nil, "$RD": rd, "$SBC": sbc, "$qdNI": d4(q_ni), "$NCA": ca - liab}


def _nanmean(h: np.ndarray) -> np.ndarray:
    n = np.isfinite(h).sum(0)
    return np.where(n, np.nansum(h, 0) / np.maximum(n, 1), np.nan).astype("f4")


def _nanstd(h: np.ndarray) -> np.ndarray:
    n = np.isfinite(h).sum(0)
    return np.where(n, np.sqrt(np.nansum((h - _nanmean(h)) ** 2, 0) / np.maximum(n, 1)), np.nan).astype("f4")


# ── price, notices, insiders ──
def market(b: pd.DataFrame, iwm: pd.DataFrame, a: int) -> dict[str, Any]:
    """What the price says on the evening of session number `a`. `over`: growth over small caps by session, in logs, the last one is `a`."""
    h, small, days = ins.history(b, a), ins.history(iwm, a), uf.sessions()
    lr = np.log1p(np.maximum(h["r"], -0.99))
    c, i = np.r_[0, np.cumsum(lr)], np.r_[0, np.cumsum(np.log1p(small["r"]))]
    f = {f"m_r{n}": c[-1] - c[-1 - n] for n in (1, 5, 21, 63, 126)}
    f |= {"m_r12_1": c[-22] - c[-253], "m_x5": f["m_r5"] - (i[-1] - i[-6]), "m_hi52": c[-1] - c[-252:].max(), "m_sd60": lr[-60:].std(ddof=1)}
    dv = h["dv"][-20:]
    end = a if days[a + 1].month != days[a].month else int(days.searchsorted(days[a].replace(day=1))) - 1  # the spread is measured at month ends
    bars = b[(b.index <= days[end]) & (b["high"] > 0) & (b["low"] > 0)]
    return {"facts": f, "px": h["p"][-1], "held": h["pf"][-1], "dv": np.nanmean(dv) if np.isfinite(dv).sum() >= 5 else math.nan,
            "half": ins.half_spread(b, days[end]) if len(bars) > 30 else math.nan, "over": c - i}


def half(measured: float, mc: float, past: dict[str, list[float]]) -> tuple[float, float]:
    """(the stock's own half-spread, the one to charge: at least the usual one of its size among the last 400 filings)."""
    if not np.isfinite(measured):  # no highs and lows: half more than its size group pays
        measured = 1.5 * config()["no_high_low"][int(np.clip((math.log10(mc) - 7.5) * 2, 0, 7))]
    own = float(np.clip(measured, 0.0002, 0.03))
    same = past.get(_size(mc), [])
    return own, max(own, float(np.median(same))) if len(same) >= 20 else own


def _size(mc: float) -> str:
    return str(int(np.clip((math.log10(mc) - 7.5) * 4, 0, 14)))


def notices(filed: list[tuple[str, str]], over: np.ndarray, a: int) -> dict[str, float]:
    """8-K notices known before the next open. `filed`: (time the SEC accepted it, items). A notice belongs to the first session that opens after it."""
    s, ks = uf.sessions(), []
    for when, items in filed:
        t = pd.Timestamp(when).tz_convert(uf.NY)
        k = int(s.searchsorted(t.tz_localize(None).normalize(), side="right" if t.hour * 60 + t.minute >= 565 else "left"))
        if k <= a + 1:
            ks.append((k, items))

    def between(x: int, y: int) -> float:
        return float(over[y - a - 1] - over[x - a - 1])

    last = max((k for k, items in ks if "2.02" in items), default=-9999)  # 2.02: the results are out
    f = {"g_age": math.nan, "g_rx": math.nan, "g_since": math.nan}
    if a + 1 - last <= 120:
        f["g_age"] = a + 1 - last
        if last <= a:
            f["g_rx"] = between(last - 1, last)
        if last < a:
            f["g_since"] = between(last, a)
    f["g_n8k"] = sum(k >= a - 62 for k, _ in ks)
    return f | {f"g_{x}": sum(k >= a - 62 and x in items for k, items in ks) for x in ("3.02", "5.02", "1.01", "8.01", "7.01")}


def insiders(rows: Iterable[dict[str, Any]], mc: float, a: int) -> dict[str, float]:
    """Open-market purchases of 62 sessions. The lab dated them in Malaysian time, so one filed after noon in New York counts a day later."""
    value, who = 0.0, set()
    for r in rows:
        day = (pd.Timestamp(r["kd"]) + pd.Timedelta(hours=8)).tz_localize(None).normalize()
        if a - 62 <= _at(day) + 1 <= a and 1000 <= r["val"] <= 5e7 and not r["ten"]:
            value += r["val"]
            who |= {(day, r["ins"])} if r["ins"] else set()
    return {"i_val": value / mc, "i_n": len(who)}


def inputs(f: dict[str, float], m: dict[str, Any], mc: float, news: dict[str, float], bought: dict[str, float]) -> dict[str, float]:
    """All 98 facts by the lab's names."""
    ev = np.maximum(mc + f["$DEBT"] - f["$CASH"], 0.1 * mc)
    over_mc = {"ep": "NI", "cfp": "CFO", "sp": "REV", "fcfp": "FCF", "bp": "EQ", "repp": "REP", "divp": "DIV", "issp": "ISS", "rdp": "RD",
               "sbcp": "SBC", "cashp": "CASH", "ncav": "NCA", "dep": "qdNI", "debtp": "DEBT"}
    return (m["facts"] | {"m_mc": math.log(mc), "m_turn": m["dv"] / mc} | {f"v_{k}": f[f"${x}"] / mc for k, x in over_mc.items()}
            | {"v_gpev": f["$GP"] / ev, "v_oiev": f["$OI"] / ev, "v_nrep": (f["$REP"] - f["$ISS"]) / mc}
            | {f"f_{k}": v for k, v in f.items() if k[0] != "$"} | news | bought)


# ── the score ──
@lru_cache(maxsize=2)
def model(year: int) -> dict[str, np.ndarray]:
    years = sorted(int(p.stem[-4:]) for p in CONFIG.glob("filing_drift_2*.npz"))
    with np.load(CONFIG / f"filing_drift_{max((y for y in years if y <= year), default=years[0])}.npz") as z:
        return dict(z)


def answers(x: dict[str, float], year: int) -> np.ndarray:
    """The 12 models' answers for one filing: for 10, 21 and 42 sessions, all facts then accounts alone, trees then ridge."""
    m, out = model(year), []
    v = np.array([x[n] for n in m["names"]], "f4")
    for h in range(3):
        bins = np.array([1 + min(int(np.searchsorted(e, w)), 30) if np.isfinite(w) else 0 for e, w in zip(m["edges"][h], v, strict=True)])
        for kind, use in (("all", slice(None)), ("acct", m["acct"])):
            b = bins[use]
            at = np.zeros(m[f"feat_{kind}"].shape[1:2] + (3,), int)  # trees x 3 seeds
            for depth in range(4):
                node = (1 << depth) - 1 + at
                t, s = np.ogrid[:at.shape[0], :3]
                feature, cut = m[f"feat_{kind}"][h][t, s, node], m[f"cut_{kind}"][h][t, s, node]
                at = 2 * at + ((feature >= 0) & (b[feature] > cut))
            out += [m[f"leaf_{kind}"][h][t, s, at].sum() / 3, np.where(b > 0, (b - 16) / 16, 0) @ m[f"ridge_{kind}"][h]]
    return np.array(out)


ANSWERS = [f"r{i}" for i in range(12)]


def window(past: pd.DataFrame, a: int) -> tuple[np.ndarray, np.ndarray]:
    """The sorted answers and sorted sums of the filings of the 250 sessions before `a`."""
    s = uf.sessions()
    w = past[(past["day"] >= str(s[a - WINDOW].date())) & (past["day"] < str(s[a].date()))]
    if len(w) <= ENOUGH:
        raise RuntimeError(f"only {len(w)} scored filings before {s[a].date()}: too few to rank against")
    return np.sort(w[ANSWERS].to_numpy(), axis=0), np.sort(w["total"].to_numpy())


def rank(ans: np.ndarray, win: tuple[np.ndarray, np.ndarray]) -> tuple[float, float]:
    """(sum of the 12 ranks, the score: its own rank), each the share of past filings below."""
    each, totals = win
    total = float(sum(np.searchsorted(each[:, i], x) for i, x in enumerate(ans.astype("f4"))) / len(each))
    return total, float(np.searchsorted(totals, total - 1e-6) / len(totals))  # the stored sums are rounded


# ── reading the filings, a few a tick ──
def _load(name: str, default: Any) -> Any:
    try:
        return json.loads((CACHE / name).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def _save(name: str, data: Any) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.tmp"
    tmp.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, CACHE / name)


def memory() -> tuple[pd.DataFrame, dict[str, Any]]:
    """The scores of past filings and what earlier evenings left. Lost files start again from the lab's last day and read every one since."""
    S = _load("state.json", None)
    if S and (CACHE / "past.parquet").exists():
        return pd.read_parquet(CACHE / "past.parquet"), S
    with np.load(CONFIG / "filing_drift_seed.npz") as z:
        past = pd.DataFrame(z["answers"], columns=ANSWERS).assign(total=z["total"], cik=np.char.zfill(z["cik"].astype(str), 10))
        past["day"] = z["days"][z["day"]].astype(str)
        spreads = {str(g): [float(x) for x in v[np.isfinite(v)]] for g, v in enumerate(z["spreads"])}
        return past, {"through": str(z["through"]), "picks": [], "spreads": spreads}


def bars(first: str, others: Iterable[str], since: pd.Timestamp, upto: pd.Timestamp) -> sb.Bars:
    """Daily bars, asked again for the names without one of the last five sessions when `first`, an index fund, lacks it too: `stock_book`
    rebuilds a day that Yahoo lost only when no name of the request has it."""
    got, s = sb.yahoo([first, *others], since), uf.sessions()
    week = s[_at(upto) - 4:_at(upto) + 1]
    lost = [n for n, b in got.items() if len(week.difference(b.index))]
    return got | sb.yahoo(lost, since) if first in lost and len(lost) < len(got) else got


@lru_cache(maxsize=1)
def _evening(day: pd.Timestamp, syms: tuple[str, ...]) -> sb.Bars:
    """The evening's stocks and IWM up to `day`. A late or partial answer is an error."""
    got = {s: b.loc[:day] for s, b in bars("IWM", syms, day - pd.Timedelta(days=480), day).items()}
    alive = [b for b in got.values() if len(b) and b.index[-1] >= uf.sessions()[_at(day) - 5]]
    if day not in got.get("IWM", pd.DataFrame()).index or sum(b.index[-1] == day for b in alive) < ins.MIN_BARS * len(alive):
        raise RuntimeError(f"Yahoo does not have the {day.date()} bars yet")
    if len(got) < 0.7 * len(syms):
        raise RuntimeError(f"Yahoo answered for only {len(got)} of {len(syms) + 1} stocks")
    return got


def company(cik: str) -> dict[str, Any]:
    """8-K notices, Form 4 filings and whether insiders report at all, from the SEC's list of the company's last 1,000 filings."""
    d = json.loads(uf._get(f"https://data.sec.gov/submissions/CIK{cik}.json"))["filings"]["recent"]
    rows = list(zip(d["form"], d["acceptanceDateTime"], d["items"], d["accessionNumber"], d["filingDate"], strict=True))
    return {"notices": [(r[1], r[2]) for r in rows if r[0] == "8-K"], "insiders": [(r[3], r[4]) for r in rows if r[0] == "4"]}


def numbers(cik: str) -> bytes:
    """Every tagged number of a company's reports; nothing when it has none."""
    try:
        return uf._get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json")
    except RuntimeError as e:
        if "answered 404" in str(e):
            return b""
        raise


def look(cik: str, report: str, b: pd.DataFrame, iwm: pd.DataFrame, a: int, day: str, win: Any, spreads: dict[str, list[float]]) -> Any:
    """Score one report. "late": the SEC's data does not have it yet; None: not a filing the rule scores; else its row."""
    m = market(b, iwm, a)
    if not m["px"] >= MIN_PRICE:
        return None
    raw = numbers(cik)
    if report.encode() not in raw:
        return "late" if raw else None
    data, cover = json.loads(raw), dict[str, float]()
    for x in data["facts"].get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", []):
        if x["val"] > 1e5 and (pd.Timestamp(x["filed"]) - pd.Timestamp(x["end"])).days < 200:
            cover[x["filed"]] = max(cover.get(x["filed"], 0.0), float(x["val"]))
    mc = uf.shares(sorted(cover.items()), uf.sessions()[a]) * m["held"]
    f = accounts(data, report, day) if mc >= SMALL else None
    if f is None or not np.isfinite(f["roa"]):
        return None
    c = company(cik)
    if not c["insiders"]:  # the tested companies are those whose insiders report
        return None
    own, charged = half(m["half"], mc, spreads)
    news, year = notices(c["notices"], m["over"], a), uf.sessions()[a + 1].year
    ans = answers(inputs(f, m, mc, news, {"i_val": 0.0, "i_n": 0}), year)
    total, score = rank(ans, win)
    if score > NEAR and mc < BIG and charged < MAX_HALF:
        since = str(uf.sessions()[a - 64].date())
        rows = [uf.purchases(uf._get(f"edgar/data/{int(cik)}/{x}.txt").decode("latin-1")) for x, filed in c["insiders"] if since <= filed <= day]
        ans = answers(inputs(f, m, mc, news, insiders([r for r in rows if r and r["cik"] == cik], mc, a)), year)
        total, score = rank(ans, win)
    return {"day": str(uf.sessions()[a].date()), "cik": cik, "mc": mc, "own": own, "half": charged, "total": total, "score": score,
            "answers": [float(x) for x in ans]}


def collect(session: pd.Timestamp, stop: float) -> bool:
    """Read on until the clock (time.monotonic) says `stop`. True once every report filed by the evening of `session` is scored."""
    past, S = memory()
    P = _load("pending.json", {})
    try:
        while S["through"] < str(session.date()):
            if "day" not in P:
                days = uf.index_days(date.fromisoformat(S["through"]), session.date())
                if not days and len(USFederalHolidayCalendar().holidays(session, session)):  # the SEC is closed, New York is not
                    S["through"] = str(session.date())
                    _save("state.json", S)
                    break
                if not days:
                    raise RuntimeError(f"the SEC's list for {session.date()} is not out yet")
                known = uf.listed(session.date())
                files = dict.fromkeys((cik, path.split("/")[-1][:-4], known[cik][0]) for _, cik, _, path in uf.day_index(days[0], FORMS) if cik in known)
                P = {"day": str(days[0]), "todo": [list(x) for x in files], "syms": sorted({x[2] for x in files}), "rows": [], "late": []}
            a = _at(P["day"])
            win, price = window(past, a), _evening(uf.sessions()[a], tuple(P["syms"])) if P["todo"] else {}
            while P["todo"]:
                if time.monotonic() > stop:
                    return False
                cik, report, sym = P["todo"][0]
                r = look(cik, report, price[sym], price["IWM"], a, P["day"], win, S["spreads"]) if sym in price else None
                if r == "late":
                    P["late"].append(P["todo"][0])
                elif r:
                    P["rows"].append(r | {"sym": sym})
                P["todo"].pop(0)
            if len(P["late"]) > max(2, LATE * len(P["syms"])):
                P["todo"], P["late"] = P["late"], []
                raise RuntimeError(f"{len(P['todo'])} reports of {P['day']} are not in the SEC's data yet")
            if P["late"]:
                log.warning("filing drift: left out, not in the SEC's data: %s", ", ".join(x[2] for x in P["late"]))
            past = finish(past, S, P, a)
            P = {}
        return True
    finally:
        _save("pending.json", P)


def finish(past: pd.DataFrame, S: dict[str, Any], P: dict[str, Any], a: int) -> pd.DataFrame:
    """A day is read: its scores join the past, and its best small companies are the picks for the next close."""
    s, entry = uf.sessions(), str(uf.sessions()[a + 1].date())
    rows = pd.DataFrame([{"day": r["day"], "cik": r["cik"], "total": r["total"]} | dict(zip(ANSWERS, r["answers"], strict=True)) for r in P["rows"]])
    done = {(r["day"], r["cik"]) for r in P["rows"]}
    keep = [d >= str(s[a - WINDOW - 10].date()) and (d, c) not in done for d, c in zip(past["day"], past["cik"], strict=True)]
    past = pd.concat([past[keep], rows], ignore_index=True).astype(dict.fromkeys([*ANSWERS, "total"], "f4"))
    for r in P["rows"]:
        same = S["spreads"].setdefault(_size(r["mc"]), [])
        same.append(r["own"])
        del same[:-400]
    new = {r["sym"]: {"sym": r["sym"], "cik": r["cik"], "entry": entry, "score": round(r["score"], 4), "half": round(r["half"], 5),
                      "why": f"report of {P['day']}: the accounts rank above {100 * r['score']:.1f}% of a year's filings; worth ${r['mc'] / 1e6:,.0f}m"}
           for r in P["rows"] if r["score"] > CUT and SMALL <= r["mc"] < BIG and r["half"] < MAX_HALF}
    S["picks"] = [p for p in S["picks"] if p["entry"] >= entry and p["sym"] not in new] + list(new.values())
    S["through"] = P["day"]
    CACHE.mkdir(parents=True, exist_ok=True)
    past.to_parquet(CACHE / "past.tmp", index=False)
    os.replace(CACHE / "past.tmp", CACHE / "past.parquet")
    _save("state.json", S)
    return past


# ── the account ──
def closes(day: pd.Timestamp) -> float:
    """When New York closes that day."""
    return datetime.combine(day.date(), sb.closing("us", day.date()), uf.NY).timestamp()


def deadline(session: pd.Timestamp) -> float:
    """The last moment for orders after `session`: 15 minutes before the next close."""
    return closes(uf.after(session)) - 900


def decide(session: pd.Timestamp, L: dict[str, Any]) -> list[dict[str, Any]]:
    """Sell what has been held 21 sessions; buy tonight's picks. Both at the next close, sales first, the best score first."""
    entry, S = uf.after(session), memory()[1]
    out = [{"sym": s, "at": "close", "sell": 1.0, "why": f"{HOLD} sessions are over"} for s, p in L["positions"].items()
           if uf.after(p["day"], HOLD) <= entry]
    if S["through"] < str(session.date()):
        log.warning("filing drift: the reports of %s were not all read, so nothing is bought", session.date())
        return out
    kept = set(L["positions"]) - {o["sym"] for o in out}
    return out + [{"sym": p["sym"], "at": "close", "buy": 1 / SLOTS, "slots": SLOTS, **{k: p[k] for k in ("score", "half", "why")}}
                  for p in S["picks"] if p["entry"] == str(entry.date()) and p["sym"] not in kept]


def watch(L: dict[str, Any], now: float) -> bool:
    """In the last 10 minutes before a close with orders: read their bid and ask into the ledger, once. True when something was read."""
    day = pd.Timestamp(datetime.fromtimestamp(now, uf.NY).date())
    if not L["orders"] or day not in uf.sessions() or not closes(day) - 600 <= now < closes(day) or L["spreads"].get("day") == str(day.date()):
        return False
    L["spreads"] = {"day": str(day.date()), "read": datetime.fromtimestamp(now, UTC).isoformat(timespec="seconds"),
                    "seen": {o["sym"]: ud.quote(o["sym"]) for o in L["orders"]}}
    return True


def seen(L: dict[str, Any], sym: str, day: str) -> dict[str, Any] | None:
    """The bid and ask read before that close, if the market was open and they are real ones."""
    q = L["spreads"]["seen"].get(sym) if L["spreads"].get("day") == day else None
    if not q or q["quote_state"] != "REGULAR":
        return None
    own = (q["ask"] - q["bid"]) / (q["ask"] + q["bid"])
    return {"bid": q["bid"], "ask": q["ask"], "half": round(own, 5)} if own <= MAX_SEEN else None


def play(b: sb.Book, L: dict[str, Any], today: dict[str, pd.Series], bill: float, day: str) -> None:
    """One session on real bars: the night's interest, then the orders at the close, each paying the spread that was seen or the tested one.
    A buy without a trade that day waits for the next close, three in all."""
    L["cash"] *= 1 + bill / 252
    orders, before = L["orders"], {s: copy.deepcopy(p) for s, p in L["positions"].items()}
    est = {s: p["half"] for s, p in before.items()} | {o["sym"]: o["half"] for o in orders if "buy" in o}
    spread = {s: seen(L, s, day) for s in est}
    closed = len(L["trades"])
    sb.play(replace(b, slip=lambda s, price: price * (spread[s]["half"] if spread[s] else est[s])), L, today, day)
    for s, p in L["positions"].items():
        if s not in before:
            p |= {"half": est[s], "spread_in": spread[s] or UNSEEN}
    for t in L["trades"][closed:]:
        t |= {"spread_in": before[t["sym"]]["spread_in"], "spread_out": spread[t["sym"]] or UNSEEN}
    for o in orders:
        bar = today.get(o["sym"])
        if "buy" in o and (bar is None or not bar["volume"] > 0) and o.get("try", 1) < TRIES:
            L["orders"].append(o | {"try": o.get("try", 1) + 1})
    L["orders"].sort(key=lambda o: -o.get("score", 9))


def drop(L: dict[str, Any], s: str, day: str) -> None:
    """A holding that no longer trades. As in the test: a price that stood still means a deal, paid at the last price; anything else is
    booked at half of it."""
    p = L["positions"].pop(s)
    last = pd.Series(p["closes"])
    deal = len(last) > 5 and last.iloc[-1] > 1 and np.log(last).diff().std() < 0.006
    price = p["price"] * (1.0 if deal else 0.5)
    L["cash"] += p["qty"] * price
    p["got"] += p["qty"] * price
    L["equity"] = L["cash"] + sum(q["qty"] * q["price"] for q in L["positions"].values())
    L["days"][-1] |= {"equity": round(L["equity"], 2), "names": len(L["positions"]), "invested": round(1 - L["cash"] / L["equity"], 4)}
    L["orders"] = [o for o in L["orders"] if o["sym"] != s]
    L["trades"].append({"sym": s, "opened": p["day"], "closed": day, "exit": round(price, 4), "entry": p["entry"],
                        "pnl": round(p["got"] - p["paid"], 2), "ret_pct": round(100 * (p["got"] / p["paid"] - 1), 2),
                        "spread_in": p["spread_in"], "spread_out": UNSEEN,
                        "why": f"no longer trades: {'a deal, so the last price' if deal else 'no deal seen, so half the last price'}. Check it by hand"})


def advance(b: sb.Book, L: dict[str, Any], now: float) -> None:
    """Play every new session, then make the orders of the next close while it is still ahead."""
    due = sb.session_due(b, now)
    if L["cash"] is None:
        L["cash"] = L["equity"] = L["peak"] = b.equity0
    ends, since = deadline(due), pd.Timestamp(L["last"] or L["checked"] or due)
    frames = bars("SPY", ["^IRX", *sorted({*L["positions"], *(o["sym"] for o in L["orders"])})], since - pd.Timedelta(days=40), due)
    if "SPY" not in frames or "^IRX" not in frames:
        raise RuntimeError("no SPY or T-bill bars, so the session list or the interest is unknown")
    days, bills = frames["SPY"].index, frames["^IRX"]["close"] / 100
    week = uf.sessions()[max(_at(since), _at(due) - 4):]
    if len(gap := week[week <= due].difference(days)) and now < ends:  # a lost day would move its orders to the next close
        raise RuntimeError(f"no {gap[0].date()} bar for SPY yet")
    for d in days[(days > since) & (days <= due)] if L["since"] else []:
        today, names = {s: f.loc[d] for s, f in frames.items() if d in f.index}, {*L["positions"], *(o["sym"] for o in L["orders"])}
        partly = len(names - set(today)) > 0.2 * max(len(names), 5)
        if partly and now < ends:
            raise RuntimeError(f"no {d.date()} bars for {', '.join(sorted(names - set(today))[:5])}")
        play(b, L, today, float(bills[bills.index < d].iloc[-1]), str(d.date()))
        for s, p in list(L["positions"].items()):
            if s in today:
                p |= {"idle": 0, "closes": [round(float(x), 4) for x in frames[s]["close"].loc[:d].tail(25)]}
            elif not partly:  # when Yahoo gave only a part, a missing bar says nothing about the stock
                p["idle"] += 1
                if p["idle"] >= GONE:
                    drop(L, s, str(d.date()))
    L["checked"] = str(due.date())
    if due not in days:  # a holiday: the saved orders stay for the next session
        return
    if now > time.time() - 86_400:  # reading took time; a test sets its own clock
        now = max(now, time.time())
    if L["killed"]:
        L["orders"] = [{"sym": s, "at": "close", "sell": 1.0, "why": "stop rule"} for s in L["positions"]]
    elif now >= ends:
        L["late"] += 1
    else:
        new = decide(due, L)
        L["since"], L["last"], L["made"] = L["since"] or now, L["last"] or str(due.date()), now
        wait = [o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}]
        L["orders"] = sorted(wait + new, key=lambda o: -o.get("score", 9))


BLANK = sb.BLANK | {"spreads": {}}
BOOK = sb.Book(rule="us-filing-drift", file="us_filing_drift.json", venue="us", decide=lambda session, ledger: [], tier="WIN", equity0=100_000.0,
               halt_pct=26,  # 1.25 x 21, as in round 19
               tested={"year_pct": 19.9, "sharpe": 1.47, "max_drawdown_pct": 24, "window": "2016 to 2026-12-21", "trades": 832, "win_pct": 56,
                       "note": "dead companies in; at twice the cost 13.0%, no better than SPY"},
               ready=6.5, until="close")  # the SEC's list is out about 6 hours after the close


def _put(old: dict[str, Any], new: dict[str, Any]) -> None:
    """Write the ledger unless somebody else moved it meanwhile."""
    with bot._lock() as got:
        if got and copy.deepcopy(BLANK) | bot._read(BOOK.file, {}) == old:
            bot._write(BOOK.file, new)


def tick(now: float | None = None) -> None:
    """One guarded look: bid and ask before a close; in the evening a few filings at a time, then the account."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = copy.deepcopy(BLANK) | bot._read(BOOK.file, {})
    new, session = copy.deepcopy(old), sb.session_due(BOOK, t)
    if watch(new, t):
        _put(old, new)
        return
    if sb.L_done(old) or t < old["next_try"] or old["checked"] == str(session.date()) or bot.lid_closed():
        return
    ends, wait = deadline(session), _load("wait.json", {"until": 0.0})
    if session in uf.sessions() and t < ends:
        done = False
        if t >= wait["until"]:
            try:
                done = collect(session, time.monotonic() + BITE)
                if wait["until"]:
                    _save("wait.json", {"until": 0.0, "error": None})
            except Exception as e:  # shown by status and tried again
                log.exception("filing drift: reading the filings failed")
                _save("wait.json", {"until": t + sb.RETRY, "error": f"{type(e).__name__}: {str(e)[:150]}"})
        if not done and t < ends - GIVE_UP:
            return
    try:
        advance(BOOK, new, t)
        new["error"], new["next_try"] = None, 0.0
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("%s paper job failed", BOOK.file)
        new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
    _put(old, new)


def status() -> dict[str, Any]:
    """For the API. Reads files only. `cost_a_side_pct`: the half-spreads that were seen, against the 0.8% a side the rule can bear."""
    s, L = sb.status(BOOK), bot._read(BOOK.file, {})
    fills = [p.get("spread_in") for p in L.get("positions", {}).values()] + [t[k] for t in L.get("trades", []) for k in ("spread_in", "spread_out")]
    real = [q["half"] for q in fills if isinstance(q, dict)]
    return s | {"positions": [{k: v for k, v in p.items() if k != "closes"} for p in s["positions"]], "error": s["error"] or _load("wait.json", {}).get("error"), "fills": len(fills), "spreads_seen": len(real),
                "cost_a_side_pct": round(100 * (float(np.mean(real)) + sb.VENUE["us"]["buy"]), 2) if real else None}
