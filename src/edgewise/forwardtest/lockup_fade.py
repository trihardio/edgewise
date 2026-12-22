"""Lock-up Fade on paper (round 19, us_factory lab): short hot new US stocks into the day their insiders may sell.

After an IPO the insiders must hold their shares for about 180 days. The rule, copied from the lab's lock and lockbook
(tests/test_lockup_fade.py plays its trades again):
- IPO: a company's first 424B4 prospectus, 10 to 600 days after its first S-1, F-1 or S-11; first price within 6 sessions; daily
  volatility over 0.8% (drops blank-check shells); price $5+. Day 180 counts calendar days from the prospectus.
- Short at the close 15 (or 20) sessions before day 180, cover at the close 1 session before it, on it or 3 sessions after it.
- Only stocks up 30%+ since their first close, most versions also only a cap of $1bn+; turnover $2m+ or $10m+ a day.
- The lab's January pick is five versions, a fifth of the account each: 25% of that a trade, at most four at once. The picks of 2026
  and 2027 are in config/round19/lockup_fade.json (made by wiring_us/fit_filings.py on data to 2026-12-21).
- Long IWM (small US stocks) for the value of every short, set again each day.
- Costs a side: 0.08% (cap $1bn+) or 0.20%, plus 0.05% for the IWM leg.
- ASSUMPTION: the borrow fee is a flat 25% a year, as in the test. No free source gives the real fee, or says whether the shares can
  be borrowed at all. At 50% the test makes 8.3% a year, at 100% 3.1%.

The reviewer: the edge has not paid since 2022 (28 stocks, -1.2% each), and without 2019 to 2021 it makes 4.6% a year.

`stock_book` cannot hold shorts, so this module keeps its own 100,000 dollar ledger in the same form, under the same lock. A stock's
short is booked as the test does it: its value moves with the price, and the result, the borrow fee and the IWM leg go to the account
every session. Covers happen at the close that was fixed on the day of entry, also when the Mac was asleep.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import os
import time
from datetime import date
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from edgewise.forwardtest import bot
from edgewise.forwardtest import stock_book as sb
from edgewise.forwardtest import us_filings as uf

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round19/lockup_fade.json"
IPOS = bot.ROOT / "data/cache/lockup_fade/ipos.json"  # the config's list of new stocks, carried on from the SEC's daily lists
SHARE, SLOTS = 0.25, 4   # of each version's fifth
BORROW, HEDGE_FEE = 0.25, 0.0005
FIRST = ("S-1", "F-1", "S-11")
CATCH_UP = 25            # daily lists read in one look


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def versions(day: pd.Timestamp) -> list[dict[str, Any]]:
    """The five versions of the year of an entry session."""
    picks = config()["picks"]
    return picks[str(max(int(y) for y in picks if int(y) <= day.year))]


def label(v: dict[str, Any]) -> str:
    return f"{v['back']}/{v['out']:+d}/{v['filter']}/{v['turnover'] / 1e6:.0f}m"


def expiry(filed: str) -> int:
    """Number of the first session on or after day 180."""
    return int(uf.sessions().searchsorted(pd.Timestamp(filed) + pd.Timedelta(days=180)))


# ── the rule ──
def look(b: pd.DataFrame, filed: str, day: pd.Timestamp) -> dict[str, float] | None:
    """What is known of a new stock at the close of `day`; None when it is not an ordinary IPO or too young."""
    S = uf.sessions()
    k, d, b = int(S.searchsorted(pd.Timestamp(filed))), int(S.searchsorted(day)), b[b.index <= day]
    if not len(b):
        return None
    first = int(S.searchsorted(b.index[0]))
    if not -3 <= first - k <= 6 or d + 1 - first < 40:
        return None
    r = growth(b).reindex(S[first + 1:d + 1]).fillna(0).to_numpy()
    calm = r[:max(0, expiry(filed) - 20 - first - 1)]
    calm = calm[calm != 0]
    late = b["split"].where(b["split"] > 0, 1.0)[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
    price = (b["close"] * late).reindex(S[first:d + 1]).ffill(limit=10).iloc[-1]
    if len(calm) <= 20 or not calm.std() > 0.008 or not price >= 5:
        return None
    usd = (b["close"] * b["volume"]).reindex(S[max(first, d - 19):d + 1]).dropna()
    return {"gain": float(np.prod(1 + r)) - 1, "price": float(price), "turnover": usd.mean() if len(usd) >= 5 else math.nan}


def growth(b: pd.DataFrame) -> pd.Series:
    """Daily return with dividends; one of half the price or more is left out, as in the lab."""
    prev = b["close"].shift(1)
    return (b["close"] + b["div"].fillna(0).where(lambda x: x < 0.5 * prev, 0.0)) / prev - 1


def fits(v: dict[str, Any], x: dict[str, float]) -> bool:
    big, win = x["mc"] >= 1e9, x["gain"] >= 0.3
    if x["turnover"] < v["turnover"] or (math.isnan(x["turnover"]) and not x["mc"] >= 5e8):
        return False
    return {"big": big, "win": win, "either": big or win, "both": big and win, "all": True}[v["filter"]]


def coming(ipos: dict[str, Any], entry: pd.Timestamp, rules: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Companies whose entry session is `entry`, with the versions that look at them."""
    t = int(uf.sessions().searchsorted(entry))
    out = {cik: [v for v in rules if expiry(x["filed"]) - v["back"] == t] for cik, x in ipos.items()}
    return {cik: v for cik, v in out.items() if v}


