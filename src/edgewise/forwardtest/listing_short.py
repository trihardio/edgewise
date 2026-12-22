"""Listing Short 2 on paper: short new coin perps in their first weeks, hedged with older coins (round 19, lab "shorts").

The rule is the reviewer's rebuild, `scripts/research/round19/review_shorts/` (eng.py, sim.c), copied and not changed
(tests/test_listing_short.py plays its trades again on the same bars):
- Coins: USDT coin perps on Binance, and on Bybit when Binance does not list the coin or listed it 2+ days later.
- Signal on closed UTC days: young (days of life in `PICKS`), yesterday closed down, the 5-day mean close sits in the
  lower half of the day's range, 14-day median volume above $0.3m. Stop distance d is 5% to 60%.
- Short near 00:00 UTC for min(1% / d, 10%) of equity, one short a coin, at most 100% short. Resting stop and targets;
  what is left goes at market on day 60. `config/round19/listing_short.json` holds the stop and targets of each year.
- Hedge: long the same dollars, half BTC, half the 60 most traded Binance coins older than 180 days, reset once a day.
- Costs: taker 0.05% (Bybit 0.055%) plus 10 bps of slippage a side, 100 bps on memecoins; real funding on both legs.

The stop and targets would rest at the exchange, so each look plays the 1-minute candles since the last one: a stop
touched while the Mac slept is booked at its own minute, and a candle that touches stop and target is a stop. Everything
that needs the Mac (entries, day 60, the hedge) happens at the price of the moment it is awake. Entries are allowed up to
6 hours late (reviewed: +26.3% a year against +33.1%); each one records how late it was, and later than that is a missed day.
Its own 100,000 USDT account in `listing_short.json`, under the crypto bot's lock; nothing reaches an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd

from edgewise.data import binance_budget
from edgewise.data.crypto_universe import not_a_coin
from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.screener.crypto import ALIASES, Binance, Bybit, _get, coin

log = logging.getLogger(__name__)
RULE, FILE = "crypto-listing-short-2", "listing_short.json"
PICKS = json.loads((bot.ROOT / "config/round19/listing_short.json").read_text(encoding="utf-8"))
RISK, CAP, GROSS, MAX_DAYS = 0.01, 0.10, 1.0, 60
MIN_QV, OLD, BASKET = 3e5, 180, 60
FEE, SLIP, SLIP_MEME = {"binance": 5e-4, "bybit": 5.5e-4}, 1e-3, 1e-2
HALT = 44.0          # percent under the peak: 1.25 x the reviewer's worst fall of 35.4%; it then stops for good
LATE = 6.0           # hours after 00:00 UTC an entry may still be made
LOOK = 300           # seconds between looks at the open shorts
LAG = 120            # seconds a candle and a funding stamp get to be posted
DAY_MS = 86_400_000
TESTED = {"sharpe": 1.34, "year_pct": 33.1, "max_drawdown_pct": 35.4, "window": "2022-01 to 2026-11"}
# positions, coins, last, days, killed, next_try mean what they mean in flow_book: `positions` is the hedge
BLANK: dict[str, Any] = fb.BLANK | {"shorts": [], "trades": [], "out": {}, "next_look": 0.0, "funding": 0.0, "cost": 0.0}


# ── the rule ──
def pick(now: float) -> dict[str, Any]:
    year = datetime.fromtimestamp(now, UTC).year
    return PICKS[str(max(int(y) for y in PICKS if y.isdigit() and int(y) <= year))]


def signal(rows: list[tuple[float, ...]], today: int, rule: dict[str, Any]) -> float | None:
    """Stop distance when the coin is a short today, else None. rows: (epoch day, open, high, low, close, quote volume),
    oldest first; today's unfinished row is not used."""
    first = next((i for i, r in enumerate(rows) if r[5] > 0), len(rows))
    a = np.array([r for r in rows[first:] if r[0] < today], dtype=float)
    if len(a) < 2 or not rule["ages"][0] <= today - a[0, 0] <= rule["ages"][1]:
        return None
    hi, lo, cl, qv = a[:, 2], a[:, 3], a[:, 4], a[:, 5]
    span = hi - lo
    place = np.divide(cl - lo, span, out=np.full(len(a), 0.5), where=span > 0)
    if not (cl[-1] < cl[-2] and place[-5:].mean() < 0.5 and np.median(qv[-14:]) > MIN_QV):
        return None
    if rule["vol_mult"] is None:
        return float(min(max(hi[-5:].max() - cl[-1], 0.05 * cl[-1]) / cl[-1], 0.60))
    vol = math.sqrt(np.mean((np.log(hi[-14:] / lo[-14:]) / 1.665) ** 2))
    return float(np.clip(rule["vol_mult"] * vol, 0.05, 0.60))


