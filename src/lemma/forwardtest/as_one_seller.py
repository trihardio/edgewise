"""As-One Seller on paper: sell a week of BTC and ETH options when they are dear and all coins move as one (round 20, lab crypto_regime).

The rule is the reviewer's rebuild, `scripts/research/round20/review_crypto_regime/` (state.py, trades.py, book.py), copied and not
changed (tests/test_as_one_seller.py). Once a UTC day at 12:00, for each coin on Deribit:
- Key 1, options are dear: the rank of the 08:00 DVOL among its last 365 days and among its last 180, averaged, is 0.6 or more.
- Key 2, coins move as one, known at yesterday's close, over the 80 most traded Binance perps ($2m a day or more, 30 days old). Three
  measures: corr30, the variance of the average coin over the average variance, 30 days; corrz and corr90, the 20- and the 90-day mean
  of the squared average move, each move over that coin's own 30-day deviation. The mean of their ranks in 730 days is 0.6 or more.
- Both on: sell the Friday 4 to 10 days out, a third each as iron butterfly (short 0.50 delta, long 0.10), iron condor (0.30, 0.10) and
  put spread (0.30, 0.10). A day's sale is a seventh of the account in coins, half BTC and half ETH. Held to expiry, no hedge, no stop.

The review found the January choice among 32 near-equal versions to be a coin toss and says to trade this plain version, so there is
no yearly pick; `TESTED` holds its corrected chain. The plain version made 6.2% a year on the same build, Sharpe 1.60, worst fall 3.1%.
Size for a fall of 10%: a week in which every wing is run over costs 8% to 9% and is not in the data.

Paper fills: sold at the bid and bought at the ask, or at the mark less the tested half-spread where that is worse; Deribit's fees.
Quantities are fractions of a contract: at 100,000 dollars a BTC sale is under Deribit's smallest order of 0.1.
Sales are made from 12:00 to 16:00 UTC, the hours of the prints the review filled at; a later day is missed, never back-filled.
`config/round20/as_one_seller.json` is the review's own record of the two daily numbers behind key 2 up to 21 December 2026; later days
are added in the ledger. Its own 100,000 dollar account in `as_one_seller.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest import options as opt

log = logging.getLogger(__name__)
RULE, FILE = "crypto-as-one-seller", "as_one_seller.json"
SEED: dict[str, list[float]] = json.loads((bot.ROOT / "config/round20/as_one_seller.json").read_text(encoding="utf-8"))["rows"]
COINS, KEY, SHARE = ("BTC", "ETH"), 0.6, 1 / 7 / 2 / 3     # share of the account: a seventh a day, two coins, three structures
# (call or put, delta, sold or bought); the strike of the first 0.50 leg is used for both
LEGS = {"iron butterfly": ((-1, 0.5, -1), (-1, 0.1, 1), (1, 0.5, -1), (1, 0.1, 1)),
        "iron condor": ((-1, 0.3, -1), (-1, 0.1, 1), (1, 0.3, -1), (1, 0.1, 1)),
        "put spread": ((-1, 0.3, -1), (-1, 0.1, 1))}
TOP, MIN_QV, AGE, YEARS2 = 80, 2e6, 30, 730
NOT_COINS = ("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT")  # the review's filter for leveraged tokens; it drops JUP too, and the record is made with it
FEE, CAP, DELIVERY = 3e-4, 0.125, 1.5e-4
DAY = 86_400
OPEN, SHUT, RETRY = 12 * 3_600 + 30, 16 * 3_600, 300       # seconds after 00:00 UTC in which a sale may be made; between tries
HALT = 15.0                          # percent under the peak: the least a book gets (1.25 x the review's worst fall of 9.8% is 12); frozen 2026-12-23
TESTED = {"sharpe": 1.11, "year_pct": 6.8, "max_drawdown_pct": 9.8, "window": "2021-01 to 2026-12-21, with the review's January choice"}
# rows: {day: [corr30, squared average move]} after the seed. lots: the open sales. checks: both keys of every day
BLANK: dict[str, Any] = fb.BLANK | {"balance": fb.EQUITY0, "rows": {}, "lots": [], "trades": [], "checks": [], "funding": 0.0, "cost": 0.0}


# ── the keys ──
def rank(v: np.ndarray) -> float:
    """Where the last value stands among all of them, 0 to 1; ties count half."""
    return float(((v < v[-1]).sum() + 0.5 * ((v == v[-1]).sum() + 1)) / len(v))


def measures(close: pd.DataFrame, qv: pd.DataFrame, days: pd.DatetimeIndex) -> dict[str, list[float]]:
    """{day: [corr30, squared average move]} of the given days, from daily closes and dollar volumes, days x coins."""
    r = close.pct_change(fill_method=None)
    r = r.where(r.abs() < 5)
    med = qv.rolling(30, min_periods=20).median()
    ok = (med >= MIN_QV) & (close.notna().cumsum() >= AGE) & close.notna()
    top = ok & (med.where(ok).rank(axis=1, ascending=False) <= TOP)
    z = (r / r.rolling(30, min_periods=25).std()).where(top).mean(axis=1)
    out = {}
    for d in days:
        w = r.loc[:d].iloc[-30:].to_numpy()[:, top.loc[d].to_numpy()]
        w = w[:, np.isfinite(w).mean(0) >= 0.8]
        if len(w) < 30 or w.shape[1] < 10 or not np.isfinite(z[d]):
            raise RuntimeError(f"too few coins on {d.date()} to say whether they move as one")
        out[d.date().isoformat()] = [float(np.nanvar(np.nanmean(w, axis=1), ddof=1) / np.nanvar(w, axis=0, ddof=1).mean()), float(z[d] ** 2)]
    return out


def together(rows: dict[str, list[float]], day: date) -> float:
    """Key 2 at the close of `day`, from all rows up to it."""
    d = pd.DataFrame.from_dict(rows, orient="index", columns=["corr30", "sq"])
    d.index = pd.DatetimeIndex(d.index)
    d = d.sort_index().loc[:pd.Timestamp(day)]
    want = pd.date_range(end=pd.Timestamp(day), periods=YEARS2 + 89)
    if not want.isin(d.index).all():
        raise RuntimeError(f"the record of how coins move together has a gap before {day}")
    d = d.loc[want]
    parts = (d["corr30"], d["sq"].rolling(20, min_periods=18).mean(), d["sq"].rolling(90, min_periods=60).mean())
    return sum(rank(p.to_numpy()[-YEARS2:]) for p in parts) / 3


def dear(closes: dict[date, float], today: date) -> float:
    """Key 1: DVOL at 08:00 UTC of `today` against its last year and its last half year."""
    if today not in closes:
        raise RuntimeError("no DVOL for 08:00 UTC of today yet")
    parts = []
    for n in (365, 180):
        v = np.array([closes[d] for d in sorted(closes) if today - timedelta(days=n) < d <= today])
        if len(v) < 90:
            raise RuntimeError(f"only {len(v)} days of DVOL")
        parts.append(rank(v))
    return sum(parts) / 2


# ── the sale ──
def expiry(d: date) -> date:
    """The Friday 4 to 10 days out."""
    n = (4 - d.weekday()) % 7
    return d + timedelta(days=n if n >= 4 else n + 7)


def pick(strikes: list[float], vols: list[float], forward: float, years: float) -> dict[str, list[tuple[int, float, int, float]]]:
    """{structure: [(1 call or -1 put, strike, 1 bought or -1 sold, |delta|)]}: for every leg the listed strike nearest its delta.
    A structure in which two legs fall on one option is left out."""
    k, s = np.array(strikes), np.array(vols) * math.sqrt(years)
    cdf = np.vectorize(NormalDist().cdf)
    delta = {cp: cdf(cp * (np.log(forward / k) / s + s / 2)) for cp in (-1, 1)}
    out = {}
    for name, legs in LEGS.items():
        middle, got = None, []
        for cp, want, sign in legs:
            j = int(np.argmin(np.abs(delta[cp] - want)))
            if want == 0.5:
                j = middle = j if middle is None else middle
            got.append((cp, float(k[j]), sign, float(delta[cp][j])))
        if len({g[:2] for g in got}) == len(got):
            out[name] = got
    return out


def spread(delta: float, price: float) -> float:
    """The tested half-spread of one leg, in coin."""
    return min(5e-4 if delta > 0.28 else 4.5e-4 if delta > 0.15 else 2e-4, 0.5 * max(price, 1e-4))


def board(coin: str, day: date, now: float) -> tuple[float, float, dict[tuple[int, float], dict[str, Any]]]:
    """(index, forward, {(1 call or -1 put, strike): its row}) of one expiry in Deribit's list of all options."""
    rows = opt._api("get_book_summary_by_currency", currency=coin, kind="option")
    if not rows or now - max(r["creation_timestamp"] for r in rows) / 1000 > 600:
        raise RuntimeError(f"Deribit's {coin} options list is old or empty")
    got = {}
    for r in rows:
        name = r["instrument_name"].split("-")  # BTC-1JAN27-50000-P
        if len(name) == 4 and name[0] == coin and datetime.strptime(name[1], "%d%b%y").date() == day:
            got[1 if name[3] == "C" else -1, float(name[2])] = r
    if not got:
        raise RuntimeError(f"Deribit lists no {coin} options for {day}")
    return float(rows[0]["estimated_delivery_price"]), float(next(iter(got.values()))["underlying_price"]), got


