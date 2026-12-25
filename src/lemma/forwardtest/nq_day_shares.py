"""Nasdaq Day Book in QQQ shares on paper (round 23, lab nq_shares): two accounts, the day half alone and the whole book.

The rule of `nq_day_book.py` read on the funds QQQ and SPY, whose band, fade, calendar and minute checks are used from there. All of it is held in
QQQ, SPY's part at 0.8 of its size. No opening range. A port of the reviewer's rebuild, `scripts/research/round23/review_nq_shares/rebuild.py`.
- Day: the wanted position by five-minute bar is the weighted band and fade of both funds. Flat in the closing auction.
- Night (whole book only): at 15:45 the share of the last 15, 30, 60 and 120 minutes that fell, on both funds; bought in the closing auction, sold
  at the next session's open, half sessions included. None after a half session.
- Weights: mean / variance over all earlier years, chosen each January by `scripts/research/round23/wire_nq_day_shares.py`: the bands share 1 and
  the nights share 1. A year without weights raises an error.
- Yesterday's close is the official one less a dividend that went ex; a night keeps 85% of the dividend.
- IBKR's tiered fees, 1 cent a share a side by day, half a cent in the auctions, the SEC and FINRA fees on sales.

The text of the rule left three things open, worth 1.6 points a year on 13,500 dollars. They are settled as the lab did:
1. Shares are rounded to the nearest whole share, not cut.
2. The fades of QQQ and SPY get half each when both paid in earlier years, all of it when one did; they are not weighed by mean / variance.
3. The 25% step is measured in those rounded shares: an order goes out when they are 25% of the account or more away from the shares held, or are zero.
   The night needs 25% too.

Judged after the fact, as `nq_day_book.py` is: a session is played from 00:30 UTC on LSE's stored minutes, one minute after each signal, with Yahoo's
official closes and dividends. So no live price is needed, and a day the app was shut is played later. All sizes come from last evening's equity and
today's opening price. Interest on idle cash is not counted, as in the test. Nothing reaches a broker.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from functools import lru_cache, partial
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd

from lemma.data import lse
from lemma.forwardtest import bot
from lemma.forwardtest import nq_day_book as nq
from lemma.forwardtest import stock_book as sb
from lemma.forwardtest import us_filings as uf
from lemma.forwardtest.lit_nq import NY, RETRY, first_try

log = logging.getLogger(__name__)
CONFIG = bot.ROOT / "config/round23/nq_day_shares.json"
CACHE = bot.ROOT / "data/cache/nq_day_shares"  # one file a session; the next January's weights are made from them
HELD, PART = "QQQ", {"QQQ": 1.0, "SPY": 0.8}   # the fund traded, and the size each fund's signals get in it
STEP, KEEP = 0.25, 0.85
VOTE, LOOKS = 74, [71, 68, 62, 50]             # the bars that closed at 15:45 and 15, 30, 60 and 120 minutes before
DAY_SLIP, AUCTION = 0.01, 0.005                # dollars a share
SEC, TAF = 20.6e-6, 0.000195                   # on sales: of the money, and a share (rates of 2026)
Get = Callable[[date], dict[str, Any]]


@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def weights(year: int) -> dict[str, float]:
    """The January choice for this year. There is no fallback: last year's weights are not the tested rule."""
    if not (got := config()["weights"].get(str(year))):
        raise RuntimeError(f"no weights chosen for {year}: run scripts/research/round23/wire_nq_day_shares.py")
    return got


def session(day: date, step: int) -> date:
    """The New York session before (-1) or after (+1) this day, half sessions included. On some holidays only the futures trade."""
    return next(d for d in nq.walk(day, step) if pd.Timestamp(d) in uf.sessions())


