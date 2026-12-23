"""Small-Coin Carry on paper: own the coin on one exchange, short its perp on another, and collect the funding (round 20, lab carry).

The rule is the reviewer's corrected rebuild, `scripts/research/round20/review_carry/cc.py` with feas=True, copied and not
changed (tests/test_small_coin_carry.py runs both on the same real days). Once a UTC day, just after 00:00:
- A pair is a coin on Binance, Bybit or Gate spot and the same coin's perp on Binance, Bybit or Hyperliquid. Over the last 30 days the
  perp traded more than $5m a day and the spot more than $0.5m (medians), and yesterday's two closes are within 3% of each other.
- Signal: the smaller of the 3-day and the N-day mean of the funding a day. Open where signal x HOLD days pays four fills and the
  13-week T-bill rate on the money tied up (the coin plus a third of it as margin). Best first, one pair a coin, SLOTS places.
- Leave when the signal falls under LEAVE x that T-bill cost. Swap the weakest pair for one that pays the trip and 2% more. Trim a pair
  that has grown 35%. Never more than the whole account at work: the lab's own engine passed 100% on many days, the review's main fault.
- All shorts on one exchange share one wallet: a day whose highs eat 90% of its margin closes the worst of them, 4% worse.
- Costs as tested: fee and slippage by exchange (`SPOT`, `PERP`), real funding; idle money earns the T-bill rate.
`config/round20/small_coin_carry.json` holds the version of each year, chosen on the years before it with the review's own table.

One look a UTC day, from 00:05, both legs at the middle price of that moment: a day the Mac slept through is traded late, never
back-filled (a day late made 15.9% a year against 16.0%). Where a leg no longer trades, both are closed at the prices of the look
before, as the review counts an announced delisting.
`gap` in a pair and in a trade: the first day its perp stood 5% over the coin, and what the pair had made by then. The review asks
for this log; the rule does not act on it. Its own 100,000 USDT account in `small_coin_carry.json`, under the crypto bot's lock;
nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import threading
import time
import urllib.parse
import urllib.request
from collections.abc import Iterable
from datetime import UTC, datetime
from statistics import median
from typing import Any

from lemma.data import binance_budget
from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import crash_net as cn
from lemma.forwardtest import flow_book as fb
from lemma.quant import rates
from lemma.screener.crypto import Binance, Bybit, bybit_wait

log = logging.getLogger(__name__)
RULE, FILE = "crypto-small-coin-carry", "small_coin_carry.json"
PICKS = json.loads((bot.ROOT / "config/round20/small_coin_carry.json").read_text(encoding="utf-8"))["picks"]
SPOT = {"binance": (10, 10), "bybit": (10, 20), "gate": (20, 35)}     # fee and slippage in bps, cheapest first
PERP = {"binance": 5.0, "bybit": 5.5, "hyperliquid": 4.5}             # fee in bps; slippage 2 on majors, 10 on the rest
MAJORS = {"BTC", "ETH", "BNB", "SOL", "XRP"}
MARGIN = 1 / 3
CAPITAL = 1 + MARGIN                 # money tied up for each dollar of the coin
PERP_QV, SPOT_QV, GAP = 5e6, 5e5, 0.03
QUIET = {"bybit": 2.5e5, "hyperliquid": 1e6}  # a perp under this in 24 hours is not read: in 2026 that hid 14 of 37,078 good coin-days
WINDOW, ENOUGH = 30, 20              # days of the volume median, and how many of them must exist
DAY = 86_400
HYPER_EVERY = 1.5                    # seconds between Hyperliquid requests: 1,200 weight a minute, a week of funding costs 28
_hyper_lock = threading.Lock()
AFTER, RETRY = 300, 900
HALT = 15.0                          # percent under the peak: the least a book gets (1.25 x the review's worst fall of 5.6% is 7); frozen 2026-12-23
TESTED = {"sharpe": 3.55, "year_pct": 15.95, "max_drawdown_pct": 5.55, "window": "2021-01 to 2026-12-20"}
# pairs: coin c, spot exchange s, perp exchange p, q coins; S and P the prices at the last look; u0 the money it was given
BLANK: dict[str, Any] = fb.BLANK | {"bill": None, "pairs": [], "trades": [], "funding": 0.0, "cost": 0.0}


def pick(now: float) -> dict[str, Any]:
    year = datetime.fromtimestamp(now, UTC).year
    return PICKS[str(max(int(y) for y in PICKS if int(y) <= year))]


# ── public data ──
def read(url: str, body: dict[str, Any] | None = None, **params: Any) -> Any:
    if url.startswith(Bybit.base):
        bybit_wait()
    full = f"{url}?{urllib.parse.urlencode(params)}" if params else url
    head = {"User-Agent": "paper-research-reader", "Content-Type": "application/json"}
    req = urllib.request.Request(full, headers=head, data=json.dumps(body).encode() if body else None)
    with binance_budget.urlopen(req, timeout=20) as r:
        return json.load(r)


def bybit(path: str, **params: Any) -> list[Any]:
    got = read(f"{Bybit.base}/v5/market/{path}", **params)
    if got["retCode"]:
        raise RuntimeError(f"Bybit {path}: {got['retMsg'][:80]}")
    return got["result"]["list"]


def hyper(kind: str, **more: Any) -> Any:
    with _hyper_lock:
        time.sleep(HYPER_EVERY)
    return read("https://api.hyperliquid.xyz/info", {"type": kind, **more})


def base(name: str) -> tuple[str, float]:
    """1000PEPE -> (PEPE, 1000), and Hyperliquid's kPEPE too."""
    if name[0] == "k" and name[1:].isupper():
        return name[1:], 1e3
    for head, m in (("1000000", 1e6), ("10000", 1e4), ("1000", 1e3), ("1M", 1e6)):
        if name.startswith(head) and len(name) > len(head):
            return name.removeprefix(head), m
    return name, 1.0