def sell(L: dict[str, Any], coin: str, now: float) -> list[str]:
    """Sell today's three structures of one coin; returns what could not be sold and why."""
    today = datetime.fromtimestamp(now, UTC).date()
    day, notes = expiry(today), []
    end = datetime(day.year, day.month, day.day, 8, tzinfo=UTC).timestamp()
    index, forward, rows = board(coin, day, now)
    vols = {k: r["mark_iv"] / 100 for (_, k), r in rows.items() if r.get("mark_iv")}
    strikes = sorted(vols)
    if len(strikes) < 4:
        raise RuntimeError(f"Deribit lists only {len(strikes)} {coin} strikes for {day}")
    found = pick(strikes, [vols[k] for k in strikes], forward, (end - now) / DAY / 365)
    for name, shape in LEGS.items():
        legs = []
        for cp, k, sign, delta in found.get(name, []):
            r = rows.get((cp, k), {})
            mark, quote = r.get("mark_price"), r.get("bid_price" if sign < 0 else "ask_price")
            if not mark or not quote:
                break
            half = spread(delta, mark)
            fill = min(quote, mark - half) if sign < 0 else max(quote, mark + half)
            legs.append({"name": r["instrument_name"], "cp": cp, "strike": k, "sign": sign, "delta": round(delta, 4), "iv": r["mark_iv"], "mark": mark,
                         "bid": r.get("bid_price"), "ask": r.get("ask_price"), "fill": fill, "value": mark * index})
        if not legs or len(legs) < len(shape):
            notes.append(f"{coin} {name}: no quote for a leg" if name in found else f"{coin} {name}: two legs on one strike")
            continue
        qty = SHARE * L["equity"] / index
        fees = qty * index * sum(min(FEE, CAP * x["mark"]) for x in legs)
        credit = -qty * index * sum(x["sign"] * x["fill"] for x in legs)
        L["balance"] += credit - fees
        L["cost"] += fees + qty * index * sum(abs(x["fill"] - x["mark"]) for x in legs)
        L["lots"].append({"coin": coin, "kind": name, "opened": now, "expiry": end, "index": index, "forward": forward, "qty": qty, "credit": credit,
                          "fees": fees, "legs": legs})
    return notes