def orders(day: pd.Timestamp, ipos: dict[str, Any], todo: dict[str, list[dict[str, Any]]], bars: sb.Bars,
           covers: dict[str, list[tuple[str, float]]], share: float) -> list[dict[str, Any]]:
    """Tomorrow's shorts, the stock that rose most first."""
    S, out = uf.sessions(), []
    for cik, rules in todo.items():
        name, e = ipos[cik], expiry(ipos[cik]["filed"])
        x = look(bars[name["sym"]], name["filed"], day) if name["sym"] in bars else None
        if x is None:
            continue
        x["mc"] = uf.shares(covers.get(cik, []), day) * x["price"]
        for v in rules:
            if fits(v, x):
                out.append({"sym": f"{name['sym']}|{label(v)}", "at": "close", "short": share, "exit": str(S[e + v["out"]].date()),
                            "until": str(S[e - v["back"] + 3].date()), "cost": (0.0008 if x["mc"] >= 1e9 else 0.002) + HEDGE_FEE,
                            "gain": x["gain"], "why": f"up {x['gain']:.0%} since its first close; insiders may sell from {S[e].date()}"})
    return sorted(out, key=lambda o: -o["gain"])


# ── the account ──
def play(L: dict[str, Any], bars: dict[str, pd.Series], iwm: float, day: str) -> None:
    """One session: every short moves, pays its fee and is hedged; covers and new shorts at the close."""
    before, fees = L["equity"], 0.0
    for key, p in list(L["positions"].items()):
        bar = bars.get(key.split("|")[0])
        r = float(bar["r"]) if bar is not None and np.isfinite(bar["r"]) else 0.0
        fee = p["value"] * BORROW / 252
        gain = p["value"] * (iwm - r) - fee
        p["value"] *= 1 + r
        if bar is not None:
            if bar["split"] > 0:
                p["qty"], p["entry"] = p["qty"] * bar["split"], p["entry"] / bar["split"]
            p["price"] = float(bar["close"])
        gone = bar is None and day >= str(uf.after(p["exit"], 5).date())  # it stopped trading: the last price stands
        if (day >= p["exit"] and bar is not None) or gone:
            gain -= p["value"] * p["cost"]
        L["equity"] += gain
        p["pnl"] += gain
        fees += fee
        if (day >= p["exit"] and bar is not None) or gone:
            L["trades"].append({"sym": key, "opened": p["day"], "closed": day, "entry": round(p["entry"], 4), "exit": round(p["price"], 4),
                                "pnl": round(p["pnl"], 2), "ret_pct": round(100 * p["pnl"] / p["paid"], 2),
                                "why": "stopped trading" if gone else p["why_exit"]})
            del L["positions"][key]
    wait = []
    for o in L["orders"]:
        sym, rule = o["sym"].split("|")
        bar = bars.get(sym)
        if bar is None or not bar["volume"] > 0:
            wait += [o] if day < o["until"] else []
        elif sum(k.partition("|")[2] == rule for k in L["positions"]) < SLOTS and o["sym"] not in L["positions"]:
            size, price = o["short"] * before, float(bar["close"])
            L["equity"] -= size * o["cost"]
            L["positions"][o["sym"]] = {"value": size, "paid": size, "qty": -size / price, "entry": price, "price": price, "day": day,
                                        "exit": o["exit"], "cost": o["cost"], "pnl": -size * o["cost"], "stop": None,
                                        "why_exit": f"{rule.split('/')[1]} sessions from day 180"}
    L["orders"] = wait
    for p in L["positions"].values():
        p["weight"] = round(-p["value"] / L["equity"], 5)
    short = sum(p["value"] for p in L["positions"].values())
    L["peak"], L["last"] = max(L["peak"], L["equity"]), day
    L["days"].append({"day": day, "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                      "names": len({k.split("|")[0] for k in L["positions"]}), "short": round(short / L["equity"], 4), "borrow": round(fees, 2)})
    if L["equity"] <= L["peak"] * (1 - CLOCK.halt_pct / 100) and not L["killed"]:
        L["killed"], L["orders"] = day, []
        for p in L["positions"].values():
            p |= {"exit": str(uf.after(day).date()), "why_exit": "stop rule"}


# ── live data ──
def new_stocks(upto: pd.Timestamp) -> dict[str, Any]:
    """The list of IPOs of the last 200 days, brought up to date from the SEC's daily lists."""
    try:
        got = json.loads(IPOS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        got = copy.deepcopy(config()["ipos"])
    days = uf.index_days(date.fromisoformat(got["through"]), upto.date())[:CATCH_UP]
    for d in days:
        for _, cik, filed, _ in uf.day_index(d, {"424B4"}):
            add(got["list"], cik, filed)
        got["through"] = str(d)
    if days:
        old = str((upto - pd.Timedelta(days=230)).date())
        got["list"] = {c: x for c, x in got["list"].items() if x["filed"] >= old}
        IPOS.parent.mkdir(parents=True, exist_ok=True)
        tmp = IPOS.with_suffix(".tmp")
        tmp.write_text(json.dumps(got), encoding="utf-8")
        os.replace(tmp, IPOS)
    if got["through"] < str((upto - pd.Timedelta(days=7)).date()):
        raise RuntimeError(f"the list of new stocks stops at {got['through']}")
    return got["list"]


def add(ipos: dict[str, Any], cik: str, filed: str) -> None:
    """Keep a prospectus if it is the company's first and follows its first registration by 10 to 600 days."""
    if cik in ipos:
        return
    c = uf.company(cik, whole=True)
    start = min((d for f, d in c["filings"] if f in FIRST), default=None)
    if min((d for f, d in c["filings"] if f == "424B4"), default=filed) == filed and start and (
            10 <= (pd.Timestamp(filed) - pd.Timestamp(start)).days <= 600):
        ipos[cik] = {"filed": filed, "name": c["name"]}


def decide(day: pd.Timestamp) -> list[dict[str, Any]]:
    """Shorts for the next close, from facts of `day` and before."""
    ipos, entry = new_stocks(day), uf.after(day)
    todo = coming(ipos, entry, versions(entry))
    for cik in list(todo):
        known = uf.company(cik)["tickers"]
        if known:
            ipos[cik]["sym"] = known[0]
        else:
            log.warning("lock-up fade: %s has no ticker at the SEC, left out", ipos[cik]["name"])
            del todo[cik]
    if not todo:
        return []
    syms = [ipos[c]["sym"] for c in todo]
    bars = sb.yahoo([*syms, "IWM"], pd.Timestamp(min(ipos[c]["filed"] for c in todo)) - pd.Timedelta(days=10))
    if "IWM" not in bars or day not in bars["IWM"].index or (late := [s for s in syms if s in bars and bars[s].index[-1] < day]):
        raise RuntimeError(f"no {day.date()} bars yet for {', '.join(late) if 'IWM' in bars and day in bars['IWM'].index else 'IWM'}")
    if gone := [s for s in syms if s not in bars]:
        log.warning("lock-up fade: Yahoo has no prices for %s, left out", ", ".join(gone))
    bars = {s: b.loc[:day] for s, b in bars.items()}
    return orders(day, ipos, todo, bars, {c: uf.covers(c) for c in todo}, SHARE / len(versions(entry)))


def advance(L: dict[str, Any], now: float) -> None:
    """Play every new session on real bars, then make tomorrow's orders while tomorrow's close is still ahead."""
    due = sb.session_due(CLOCK, now)
    if L["equity"] is None:
        L["cash"] = L["equity"] = L["peak"] = CLOCK.equity0
    names = {k.split("|")[0] for k in (*L["positions"], *(o["sym"] for o in L["orders"]))}
    since = pd.Timestamp(L["last"] or L["checked"] or due)
    frames = {s: f.assign(r=growth(f)) for s, f in sb.yahoo(["IWM", *sorted(names)], since).items()}
    if "IWM" not in frames:
        raise RuntimeError("no IWM bars, so the session list is unknown")
    days = frames["IWM"].index
    if L["since"]:
        for d in days[(days > since) & (days <= due)]:
            today = {s: f.loc[d] for s, f in frames.items() if d in f.index}
            if len(missing := names - set(today)) > 0.2 * max(len(names), 5):
                raise RuntimeError(f"no {d.date()} bars for {', '.join(sorted(missing)[:5])}")
            play(L, today, float(today["IWM"]["r"]), str(d.date()))
    opens = sb.next_open(CLOCK, due)
    if due not in days and now < opens:
        raise RuntimeError(f"no bar for {due.date()} yet (or a holiday)")
    L["checked"] = str(due.date())
    if due not in days or L["killed"]:  # a holiday: the saved orders stay for the next session
        return
    if now >= opens:
        L["late"], L["orders"] = L["late"] + 1, []
        return
    new = decide(due)
    L["since"], L["last"], L["made"] = L["since"] or now, L["last"] or str(due.date()), now
    L["orders"] = [o for o in L["orders"] if o["sym"] not in {n["sym"] for n in new}] + new


CLOCK = sb.Book(rule="us-lockup-fade", file="lockup_fade.json", venue="us", decide=lambda day, _: decide(day), halt_pct=30,
                tier="MOONSHOT", equity0=100_000.0, ready=3.0, until="close",
                tested={"year_pct": 11.6, "sharpe": 0.95, "max_drawdown_pct": 24.2, "window": "2014 to 2026-12-21",
                        "note": "has not paid since 2022 (1.0% a year); the borrow fee is assumed, 25% a year"})


def tick(now: float | None = None) -> None:
    """`stock_book.tick` with this module's own account."""
    t = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    old = copy.deepcopy(sb.BLANK) | bot._read(CLOCK.file, {})
    if sb.L_done(old) or t < old["next_try"] or old["checked"] == str(sb.session_due(CLOCK, t).date()) or bot.lid_closed():
        return
    new = copy.deepcopy(old)
    try:
        advance(new, t)
        new["error"], new["next_try"] = None, 0.0
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("lock-up fade paper job failed")
        new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": t + sb.RETRY}
    with bot._lock() as got:
        if got and copy.deepcopy(sb.BLANK) | bot._read(CLOCK.file, {}) == old:
            bot._write(CLOCK.file, new)


def status() -> dict[str, Any]:
    """The account, with the five versions' shorts added up by stock and the IWM leg against them."""
    s, by = sb.status(CLOCK), {}
    for p in s["positions"]:
        q = by.setdefault(p["symbol"].split("|")[0], {"side": "short", "qty": 0.0, "weight": 0.0, "pnl": 0.0, "lots": 0, "stop": None})
        q |= {c: q[c] + p[c] for c in ("qty", "weight", "pnl")}
        q |= {"lots": q["lots"] + 1, "price": p["price"], "entry": p["entry"], "day": p["day"], "exit": max(q.get("exit", ""), p["exit"])}
    out = [{"symbol": k, **q, "pnl": round(q["pnl"], 2)} for k, q in by.items()]
    if out:
        out.append({"symbol": "IWM", "side": "long", "weight": round(-sum(q["weight"] for q in by.values()), 5), "why": "against the shorts"})

    def plain(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return [x | dict(zip(("sym", "version"), x["sym"].split("|"), strict=True)) for x in rows]

    return s | {"positions": out, "orders": plain(s["orders"]), "trades": plain(s["trades"])}