# ── the prices ──
def fetch(sym: str, day: date) -> pd.DataFrame:
    """LSE's minutes from 09:30 to 16:04 New York."""
    a, b = (datetime.combine(day, t, NY).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") for t in (clock(9, 30), clock(16, 5)))
    return lse._lse_bars(("us_stocks", sym), f"NASDAQ:{sym}", "1m", a, b, 1000)


def session_bars(day: date, now: float) -> nq.Bars:
    """Both funds' minutes, kept on disk once they are complete. A half session needs its opening price only."""
    path = CACHE / f"{day}.parquet"
    if path.exists():
        d = pd.read_parquet(path)
        return {s: d[d["market"] == s].drop(columns="market") for s in PART}
    got = {s: fetch(s, day) for s in PART}
    for s, b in got.items():
        if nq.kind(day) == "full":
            nq.check(s, day, b, now)
        elif nq.OPEN not in nq.minutes(b) or not (b["open"] > 0).all():
            raise RuntimeError(f"LSE has no opening price of {s} on {day} yet")
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    pd.concat([b.assign(market=s) for s, b in got.items()]).to_parquet(tmp)
    tmp.replace(path)
    return got


def read(day: date, now: float) -> dict[str, Any]:
    bars = session_bars(day, now)
    return {s: nq.session(b) if nq.kind(day) == "full" else SimpleNamespace(open=float(b["open"].iloc[0])) for s, b in bars.items()}


def official(daily: sb.Bars, sym: str, day: date, last: float) -> float:
    """Yahoo's close of that day: the price of the closing auction. `last` is LSE's last trade before it."""
    d = daily.get(sym)
    if d is None or (t := pd.Timestamp(day)) not in d.index:
        raise RuntimeError(f"Yahoo has no {sym} close for {day} yet")
    if not abs(d["close"].at[t] / last - 1) <= 0.02:  # an empty close fails too. The widest since 2017 is 0.96%; a split would show here
        raise RuntimeError(f"Yahoo's {sym} close of {day} is {d['close'].at[t]:.2f}, LSE's last price {last:.2f}")
    return float(d["close"].at[t])


# ── the rule ──
def fee(n: float, price: float, sell: bool, slip: float) -> float:
    """What one order of n shares costs in dollars."""
    return (max(0.35, 0.0035 * n) + (0.0032 + slip) * n + (SEC * price + TAF) * n * sell) if n else 0.0


def day_trades(sym: str, day: date, past: list[date], get: Get, daily: sb.Bars) -> dict[str, Any]:
    """`nq.day_trades` with the official closes and dividends in the place of the contract changes."""
    q, p = past[-2:]
    last_q, last_p = (get(d)[sym].close[-1] for d in (q, p))
    off_q, off_p = official(daily, sym, q, last_q), official(daily, sym, p, last_p)
    div = daily[sym]["div"]
    paid = lambda a, b: float(div[(div.index > pd.Timestamp(a)) & (div.index <= pd.Timestamp(b))].sum())
    return nq.day_trades(get(day)[sym], [get(d)[sym] for d in past], math.log((off_p - paid(p, day)) / last_p),
                         math.log((off_q - paid(q, p)) / last_q * last_p / off_p))


def held(want: np.ndarray, unit: float, whole: Callable[[Any], Any] = np.round) -> np.ndarray:
    """The shares held in each bar. `unit` is the whole account in shares."""
    out, now = [], 0.0
    for x in whole(want * unit):
        if x != now and (x == 0 or abs(x - now) >= STEP * unit):
            now = x
        out.append(now)
    return np.array(out)


def play(L: dict[str, Any], day: date, get: Get, daily: sb.Bars, night: bool, whole: Callable[[Any], Any] = np.round) -> None:
    """One session: the night ends at 09:30, the day trades run to the closing auction, where the next night is bought."""
    eq, today, w, full = L["equity"], get(day), weights(day.year), nq.kind(day) == "full"
    s = today[HELD]
    unit = eq / s.open
    pnl: dict[str, float] = {}
    seen: dict[str, Any] = {"z": {}, "late_selling": {}}
    shares, buy, close = np.zeros(78), 0.0, s.open

    def book(piece: str, side: float, qty: float, entry: float, out: float, dollars: float, opened: str) -> None:
        pnl[piece] = dollars
        L["trades"].append({"sym": HELD, "piece": piece, "side": "long" if side > 0 else "short", "opened": opened, "closed": str(day),
                            "qty": float(qty), "entry": round(entry, 2), "exit": round(out, 2), "pnl": round(dollars, 2),
                            "ret_pct": round(100 * dollars / eq, 4), "why": piece})  # % of the account, as in nq_day_book

    if p := L["positions"].pop(HELD, None):
        d = daily[HELD]["div"]  # the day's own row is there before a full session is played; a half session has to wait for it too
        if pd.Timestamp(day) not in d.index:
            raise RuntimeError(f"Yahoo has no {HELD} row for {day} yet")
        gain = p["qty"] * (s.open + KEEP * float(d.at[pd.Timestamp(day)]) - p["entry"])
        book("night", 1, p["qty"], p["entry"], s.open, gain - p["fee"] - fee(p["qty"], s.open, True, AUCTION), p["day"])
    if full:
        past = [day]
        while len(past) <= nq.LOOK:
            past.append(nq.full(past[-1], -1))
        t = {m: day_trades(m, day, past[:0:-1], get, daily) for m in PART}
        votes = {m: float((x.close[VOTE] < x.close[LOOKS]).mean()) for m, x in today.items()}
        seen = {"z": {m: round(x["z"], 3) for m, x in t.items()}, "late_selling": votes}
        shares = held(sum(k * (w[f"band_{m}"] * t[m]["band"] + w[f"fade_{m}"] * t[m]["fade"]) for m, k in PART.items()), unit, whole)
        close = official(daily, HELD, day, s.close[-1])
        n = float(whole(unit * sum(k * w[f"night_{m}"] * votes[m] for m, k in PART.items())))
        buy = n if night and n >= STEP * unit else 0.0

    auction = buy - shares[-1]  # one order: what closes the day and what opens the night
    cost = fee(abs(auction), close, auction < 0, AUCTION)
    if shares.any():
        fill, orders = np.r_[s.fill[:-1], close], np.diff(np.r_[0.0, shares])
        paid = sum(fee(abs(x), a, x < 0, DAY_SLIP) for x, a in zip(orders, fill, strict=False)) + (cost if shares[-1] else 0.0)
        i = int(np.flatnonzero(shares)[0])
        book("day", shares[i], np.abs(shares).max(), fill[i], close, float((shares * np.diff(fill)).sum()) - paid, str(day))

    L["equity"] = float(eq + sum(pnl.values()))
    if not math.isfinite(L["equity"]):
        raise RuntimeError(f"a price or dividend of {day} is empty")
    L["peak"], L["last"], L["checked"], L["orders"] = max(L["peak"], L["equity"]), str(day), str(day), []
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = str(day)
    elif buy:
        L["positions"][HELD] = {"side": "long", "qty": buy, "entry": close, "price": close, "day": str(day),
                                "fee": 0.0 if shares[-1] else cost, "weight": round(buy * close / L["equity"], 4)}
        L["orders"].append({"sym": HELD, "at": "open", "sell": 1.0, "why": f"the night ends at 09:30 New York on {session(day, 1)}"})
    L["days"].append({"day": str(day), "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / eq - 1), 4),
                      "names": len(L["positions"]), "invested": round(sum(p["weight"] for p in L["positions"].values()), 4),
                      "pieces": {a: round(b, 2) for a, b in pnl.items()}, **seen})


# ── the accounts ──
HALT = 15  # 1.25 x 4.0 and 1.25 x 7.7 are both under the round's floor of 15
_book = partial(sb.Book, venue="us", decide=lambda day, ledger: [], tier="WIN", halt_pct=HALT)
DAY = _book(rule="us-nasdaq-day-half", file="nq_day_half.json", equity0=13_500.0,
            tested={"year_pct": 10.8, "sharpe": 1.63, "max_drawdown_pct": 4.0, "window": "2020 to 2026-12-24",
                    "note": "7.5% a year since 2023, 2.6% in 2026; 12.3% with the three open points settled as this account does"})
WHOLE = _book(rule="us-nasdaq-day-shares", file="nq_day_shares.json", equity0=10_000.0,
              tested={"year_pct": 23.5, "sharpe": 2.10, "max_drawdown_pct": 7.7, "window": "2020 to 2026-12-24",
                      "note": "on 25,000 dollars; 20.9% a year, Sharpe 1.93 on the 10,000 this account starts with. 19.0% a year since 2023"})
BOOKS = (DAY, WHOLE)


def start(now: float) -> str:
    """The last session that had begun: the first one played opens after the account does."""
    day = datetime.fromtimestamp(now, NY)
    return session(day.date() + timedelta(days=(day.time() >= clock(9, 30))), -1).isoformat()


def tick(now: float | None = None) -> None:
    """The books' loop calls this: one session an account a call. Runs while the crypto bot plays, as the other US accounts do."""
    now = time.time() if now is None else now
    if not bot.settings()["running"]:
        return
    get = lru_cache(maxsize=None)(lambda d: read(d, now))
    daily = lru_cache(maxsize=None)(lambda d: sb.yahoo([*PART], pd.Timestamp(d) - pd.Timedelta(days=7)))
    for b in BOOKS:
        old = copy.deepcopy(sb.BLANK) | bot._read(b.file, {})
        if old["killed"] or now < old["next_try"]:
            continue
        new = copy.deepcopy(old)
        if new["since"] is None:
            new |= {"since": now, "last": start(now), "equity": b.equity0, "peak": b.equity0}
        elif now < first_try(day := session(date.fromisoformat(old["last"]), 1)) or bot.lid_closed():
            continue
        else:
            try:
                play(new, day, get, daily(day), b is WHOLE)
                new |= {"made": now, "error": None, "next_try": 0.0}
            except Exception as e:  # shown on the ledger and tried again; the account stays as it was
                log.exception("%s paper job failed", b.rule)
                new = old | {"error": f"{type(e).__name__}: {lse._safe(e)[:200]}", "next_try": now + RETRY}
        with bot._lock() as got:
            if got and copy.deepcopy(sb.BLANK) | bot._read(b.file, {}) == old:
                bot._write(b.file, new)


def status() -> list[dict[str, Any]]:
    """For the API. Reads the files only: no network."""
    return [sb.status(b) for b in BOOKS]