# ── the account ──
def worth(p: dict[str, Any]) -> float:
    """What an open sale is worth to the account now: minus the price of buying it back at the marks."""
    return p["qty"] * sum(x["sign"] * x["value"] for x in p["legs"])


def settle(L: dict[str, Any], now: float) -> None:
    """Pay out the sales that expired, at Deribit's delivery price."""
    today = datetime.fromtimestamp(now, UTC).date()
    price: dict[tuple[str, float], float] = {}
    for p in [p for p in L["lots"] if p["expiry"] <= now]:
        k = (p["coin"], p["expiry"])
        if k not in price:
            got = opt.delivery(p["coin"], datetime.fromtimestamp(p["expiry"], UTC).date(), today)
            if got is None:
                raise RuntimeError(f"Deribit has no {p['coin']} delivery price yet")
            price[k] = got
        inside = [max(x["cp"] * (price[k] - x["strike"]), 0.0) for x in p["legs"]]
        paid = -p["qty"] * sum(x["sign"] * i for x, i in zip(p["legs"], inside, strict=True))
        fee = p["qty"] * sum(min(DELIVERY * price[k], CAP * i) for i in inside)
        L["balance"] -= paid + fee
        L["cost"] += fee
        close(L, p, now, price[k], p["credit"] - p["fees"] - paid - fee, "expired")


def close(L: dict[str, Any], p: dict[str, Any], now: float, price: float, pnl: float, why: str) -> None:
    L["lots"].remove(p)
    L["coins"][p["coin"]] = L["coins"].get(p["coin"], 0.0) + pnl
    notional = p["qty"] * p["index"]
    L["trades"].append({"symbol": f"{p['coin']} {p['kind']}", "opened": p["opened"], "closed": now, "expiry": p["expiry"], "why": why, "size": round(notional, 2),
                        "strikes": [f"{'C' if x['cp'] > 0 else 'P'}{x['strike']:g}{'+' if x['sign'] > 0 else '-'}" for x in p["legs"]],
                        "entry": p["index"], "exit": price, "credit": round(p["credit"], 4), "pnl": round(pnl, 4), "ret_pct": round(100 * pnl / notional, 4)})