def play(p: dict[str, Any], bars: list[tuple[float, ...]], fund: dict[int, float]) -> int | None:
    """Move one short through closed candles (minute, open, high, low, close). Returns the minute it closed, or None."""
    e, d = p["entry"], p["d"]
    for m, o, h, low, _ in bars:
        paid = fund.get(m, 0.0) * p["size"] * p["left"] * o / e  # a short receives a positive rate
        p["real"] += paid
        p["funding"] += paid
        if h >= p["stop"]:
            cover(p, max(o, p["stop"]), p["left"], m * 60, "break-even" if p["hit"] else "stop")
            return m
        if p["part"] and not p["hit"] and low <= e * (1 - p["first"] * d):
            cover(p, min(o, e * (1 - p["first"] * d)), p["part"], m * 60, "first target")
            p["hit"], p["stop"] = True, e  # the stop is at the entry from the next candle on
        if low <= e * (1 - p["last"] * d):
            cover(p, min(o, e * (1 - p["last"] * d)), p["left"], m * 60, "target")
            return m
    return None


def cover(p: dict[str, Any], price: float, share: float, at: float, why: str) -> None:
    """Buy back `share` of the original short."""
    cost = p["size"] * share * p["side"] * price / p["entry"]
    p["real"] += p["size"] * share * (1 - price / p["entry"]) - cost
    p["cost"] += cost
    p["left"] -= share
    p["price"] = price
    p["fills"].append({"t": at, "price": price, "share": share, "why": why})


# ── public data ──
def listed() -> tuple[dict[str, dict[str, int]], dict[str, int]]:
    """({venue: {symbol trading now: launch ms}}, {coin: first Binance launch ms, whatever its state today})."""
    raw = {"binance": {s["symbol"]: int(s["onboardDate"]) for s in _get(f"{Binance.base}/fapi/v1/exchangeInfo")["symbols"]
                       if s.get("quoteAsset") == "USDT" and s.get("contractType") == "PERPETUAL"}, "bybit": {}}
    cursor = ""
    while True:
        page = _get(f"{Bybit.base}/v5/market/instruments-info", category="linear", limit=1000, cursor=cursor)["result"]
        raw["bybit"] |= {i["symbol"]: int(i["launchTime"]) for i in page["list"]}
        cursor = page.get("nextPageCursor") or ""
        if not cursor or not page["list"]:
            break
    live = {}
    for venue, api in (("binance", Binance()), ("bybit", Bybit())):
        syms = api.perps()
        bases = {s[:-4] for s in syms}
        live[venue] = {s: raw[venue][s] for s in syms if s in raw[venue] and not not_a_coin(s[:-4], bases)}
        if len(live[venue]) < 100:
            raise RuntimeError(f"{venue} listed only {len(live[venue])} coins")
    first: dict[str, int] = {}
    for s, ms in raw["binance"].items():
        first[coin(s)[0]] = min(ms, first.get(coin(s)[0], ms))
    return live, first


def name(venue: str, sym: str) -> str:
    c = coin(sym)[0]
    return ALIASES.get(c, c) if venue == "bybit" else c