def mid(bid: Any, ask: Any) -> float:
    bid, ask = float(bid or 0), float(ask or 0)
    return (bid + ask) / 2 if 0 < bid <= ask else 0.0


def listed() -> tuple[set[str], set[str]]:
    """The coin perps that trade now on Binance and on Bybit."""
    return set(Binance().perps()), set(Bybit().perps())


def market(live: set[str], alive: set[str]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """(spot, perp): {exchange: {coin: {sym, m, price, day}}} of what trades now. price is for one coin, `m` coins make a contract,
    `day` is the dollars of the last 24 hours where the exchange's list gives them."""
    def table(rows: Iterable[tuple[str, str, float, float]], least: int, what: str) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for sym, name, price, day in rows:
            c, m = base(name)
            if price > 0 and c.isascii() and (c not in out or day > out[c]["day"]):  # two contracts of one coin: the traded one
                out[c] = {"sym": sym, "m": m, "price": price / m, "day": day}
        if len(out) < least:
            raise RuntimeError(f"{what} listed only {len(out)} coins")
        return out

    usdt = lambda rows: ((r["symbol"], r) for r in rows if r["symbol"].endswith("USDT"))
    qv = {r["symbol"]: float(r["quoteVolume"]) for r in read(f"{Binance.base}/fapi/v1/ticker/24hr")}
    book = read(f"{Binance.base}/fapi/v1/ticker/bookTicker")
    meta, context = hyper("metaAndAssetCtxs")
    perp = {
        "binance": table(((s, s[:-4], mid(r["bidPrice"], r["askPrice"]), qv.get(s, 0.0)) for s, r in usdt(book) if s in live), 200, "Binance"),
        "bybit": table(((s, s[:-4], mid(r["bid1Price"], r["ask1Price"]), float(r["turnover24h"] or 0))
                        for s, r in usdt(bybit("tickers", category="linear")) if s in alive), 200, "Bybit"),
        "hyperliquid": table(((u["name"], u["name"], float(x["midPx"] or 0), float(x["dayNtlVlm"]))
                              for u, x in zip(meta["universe"], context, strict=True) if not u.get("isDelisted")), 80, "Hyperliquid")}
    for coins in perp.values():
        names = set(coins)
        for c in [c for c in coins if not_a_coin(c, names)]:
            del coins[c]
    spot = {
        "binance": table(((s, s[:-4], mid(r["bidPrice"], r["askPrice"]), 0.0)
                          for s, r in usdt(read("https://data-api.binance.vision/api/v3/ticker/bookTicker"))), 200, "Binance spot"),
        "bybit": table(((s, s[:-4], mid(r["bid1Price"], r["ask1Price"]), float(r["turnover24h"] or 0))
                        for s, r in usdt(bybit("tickers", category="spot"))), 200, "Bybit spot"),
        "gate": table(((r["currency_pair"], r["currency_pair"][:-5], mid(r["highest_bid"], r["lowest_ask"]), float(r["quote_volume"] or 0))
                       for r in read("https://api.gateio.ws/api/v4/spot/tickers") if r["currency_pair"].endswith("_USDT")), 800, "Gate")}
    return spot, perp


def perp_days(p: str, sym: str, start: int) -> dict[int, tuple[float, float, float]]:
    """{UTC day: (high, close, dollars traded)} of one contract from day `start` on."""
    ms, n = start * DAY * 1000, int(time.time() // DAY) - start + 2
    if p == "binance":
        rows = [(r[0], r[2], r[4], float(r[7])) for r in read(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1d", startTime=ms, limit=min(n, 99))]
    elif p == "bybit":
        rows = [(r[0], r[2], r[4], float(r[6])) for r in bybit("kline", category="linear", symbol=sym, interval="D", limit=min(n, 1000))]
    else:
        got = hyper("candleSnapshot", req={"coin": sym, "interval": "1d", "startTime": ms, "endTime": int(time.time() * 1000)})
        rows = [(r["t"], r["h"], r["c"], float(r["v"]) * float(r["c"])) for r in got]
    return {d: (float(h), float(c), q) for t, h, c, q in rows if (d := int(t) // (DAY * 1000)) >= start}


def spot_days(s: str, sym: str, start: int) -> dict[int, tuple[float, float]]:
    """{UTC day: (close, dollars traded)} of one spot market from day `start` on."""
    n = int(time.time() // DAY) - start + 2
    if s == "binance":
        got = read("https://data-api.binance.vision/api/v3/klines", symbol=sym, interval="1d", startTime=start * DAY * 1000, limit=n)
        rows = [(int(r[0]) // 1000, r[4], r[7]) for r in got]
    elif s == "bybit":
        rows = [(int(r[0]) // 1000, r[4], r[6]) for r in bybit("kline", category="spot", symbol=sym, interval="D", limit=n)]
    else:
        rows = [(int(r[0]), r[2], r[1]) for r in read("https://api.gateio.ws/api/v4/spot/candlesticks", currency_pair=sym, interval="1d", limit=n)]
    return {t // DAY: (float(c), float(q)) for t, c, q in rows if t // DAY >= start}


def stamps(p: str, syms: list[str], since: float, now: float) -> dict[str, list[tuple[int, float]]]:
    """{contract: [(second, funding rate)]} after `since`. A contract that pays none has an empty list."""
    def pages(sym: str) -> list[tuple[int, float]]:
        out: dict[int, float] = {}
        first, end = int(since * 1000), int(now * 1000)
        while True:  # Bybit goes back from the end, Hyperliquid forward from the start
            if p == "bybit":
                rows = [(int(r["fundingRateTimestamp"]), r["fundingRate"])
                        for r in bybit("funding/history", category="linear", symbol=sym, startTime=first, endTime=end, limit=200)]
                full, end = len(rows) == 200, min((t for t, _ in rows), default=0) - 1
            else:
                rows = [(int(r["time"]), r["fundingRate"]) for r in hyper("fundingHistory", coin=sym, startTime=first)]
                full, first = len(rows) == 500, max((t for t, _ in rows), default=0) + 1
            out |= {round(t / 60_000) * 60: float(r) for t, r in rows}
            if not full:
                return sorted(out.items())

    if p == "binance":  # the whole market in pages: one request a coin would near the limit the other books share
        got = fb.paid(syms, since, now)
        return {s: [(round(r["fundingTime"] / 60_000) * 60, float(r["fundingRate"])) for r in got[s]] for s in syms}
    return cn.every(pages, syms, f"{p} funding")


def bill(now: float) -> float:
    """The newest published 13-week T-bill rate, a day, as a share. `rates.fetch` refuses one older than ten days."""
    d = rates.fetch(("bill-rates", "daily_treasury_bill_rates"), years=2, today=datetime.fromtimestamp(now, UTC).date())
    return float(d["13 WEEKS COUPON EQUIVALENT"].dropna().iloc[-1]) / 100 / 365


# ── the rule ──
def trip(s: str, p: str, c: str) -> float:
    """Fees and slippage of opening or closing both legs, as a share of the coin's value."""
    fee, slip = SPOT[s]
    big = c in MAJORS
    return (fee + (2 if big and s == "binance" else slip) + PERP[p] + (2 if big else 10)) / 1e4


def signal(rows: list[tuple[int, float]], today: int, n: int) -> float | None:
    """The smaller of the 3-day and the n-day mean of the funding a day. The 00:00 stamp belongs to the day that just ended."""
    days: dict[int, float] = {}
    for t, r in rows:
        days[(t - 60) // DAY] = days.get((t - 60) // DAY, 0.0) + r
    last = [days.get(d) for d in range(today - n, today)]
    return None if None in last else min(sum(last[-3:]) / 3, sum(last) / n)


def edge(sig: float, s: str, p: str, c: str, hold: int, rate: float) -> float:
    return sig * hold - 2 * trip(s, p, c) - rate * hold * CAPITAL


def liquid(dollars: Iterable[float], least: float) -> bool:
    q = list(dollars)
    return len(q) >= ENOUGH and median(q) > least


def find(spot: dict[str, Any], perp: dict[str, Any], held: list[dict[str, Any]], rule: dict[str, Any], rate: float, now: float,
         since: float) -> dict[str, Any]:
    """What the day needs, by (perp exchange, coin): `sig` of every perp read, `rows` of funding and `high` since the last look of the held
    ones; and `best`: [(edge, coin, spot exchange, perp exchange, signal)], one a coin that pays, best first. Only what can matter is
    read: funding first, then the bars of the perps whose funding could pay, then spot from the cheapest exchange on."""
    today, hold = int(now // DAY), rule["hold"]
    mine = {(h["p"], h["c"]): h for h in held}
    sig, rows, high, pays = {}, {}, {}, {}
    for p, coins in perp.items():
        want = [c for c, x in coins.items() if (p, c) in mine or (x["day"] >= QUIET.get(p, 0) and any(c in v for v in spot.values()))]
        start = min([(today - rule["n"]) * DAY, *(h["paid"] for (q, _), h in mine.items() if q == p)]) + 60
        got = stamps(p, [coins[c]["sym"] for c in want], start, now)
        if want and sum(bool(r) and r[-1][0] >= today * DAY for r in got.values()) < 0.9 * len(want):
            raise RuntimeError(f"{p}: the 00:00 funding is not posted yet")
        for c in want:
            r = got[coins[c]["sym"]]
            z = sig[p, c] = signal(r, today, rule["n"])
            if (p, c) in mine:
                rows[p, c] = r
            if z is not None and any(c in spot[s] and edge(z, s, p, c, hold, rate) > 0 for s in SPOT):
                pays[p, c] = z

    def bars(k: tuple[str, str]) -> dict[int, tuple[float, float, float]]:
        x, first = perp[k[0]][k[1]], today - WINDOW
        got = perp_days(k[0], x["sym"], min(first, int(since // DAY)) if k in mine else first)
        return {d: (h / x["m"], c / x["m"], q) for d, (h, c, q) in got.items() if d < today}

    day = cn.every(bars, sorted({*pays, *(k for k in mine if k[1] in perp[k[0]])}), "perp bars")
    if day and sum(today - 1 in r for r in day.values()) < 0.9 * len(day):
        raise RuntimeError("yesterday's bars have not arrived")
    for k in mine:
        high[k] = max((h for d, (h, _, _) in day.get(k, {}).items() if d >= int(since // DAY)), default=0.0)
    left = {k: z for k, z in pays.items() if today - 1 in day[k]
            and liquid((q for d, (_, _, q) in day[k].items() if d >= today - WINDOW), PERP_QV)}
    best: dict[str, tuple[float, str, str, str, float]] = {}
    for s in SPOT:  # the cheapest exchange that will do is the best one for a perp, so the others are not asked
        ask = {k: e for k, z in left.items() if k[1] in spot[s] and (e := edge(z, s, k[0], k[1], hold, rate)) > 0}
        got = cn.every(lambda c, s=s: spot_days(s, spot[s][c]["sym"], today - WINDOW), sorted({c for _, c in ask}), f"{s} spot bars")
        for (p, c), e in ask.items():
            r = {d: x for d, x in got[c].items() if d < today}
            if today - 1 in r and liquid((q for _, q in r.values()), SPOT_QV) and \
                    abs(day[p, c][today - 1][1] / (r[today - 1][0] / spot[s][c]["m"]) - 1) < GAP:
                new = (e, c, s, p, left.pop((p, c)))
                best[c] = max(best.get(c, new), new, key=lambda x: x[0])
    return {"sig": sig, "rows": rows, "high": high, "best": sorted(best.values(), key=lambda x: -x[0])}


# ── the account ──
def tied(h: dict[str, Any]) -> float:
    return h["q"] * (h["S"] + h["P"] * MARGIN)


def finish(L: dict[str, Any], h: dict[str, Any], now: float, why: str) -> float:
    """Take a pair out of the book; returns the cost of selling the coin and buying back the perp."""
    x = trip(h["s"], h["p"], h["c"]) * h["q"] * h["S"]
    h["pnl"] -= x
    L["pairs"].remove(h)
    L["coins"][h["c"]] = L["coins"].get(h["c"], 0.0) + h["pnl"]
    L["trades"].append({"symbol": h["c"], "spot": h["s"], "perp": h["p"], "opened": h["opened"], "closed": now, "why": why, "size": round(h["n0"], 2),
                        "entry": h["S0"], "entry_perp": h["P0"], "exit": h["S"], "exit_perp": h["P"], "funding": round(h["fund"], 4),
                        "pnl": round(h["pnl"], 4), "ret_pct": round(100 * h["pnl"] / h["n0"], 4), "gap": h["gap"]})
    return x


def settle(L: dict[str, Any], spot: dict[str, Any], perp: dict[str, Any], F: dict[str, Any], now: float) -> None:
    """From the last look to this one: interest on the idle money, the prices and the funding of every pair, margin calls, dead legs."""
    pnl = max(L["equity"] - sum(map(tied, L["pairs"])), 0.0) * L["bill"] * (now - L["last"]) / DAY
    forced = set()
    for p in PERP:
        mine = [h for h in L["pairs"] if h["p"] == p]
        loss = {id(h): h["q"] * (max(F["high"].get((p, h["c"]), 0.0), h["P"]) - h["P"]) for h in mine}
        total, margin = sum(loss.values()), sum(h["q"] * h["P"] * MARGIN for h in mine)
        for h in sorted(mine, key=lambda h: -loss[id(h)]):
            if total <= 0.9 * margin:
                break
            forced.add(id(h))
            total, margin = total - loss[id(h)], margin - h["q"] * h["P"] * MARGIN
    for h in list(L["pairs"]):
        a, b = spot[h["s"]].get(h["c"]), perp[h["p"]].get(h["c"])
        S, P = (a["price"], b["price"]) if a and b else (h["S"], h["P"])
        new = [(t, r) for t, r in F["rows"].get((h["p"], h["c"]), []) if h["paid"] < t <= now] if a and b else []
        f = h["q"] * h["P"] * sum(r for _, r in new)
        got = h["q"] * ((S - h["S"]) - (P - h["P"])) + f
        if id(h) in forced:
            got = min(got, 0.0) - 0.04 * h["q"] * h["P"]
        h["S"], h["P"], h["paid"], h["fund"], h["pnl"] = S, P, new[-1][0] if new else h["paid"], h["fund"] + f, h["pnl"] + got
        pnl, L["funding"] = pnl + got, L["funding"] + f
        if P / S - 1 > 0.05 and not h["gap"]:
            h["gap"] = {"t": now, "gap_pct": round(100 * (P / S - 1), 2), "pnl": round(h["pnl"], 4)}
        if id(h) in forced or not (a and b):
            x = finish(L, h, now, "margin call" if id(h) in forced else "a leg stopped trading")
            pnl, L["cost"] = pnl - x, L["cost"] + x
    L["equity"] += pnl


def trade(L: dict[str, Any], spot: dict[str, Any], perp: dict[str, Any], F: dict[str, Any], rule: dict[str, Any], rate: float, now: float) -> None:
    """Leave, trim, keep the total under the account, open, swap: in the order of the reviewer's engine."""
    pairs, eq, fee = L["pairs"], L["equity"], 0.0
    z = lambda h: F["sig"].get((h["p"], h["c"]))
    for h in list(pairs):
        if z(h) is not None and z(h) < rule["leave"] * rate * CAPITAL:
            fee += finish(L, h, now, "the funding faded")
    slot = eq / rule["slots"]

    def cut(h: dict[str, Any], share: float) -> float:
        x = trip(h["s"], h["p"], h["c"]) * h["q"] * (1 - share) * h["S"]
        h["pnl"] -= x
        h["q"] *= share
        return x

    for h in pairs:
        if tied(h) > 1.35 * h["u0"] and tied(h) > slot:
            aim = max(slot, h["u0"])
            fee += cut(h, aim / tied(h))
            h["u0"] = aim
    used = sum(map(tied, pairs))
    if used > eq - fee:
        k = (eq - fee) / used
        for h in pairs:
            fee += cut(h, k)
            h["u0"] = min(h["u0"], tied(h))
        used *= k

    def buy(e: tuple[float, str, str, str, float], size: float) -> float:
        _, c, s, p, _ = e
        S, P = spot[s][c]["price"], perp[p][c]["price"]
        q = size / (S + P * MARGIN)
        x = trip(s, p, c) * q * S
        pairs.append({"c": c, "s": s, "p": p, "q": q, "S": S, "P": P, "S0": S, "P0": P, "u0": size, "n0": q * S, "opened": now, "paid": now,
                      "pnl": -x, "fund": 0.0, "gap": None})
        return x

    most = lambda c: 3 if c in MAJORS else 1
    count = lambda c: sum(h["c"] == c for h in pairs)
    line = [e for e in F["best"] for _ in range(most(e[1]) - count(e[1]))]
    for e in line:
        if eq - fee - used < 0.5 * slot:
            break
        size = min(slot, eq - fee - used)
        fee += buy(e, size)
        used += size
    if rule["swap"] and used > 0.85 * eq:
        for e in line:
            _, c, s, p, new = e
            if count(c) >= most(c) or not pairs:
                continue
            worst = min(pairs, key=lambda h: z(h) or 0.0)
            if (new - (z(worst) or 0.0)) * rule["hold"] - 2 * trip(s, p, c) < 0.02:
                break
            size = min(tied(worst), slot)
            fee += finish(L, worst, now, "swapped for a better one")
            fee += buy(e, size)
    L["equity"], L["cost"] = eq - fee, L["cost"] + fee


def look(L: dict[str, Any], now: float) -> None:
    rule, rate = pick(now), bill(now)
    names = listed()
    spot, perp = market(*names)
    F = find(spot, perp, L["pairs"], rule, rate, now, L["last"] or now)
    spot, perp = market(*names)  # both legs at the prices of one moment, after the slow reading
    F["best"] = [e for e in F["best"] if e[1] in spot[e[2]] and e[1] in perp[e[3]]]
    apply(L, spot, perp, F, rule, rate, now)


def apply(L: dict[str, Any], spot: dict[str, Any], perp: dict[str, Any], F: dict[str, Any], rule: dict[str, Any], rate: float, now: float) -> None:
    if L["last"]:
        settle(L, spot, perp, F, now)
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"], fee = now, sum(finish(L, h, now, "stop rule") for h in list(L["pairs"]))
        L["equity"], L["cost"] = L["equity"] - fee, L["cost"] + fee
    else:
        trade(L, spot, perp, F, rule, rate, now)
    L["since"], L["last"], L["bill"] = L["since"] or now, now, rate
    L["positions"] = {f"{h['c']} {n}": {"qty": h["q"], "price": h["S"], "weight": round(h["q"] * h["S"] / L["equity"], 5)}
                      for n, h in enumerate(L["pairs"])}
    cr.record(L, now, sum(h["q"] * h["P"] for h in L["pairs"]), len(L["pairs"]))


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: at most one look a UTC day. It reads for one to two minutes."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        if L["killed"] or now < L["next_try"] or now % DAY < AFTER or bot.lid_closed():
            return
        if L["last"] and int(now // DAY) <= int(L["last"] // DAY):
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            look(new, now)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("small coin carry paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status with both legs of every pair as positions, plus the closed pairs. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    legs = []
    for h in sorted(L["pairs"], key=lambda h: -h["q"] * h["S"]):
        for venue, tail, side, price in ((h["s"], "USDT", 1, h["S"]), (h["p"], "USDT.P", -1, h["P"])):
            legs.append({"symbol": f"{venue.upper()}:{h['c']}{tail}", "side": "long" if side > 0 else "short", "qty": side * h["q"], "price": price,
                         "weight": round(side * h["q"] * price / L["equity"], 5)})
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "WIN", "venue": "crypto", "halt_pct": HALT, "positions": legs, "used_pct": round(100 * sum(map(tied, L["pairs"])) / L["equity"], 2),
        "pairs": [{"coin": h["c"], "spot": h["s"], "perp": h["p"], "opened": h["opened"], "funding": round(h["fund"], 2), "pnl": round(h["pnl"], 2),
                   "gap": h["gap"]} for h in L["pairs"]],
        "trades": L["trades"][-50:][::-1], "closed": len(L["trades"])}