def mark(L: dict[str, Any], now: float) -> None:
    """The open sales at the marks of this moment. An option without a mark keeps its last value."""
    for coin in sorted({p["coin"] for p in L["lots"] if p["opened"] != now}):
        rows = opt._api("get_book_summary_by_currency", currency=coin, kind="option")
        value = {r["instrument_name"]: r["mark_price"] * r["estimated_delivery_price"] for r in rows if r.get("mark_price") is not None}
        for x in (x for p in L["lots"] if p["coin"] == coin for x in p["legs"]):
            x["value"] = value.get(x["name"], x["value"])


def watch(L: dict[str, Any], now: float) -> None:
    """Add the days since the last row to the record behind key 2."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    last = pd.Timestamp(max([*SEED, *L["rows"]]), tz="UTC")
    days = pd.date_range(last + pd.Timedelta(days=1), today - pd.Timedelta(days=1))
    if len(days):
        close_, qv, _ = fb.bars([s for s in fb.coins() if not s.endswith(NOT_COINS)], today, max(fb.DAYS, len(days) + 65), 0.99)
        L["rows"] |= measures(close_, qv, days)


def look(L: dict[str, Any], now: float) -> None:
    today = datetime.fromtimestamp(now, UTC).date()
    settle(L, now)
    mark(L, now)
    L["equity"] = L["balance"] + sum(map(worth, L["lots"]))
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        for p in list(L["lots"]):  # bought back at the marks, plus the tested half-spread and the fee
            cost = p["qty"] * p["index"] * sum(spread(x["delta"], x["value"] / p["index"]) + min(FEE, CAP * x["value"] / p["index"]) for x in p["legs"])
            back = worth(p)
            L["balance"] += back - cost
            L["cost"] += cost
            close(L, p, now, p["index"], p["credit"] - p["fees"] + back - cost, "stop rule")
    else:
        key2 = together(SEED | L["rows"], today - timedelta(days=1))
        check: dict[str, Any] = {"day": today.isoformat(), "at": now, "as_one": round(key2, 4), "sold": 0, "notes": []}
        for coin in COINS:
            check[coin] = round(key1 := dear(opt.dvol08(coin, now), today), 4)
            if min(key1, key2) < KEY:
                continue
            if now % DAY >= SHUT:
                check["notes"].append(f"{coin}: missed, after 16:00 UTC")
                continue
            before = len(L["lots"])
            check["notes"] += sell(L, coin, now)
            check["sold"] += len(L["lots"]) - before
        L["checks"] = [*L["checks"], check][-400:]
    L["equity"] = L["balance"] + sum(map(worth, L["lots"]))
    L["since"], L["last"] = L["since"] or now, now
    cr.record(L, now, sum(p["qty"] * p["index"] for p in L["lots"]), len(L["lots"]))


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one look a UTC day, from 12:00."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if L["killed"] or now < L["next_try"] or now % DAY < OPEN or bot.lid_closed():
            return
        if L["last"] and int(now // DAY) <= int(L["last"] // DAY):
            return
        for step in (watch, look):  # a failed options list must not throw away a minute of reading coins
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            try:
                step(new, now)
                new["error"], new["next_try"], L = None, 0.0, new
                bot._write(FILE, L)
            except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
                log.exception("as-one seller paper job failed")
                L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
                bot._write(FILE, L)
                break


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status with the open sales as positions, plus the closed ones and both keys by day. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    pos = [{"symbol": f"DERIBIT:{p['coin']} {datetime.fromtimestamp(p['expiry'], UTC):%Y-%m-%d} {p['kind']}", "side": "short", "qty": -p["qty"],
            "price": p["index"], "weight": round(-p["qty"] * p["index"] / L["equity"], 5), "credit": round(p["credit"], 2),
            "pnl": round(p["credit"] - p["fees"] + worth(p), 2), "strikes": [x["name"].split("-", 2)[2] for x in p["legs"]]} for p in L["lots"]]
    return fb.status(FILE, RULE, TESTED) | {"tier": "WIN", "venue": "crypto", "halt_pct": HALT, "positions": pos, "trades": L["trades"][-50:][::-1],
                                            "closed": len(L["trades"]), "checks": L["checks"][-30:][::-1]}