def daily(venue: str, sym: str) -> list[tuple[float, ...]]:
    if venue == "binance":
        rows, q = fb._klines(sym), 7
    else:
        rows, q = _get(f"{Bybit.base}/v5/market/kline", category="linear", symbol=sym, interval="D",
                       limit=fb.DAYS)["result"]["list"][::-1], 6
    return [(int(r[0]) // DAY_MS, *(float(r[i]) for i in (1, 2, 3, 4, q))) for r in rows]


def candidates(now: float, live: dict[str, dict[str, int]], first: dict[str, int]) -> list[tuple[str, str, float]]:
    """Today's signals: (venue, symbol, stop distance), Binance before Bybit."""
    today, rule = int(now // 86_400), pick(now)
    young = [(v, s) for v in live for s, ms in sorted(live[v].items())
             if rule["ages"][0] <= today - ms // DAY_MS <= rule["ages"][1] + 15  # a launch can come before the first trade
             and (v == "binance" or first.get(name(v, s), 9e15) - ms >= 2 * DAY_MS)]
    got = fb._many(lambda k: daily(*k), young)
    out = []
    for k in young:
        rows = got.get(k)
        if not rows or rows[-1][0] < today - 1:
            raise RuntimeError(f"{k[1]}: yesterday's candle is missing on {k[0]}")
        if d := signal(rows, today, rule):
            out.append((*k, d))
    return out


def basket(now: float, live: dict[str, int]) -> list[str]:
    """The 60 most traded Binance coins (30-day mean volume) older than 180 days, without BTC and ETH."""
    today = int(now // 86_400)
    old = [s for s, ms in live.items() if today - ms // DAY_MS > OLD and coin(s)[0] not in ("BTC", "ETH")]

    def volume(s: str) -> float:
        with binance_budget.bulk():  # waits for room: the other daily books read at the same minute
            rows = fb._klines(s, 31)
        q = [float(r[7]) for r in rows if today - 30 <= int(r[0]) // DAY_MS < today]
        return sum(q) / len(q) if len(q) >= 20 else 0.0

    got = fb._many(volume, old)
    if len(got) < fb.MIN_COINS * len(old) or len(got) < BASKET:
        raise RuntimeError(f"hedge basket: only {len(got)} of {len(old)} coins answered")
    return sorted(got, key=lambda s: -got[s])[:BASKET]


def minutes(venue: str, sym: str, start: int, end: int) -> list[tuple[float, ...]]:
    """Closed 1-minute candles from minute `start` up to, not including, `end`."""
    out = []
    for a in range(start, end, 1000):
        b = min(a + 1000, end)
        if venue == "binance":
            rows = _get(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1m", startTime=a * 60_000,
                        endTime=b * 60_000 - 1, limit=b - a)
        else:
            rows = _get(f"{Bybit.base}/v5/market/kline", category="linear", symbol=sym, interval="1", start=a * 60_000,
                        end=b * 60_000 - 1, limit=b - a)["result"]["list"][::-1]
        out += [(int(r[0]) // 60_000, *(float(x) for x in r[1:5])) for r in rows if a <= int(r[0]) // 60_000 < b]
    return out


def funding(venue: str, sym: str, start_ms: int, end_ms: int) -> list[tuple[int, float]]:
    if venue == "binance":
        return [(int(r["fundingTime"]), float(r["fundingRate"])) for r in fb._funding(sym, start_ms)]
    out = []
    for a in range(start_ms, end_ms, 8 * DAY_MS):  # 200 stamps a page, up to 24 a day
        out += [(int(r["fundingRateTimestamp"]), float(r["fundingRate"])) for r in _get(
            f"{Bybit.base}/v5/market/funding/history", category="linear", symbol=sym, startTime=a,
            endTime=min(a + 8 * DAY_MS, end_ms) - 1, limit=200)["result"]["list"]]
    return sorted(out)


def prices() -> dict[str, dict[str, float]]:
    return {"binance": fb.prices(), "bybit": {s: t["last"] for s, t in Bybit().tickers().items() if t["last"]}}


def _gecko(path: str, **params: Any) -> Any:
    url = f"https://api.coingecko.com/api/v3/coins/{path}"
    try:
        return _get(url, **params)
    except Exception:  # noqa: BLE001 - its free limit is 5 calls a minute
        time.sleep(61)
        return _get(url, **params)


def memes(syms: list[str]) -> dict[str, bool]:
    """Is the largest coin of each ticker in CoinGecko's meme category? A ticker that could not be read is left out."""
    out: dict[str, bool] = {}
    try:
        base = {s: coin(s)[0].lower() for s in syms}
        found = _gecko("markets", vs_currency="usd", symbols=",".join(sorted(set(base.values()))), include_tokens="top")
        for s in syms:
            same = [x for x in found if x["symbol"].lower() == base[s]]
            if not same:  # not among its coins: an ordinary coin, as in the research
                out[s] = False
                continue
            info = _gecko(max(same, key=lambda x: x.get("market_cap") or 0)["id"], localization="false", tickers="false",
                          market_data="false", community_data="false", developer_data="false")
            out[s] = "Meme" in info["categories"]
    except Exception as e:  # noqa: BLE001 - only the cost depends on it
        log.warning("listing short: CoinGecko not read (%s)", type(e).__name__)
    return out


# ── the account ──
def mark(L: dict[str, Any], p: dict[str, Any], price: float) -> None:
    """Value a short at `price` and move the change into the account."""
    p["price"] = price
    pnl = p["real"] + p["size"] * p["left"] * (1 - price / p["entry"])
    L["equity"] += pnl - p["pnl"]
    L["coins"][p["sym"]] = L["coins"].get(p["sym"], 0.0) + pnl - p["pnl"]
    p["pnl"] = pnl


def finish(L: dict[str, Any], p: dict[str, Any], minute: int) -> None:
    L["shorts"].remove(p)
    L["out"][p["coin"]] = minute // 1440
    L["trades"].append({"symbol": f"{p['venue'].upper()}:{p['sym']}.P", "opened": p["opened"], "closed": minute * 60,
                        "late_h": p["late_h"], "entry": p["entry"], "stop_pct": round(100 * p["d"], 2), "fills": p["fills"],
                        "pnl": round(p["pnl"], 2), "r": round(p["pnl"] / p["size"] / p["d"], 3), "meme": p["meme"],
                        "funding": round(p["funding"], 2), "cost": round(p["cost"], 2)})


def look(L: dict[str, Any], now: float) -> list[str]:
    """Play every open short up to two minutes ago. Returns the coins whose candles did not arrive; they are asked for
    from the same minute next time, so nothing is skipped."""
    end = int((now - LAG) // 60)

    def read(i: int) -> tuple[list[tuple[float, ...]], list[tuple[int, float]]]:
        p = L["shorts"][i]
        hour = end // 60 > (p["seen"] - 1) // 60  # funding is only ever stamped on the hour
        return (minutes(p["venue"], p["sym"], p["seen"], end),
                funding(p["venue"], p["sym"], p["paid"] + 1, end * 60_000) if hour else [])

    got, late = fb._many(read, list(range(len(L["shorts"])))), []
    for i, p in enumerate(list(L["shorts"])):
        bars, stamps = got.get(i, ([], []))
        if i not in got or (bars[-1][0] if bars else p["seen"] - 1) < end - 5:
            late.append(p["sym"])
        if not bars:
            continue
        fund: dict[int, float] = {}
        for ms, rate in stamps:
            if p["paid"] < ms and ms // 60_000 <= bars[-1][0]:
                at = max(ms // 60_000, bars[0][0])  # one that was posted late is booked now
                fund[at] = fund.get(at, 0.0) + rate
                p["paid"] = ms
        before = p["funding"], p["cost"]
        closed = play(p, bars, fund)
        p["seen"] = bars[-1][0] + 1
        L["funding"] += p["funding"] - before[0]
        L["cost"] += p["cost"] - before[1]
        mark(L, p, bars[-1][4] if closed is None else p["price"])
        if closed is not None:
            finish(L, p, closed)
    L["next_look"] = now + LOOK
    return late


def close_now(L: dict[str, Any], p: dict[str, Any], px: dict[str, dict[str, float]], now: float, why: str) -> None:
    before = p["cost"]
    cover(p, px[p["venue"]].get(p["sym"], p["price"]), p["left"], now, why)
    L["cost"] += p["cost"] - before
    mark(L, p, p["price"])
    finish(L, p, int(now // 60))


def value(L: dict[str, Any]) -> float:
    return sum(p["size"] * p["left"] * p["price"] / p["entry"] for p in L["shorts"])


def enter(L: dict[str, Any], found: list[tuple[str, str, float]], px: dict[str, dict[str, float]], now: float) -> int:
    """Open today's shorts at the price of now, scaled down together when they do not all fit under 100% short."""
    today, busy, new = int(now // 86_400), {p["coin"] for p in L["shorts"]}, []
    for venue, sym, d in found:
        c = name(venue, sym)
        if c in busy or L["out"].get(c, -1) >= today or sym not in px[venue]:
            continue
        busy.add(c)
        new.append((venue, sym, c, d, min(RISK / d, CAP) * L["equity"]))
    room = max(GROSS * L["equity"] - value(L), 0.0)
    scale = min(1.0, room / sum(n[4] for n in new)) if new else 0.0
    if not scale:
        return 0
    rule, known = pick(now), memes([n[1] for n in new])
    for venue, sym, c, d, size in new:
        is_meme = known.get(sym)  # None, not known: it pays the dearer cost
        side, size, e = FEE[venue] + (SLIP if is_meme is False else SLIP_MEME), size * scale, px[venue][sym]
        p = {"venue": venue, "sym": sym, "coin": c, "meme": is_meme, "side": side, "opened": now, "day": today,
             "late_h": round(now % 86_400 / 3600, 2), "entry": e, "d": d, "stop": e * (1 + d), "size": size, "left": 1.0,
             "hit": False, **{k: rule[k] for k in ("first", "part", "last")}, "real": -size * side, "pnl": 0.0,
             "funding": 0.0, "cost": size * side, "seen": math.ceil(now / 60), "paid": int(now * 1000), "price": e, "fills": []}
        L["shorts"].append(p)
        L["cost"] += size * side
        mark(L, p, e)
    return len(new)


def day(L: dict[str, Any], px: dict[str, dict[str, float]], late: list[str], now: float) -> None:
    """Once a UTC day: day-60 exits, the hedge's funding, the stop rule, new shorts, and the hedge at the new size."""
    live, first = listed()
    if stale := [p["sym"] for p in L["shorts"] if p["sym"] in late and p["sym"] in live[p["venue"]]]:
        raise RuntimeError(f"candles not read: {', '.join(stale)}")
    held, today = list(L["positions"]), int(now // 86_400)
    stamps = fb.paid(held, L["last"] or now, now)
    for p in list(L["shorts"]):
        if p["sym"] in px[p["venue"]]:
            mark(L, p, px[p["venue"]][p["sym"]])
        gone = p["sym"] not in live[p["venue"]]
        if gone or today - p["day"] >= MAX_DAYS:
            close_now(L, p, px, now, "delisted" if gone else "day 60")
    if held:
        L["funding"] += fb.settle(L, px["binance"], stamps, now)["funding"]
    L["peak"] = max(L["peak"], L["equity"])
    late_h, entries = round(now % 86_400 / 3600, 2), 0
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        for p in list(L["shorts"]):
            close_now(L, p, px, now, "stop rule")
    elif late_h <= LATE:
        entries = enter(L, candidates(now, live, first), px, now)
    w = pd.Series(dtype=float)
    if L["shorts"]:
        half = value(L) / L["equity"] / 2
        names = [s for s in basket(now, live["binance"]) if s in px["binance"]]
        w = pd.concat([pd.Series({"BTCUSDT": half}), pd.Series(half / len(names), names)])
    # shortcut: the hedge pays flow_book's cost a coin (7 bps majors, 15 bps others, about 11 on average); the review
    # charged 10.5 on everything. Take a flat rate here if the two accounts ever have to match to the cent.
    L["cost"] += fb.trade_to(L, w, px["binance"])
    before = L["days"][-1]["equity"] if L["days"] else fb.EQUITY0
    longs, short = sum(p["weight"] for p in L["positions"].values()), value(L) / L["equity"]
    L["since"], L["last"] = L["since"] or now, now
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                      "price": round(L["equity"] - before - L["funding"] + L["cost"], 2), "funding": round(L["funding"], 2),
                      "cost": round(L["cost"], 2), "longs": len(L["positions"]), "shorts": len(L["shorts"]),
                      "gross": round(longs + short, 4), "net": round(longs - short, 4), "entries": entries, "late_h": late_h,
                      "missed": late_h > LATE})
    L["funding"] = L["cost"] = 0.0


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: a look at the open shorts every 5 minutes, and the daily work once a UTC day."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        daily_due = fb.due(L, now)
        if not (daily_due or (L["shorts"] and now >= L["next_look"])) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            late = look(new, now)
            if daily_due:
                day(new, prices(), late, now)
                new["next_try"], new["error"] = 0.0, None
            else:
                fb.settle(new, fb.prices() if new["positions"] else {}, {}, now)  # its funding is booked once a day
            if not daily_due and now >= new["next_try"]:  # a failed daily job keeps its message until it has run
                new["error"] = f"candles not read: {', '.join(late)}" if late else None
            L = new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("listing short paper job failed")
            L["error"] = f"{type(e).__name__}: {str(e)[:150]}"
            L["next_try" if daily_due else "next_look"] = now + (fb.RETRY if daily_due else LOOK)
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status, plus the closed trades. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    shorts = [{"symbol": f"{p['venue'].upper()}:{p['sym']}.P", "side": "short", "qty": -p["size"] * p["left"] / p["entry"],
               "price": p["price"], "weight": round(-p["size"] * p["left"] * p["price"] / p["entry"] / L["equity"], 5),
               "entry": p["entry"], "stop": p["stop"], "target": p["entry"] * (1 - p["last"] * p["d"]), "opened": p["opened"],
               "late_h": p["late_h"], "pnl": round(p["pnl"], 2)} for p in L["shorts"]]
    s = fb.status(FILE, RULE, TESTED)
    return s | {"positions": shorts + s["positions"], "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]),
                "missed_days": sum(d["missed"] for d in L["days"]), "halt_pct": HALT}
