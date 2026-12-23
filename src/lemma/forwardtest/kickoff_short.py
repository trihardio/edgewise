"""Kick-off Short on paper: sell a football club's fan token just before its match, buy it back hours later (round 20, lab wildcard).

The rule is the reviewer's rebuild, `scripts/research/round20/review_wildcard/fan_book.py`, copied and not changed
(tests/test_kickoff_short.py plays two weeks of April 2026 again). For ten clubs, and the ALPINE token on Formula 1 Sundays:
- A ridge model, fitted once a year on all earlier matches, says how far the token will fall 6 and 24 hours after kick-off. It
  knows the competition, the run-up over 24 and 72 hours against Bitcoin, the volume, home or away, and the last falls.
- Four settings a year share the account (`config/round20/kickoff_short.json`; made by wire_kickoff_short.py, run it again each
  January). Each sells where the expected fall beats spread, fees and borrowing by its margin: a quarter of its money, or 1/8 for each
  1% expected. The trades of one UTC day together at most all of its money, half for 24 hours.
- Fees 0.1% a side, borrowing 0.35% a day.

Size is the limit, so the account is 5,000 dollars and a trade is never more than Binance lends one account today (its public
list) or 2% of the day's volume. A token that is no longer on that list is skipped. The list says how much one account may borrow,
not whether any is left tonight: no page shows that without an account, so `log` marks every trade "borrow not confirmed".

Fills are the order book of that moment, walked for the whole size: the bids in the ten minutes before kick-off, the asks when the
time is up (the review used the average of everyone's trades in those ten minutes). A match the Mac slept through is logged as
missed. A cover that is late happens at the next look. Its ledger is `kickoff_short.json`, under the crypto bot's lock; nothing reaches
an exchange.
"""

from __future__ import annotations

import copy
import json
import logging
import time
import urllib.error
from datetime import UTC, datetime
from typing import Any

import numpy as np

from lemma.forwardtest import bot
from lemma.forwardtest import cascade_rebound as cr
from lemma.forwardtest import flow_book as fb
from lemma.forwardtest.small_coin_carry import read

log = logging.getLogger(__name__)
RULE, FILE = "crypto-kickoff-short", "kickoff_short.json"
CONFIG = json.loads((bot.ROOT / "config/round20/kickoff_short.json").read_text(encoding="utf-8"))
SEED: list[list[Any]] = CONFIG["memory"]     # [token, kick-off, fall in 6 hours], up to 21 December 2026
SPOT = "https://data-api.binance.vision/api/v3"
ESPN = "https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams"
RACES = "https://api.jolpi.ca/ergast/f1"
LENDING = "https://www.binance.com/bapi/margin/v1/public/margin/vip/spec/list-all"
CLUBS = {"PSG": 160, "BAR": 83, "JUV": 111, "ACM": 103, "ATM": 1068, "ASR": 104, "CITY": 382, "LAZIO": 112, "PORTO": 437, "SANTOS": 2674}
KINDS = ("uclgr", "uclko", "europa", "big", "cup", "league", "f1")
OFF = ("POSTPONED", "CANCEL", "SCHEDULED", "ABANDON")
HOUR, DAY = 3_600, 86_400
WINDOW = 600                         # seconds before kick-off in which the token is sold
FEE, BORROW, OF_VOLUME = 0.001, 0.0035, 0.02
AGAIN, RETRY = 12 * HOUR, 900        # the calendar is read twice a day, and in the five hours before a kick-off
EQUITY0 = 5_000.0
HALT = 15.0          # percent under the peak: the least a book gets (1.25 x the reviewer's worst fall of 8.0% is 10); frozen 2026-12-24
TESTED = {"sharpe": 2.45, "year_pct": 32.8, "max_drawdown_pct": 8.0, "window": "2024-01-19 to 2026-12-21"}
# calendar: matches ahead. memory: SEED's rows since. room: what each setting may still sell on this UTC day. log: one row a match judged
BLANK: dict[str, Any] = fb.BLANK | {"equity": EQUITY0, "peak": EQUITY0, "balance": EQUITY0, "calendar": [], "memory": [], "lend": {},
                                    "room": {"day": 0, "left": []}, "lots": [], "trades": [], "log": [], "errors": {},
                                    "funding": 0.0, "cost": 0.0}


# ── public data ──
def kind(season: str, league: str) -> str | None:
    """The competition, from the names ESPN gives. None: a friendly, which the rule leaves out."""
    s = f"{season} {league}".lower()
    if any(k in s for k in ("friendl", "joan gamper", "asia trophy", "champions cup", "world challenge")) or s.endswith(" mls"):
        return None
    if "uefa champions league" in s:
        return "ucl"
    if "europa" in s or "conference league" in s:
        return "europa"
    if any(k in s for k in ("club world cup", "intercontinental", "libertadores", "sudamericana", "uefa super cup")):
        return "big"
    if any(k in s for k in ("cup", "coppa", "coupe", "copa", "super", "trophee", "shield", "lcup")):
        return "cup"
    return "league"


def schedule(s: str, **which: Any) -> list[dict[str, Any]]:
    """A club's matches: `season=2026` gives the ones played, `fixture="true"` the ones ahead."""
    out = []
    for e in read(f"{ESPN}/{CLUBS[s]}/schedule", **which)["events"]:
        t, k = datetime.fromisoformat(e["date"]), kind(e["season"]["displayName"], e.get("league", {}).get("abbreviation", ""))
        c = e["competitions"][0]
        if k is None or e.get("timeValid") is False:
            continue
        if k == "ucl":
            k = "uclko" if 2 <= t.month <= 8 else "uclgr"
        us = next(x for x in c["competitors"] if x["id"] == str(CLUBS[s]))
        out.append({"s": s, "id": e["id"], "ko": int(t.timestamp()), "kind": k, "home": us["homeAway"] == "home",
                    "match": e.get("name", ""), "status": c["status"]["type"]["name"]})
    return out


def races(year: int) -> list[dict[str, Any]]:
    got = read(f"{RACES}/{year}.json")["MRData"]["RaceTable"]["Races"]
    return [{"s": "ALPINE", "id": "f1", "ko": int(datetime.fromisoformat(f"{r['date']}T{r['time']}").timestamp()), "kind": "f1", "home": False,
             "match": r["raceName"], "status": ""} for r in got if r.get("time")]


def lending() -> dict[str, dict[str, float]]:
    """{token: the coins Binance lends an ordinary account, and its interest a day}, from the public list."""
    got = read(LENDING)["data"]
    if len(got) < 100:
        raise RuntimeError(f"Binance's margin list has only {len(got)} coins")
    out = {}
    for r in got:
        plain = next((x for x in r["specs"] if x["vipLevel"] == "0"), None)
        if r["assetName"] in (*CLUBS, "ALPINE") and plain and float(plain["borrowLimit"]) > 0:
            out[r["assetName"]] = {"limit": float(plain["borrowLimit"]), "rate_day_pct": round(100 * float(plain["dailyInterestRate"]), 4)}
    return out


def klines(s: str, start: int, limit: int) -> dict[int, tuple[float, ...]]:
    """{hour's first second: (open, high, low, close, dollars traded)}."""
    try:
        got = read(f"{SPOT}/klines", symbol=f"{s}USDT", interval="1h", startTime=start * 1000, limit=limit)
    except urllib.error.HTTPError as e:
        if e.code == 400:  # the pair no longer exists: it has no bars, which is an answer
            return {}
        raise
    return {int(r[0]) // 1000: (*map(float, r[1:5]), float(r[7])) for r in got}


def book(s: str) -> dict[str, list[tuple[float, float]]]:
    got = read(f"{SPOT}/depth", symbol=f"{s}USDT", limit=100)
    out = {k: [(float(p), float(q)) for p, q in got[k]] for k in ("bids", "asks")}
    if not out["bids"] or not out["asks"]:
        raise RuntimeError(f"{s}: the order book is empty")
    return out


def walk(levels: list[tuple[float, float]], amount: float, dollars: bool) -> tuple[float, float]:
    """(coins, average price) of trading `amount` of dollars or coins through the book, or as much of it as the book holds."""
    left, coins, money = amount, 0.0, 0.0
    for price, q in levels:
        take = min(q, left / price if dollars else left)
        coins, money = coins + take, money + take * price
        left -= take * price if dollars else take
        if left <= 1e-9 * amount:
            break
    return coins, money / coins


# ── the rule ──
def facts(m: dict[str, Any], bars: dict[int, tuple[float, ...]], btc: dict[int, tuple[float, ...]],
          past: list[list[Any]]) -> tuple[list[float], dict[str, float]]:
    """(the 15 facts of the model, {price, tick, day's volume}). Before a kick-off on the hour that hour has no open yet: the last
    price stands in for it (the review's record with the price of those last minutes: 35.2% a year instead of 32.8%, so nothing hangs on them)."""
    h = m["ko"] // HOUR * HOUR
    before = [bars[t] for t in range(h - 720 * HOUR, h, HOUR) if t in bars]
    if len(before) < 700 or not {h - HOUR, h - 24 * HOUR, h - 72 * HOUR} <= bars.keys() & btc.keys():
        raise RuntimeError(f"{m['s']}: only {len(before)} of the last 720 hours arrived")
    o, b = (x[h][0] if h in x else x[h - HOUR][3] for x in (bars, btc))
    run = lambda n: (o / bars[h - n * HOUR][0] - 1) - (b / btc[h - n * HOUR][0] - 1)
    r24, r72 = run(24), run(72)
    v24, v30 = sum(x[4] for x in before[-24:]), sum(x[4] for x in before) / 30
    seen = np.unique(np.round([p for x in before[-72:] for p in x[:4]], 8))
    tick = float(np.diff(seen).min()) if len(seen) > 1 else 0.0
    ended = [r for r in past if r[1] // HOUR * HOUR + 12 * HOUR <= h]
    own, every = [r[2] for r in ended if r[0] == m["s"]][-12:], [r[2] for r in ended][-60:]
    x = [float(m["kind"] == k) for k in KINDS] + [
        r24, r72, max(r72, 0.0) * m["kind"].startswith("ucl"), float(np.log(max(v24, 1) / max(v30, 1))), float(np.log(max(v24, 1))),
        float(m["home"]), sum(own) / len(own) if own else 0.0, sum(every) / len(every) if every else 0.0]
    return x, {"price": o, "tick": tick, "v24": v24}


def rule(ko: int) -> dict[str, Any]:
    """The model and the settings of the year of the match; the newest ones when that year has none yet."""
    return CONFIG["years"][str(max(int(y) for y in CONFIG["years"] if int(y) <= datetime.fromtimestamp(ko, UTC).year))]


def forecast(x: list[float], year: dict[str, Any]) -> dict[int, float]:
    z = (np.array(x) - year["mean"]) / year["sd"]
    return {h: float(z @ year[str(h)]["b"] + year[str(h)]["a"]) for h in (6, 24)}


def weights(L: dict[str, Any], ko: int, fall: dict[int, float], half: float, picks: list[list[Any]]) -> list[float]:
    """What each setting sells, as a share of its own quarter, first come, first served within a UTC day."""
    if L["room"]["day"] != ko // DAY:
        L["room"] = {"day": ko // DAY, "left": [1.0 if h == 6 else 0.5 for h, _, _ in picks]}
    out = []
    for i, (h, margin, size) in enumerate(picks):
        edge = fall[h] - (2 * (half + FEE) + BORROW * h / 24)
        w = 0.0 if edge <= margin else 0.25 if size == "eq" else min(max(0.25 * edge / 0.02, 0.075), 0.5)
        out.append(min(w, L["room"]["left"][i]))
        L["room"]["left"][i] -= out[-1]
    return out


# ── the account ──
def key(m: dict[str, Any]) -> str:
    return f"{m['s']}|{m['ko']}"


def judged(L: dict[str, Any]) -> set[str]:
    return {key(r) for r in L["log"]}


def note(L: dict[str, Any], m: dict[str, Any], now: float, action: str, **more: Any) -> None:
    L["log"] = [*L["log"][-399:], {k: m[k] for k in ("s", "ko", "kind", "match")} | {"t": now, "action": action} | more]


def value(L: dict[str, Any]) -> None:
    L["equity"] = L["balance"] + sum(p["qty"] * (p["entry"] - p["price"]) for p in L["lots"])


def plan(L: dict[str, Any], now: float) -> None:
    """Read the calendars again, and how far the token fell in each match that has ended since."""
    t = datetime.fromtimestamp(now, UTC)
    got = []
    for s in CLUBS:  # a European season carries the year it began in, Brazil's is the calendar year
        years = {t.year} if s == "SANTOS" or t.month > 8 else {t.year - 1} if t.month < 6 else {t.year - 1, t.year}
        for y in sorted(years):
            got += schedule(s, season=y)
        got += schedule(s, fixture="true")
    for y in sorted({t.year, datetime.fromtimestamp(now + 7 * DAY, UTC).year}):
        got += races(y)
    if not any(m["ko"] > now for m in got):
        raise RuntimeError("no calendar has a match ahead")
    one = {key(m): m for m in sorted(got, key=lambda m: m["ko"])}
    L["calendar"] = [m for m in one.values() if m["ko"] > now and m["status"] in ("STATUS_SCHEDULED", "")]
    known = {(s, ko) for s, ko, _ in [*SEED, *L["memory"]]}
    for m in one.values():
        h = m["ko"] // HOUR * HOUR
        if m["ko"] <= SEED[-1][1] or h + 7 * HOUR > now or (m["s"], m["ko"]) in known or any(x in m["status"] for x in OFF):
            continue
        bars = klines(m["s"], h, 7)
        if not {h, h + 6 * HOUR} <= bars.keys() and now - h < 2 * DAY:
            raise RuntimeError(f"{m['s']}: the hours after the last match have not arrived")
        L["memory"].append([m["s"], m["ko"], 1 - bars[h + 6 * HOUR][0] / bars[h][0] if {h, h + 6 * HOUR} <= bars.keys() else None])
    L["memory"].sort(key=lambda r: r[1])
    ahead = [m["ko"] for m in L["calendar"] if m["ko"] > now + 5 * HOUR]  # a match enters the averages 12 hours after its own kick-off
    L["lend"], L["next_try"] = lending(), min([now + AGAIN, *(ko - HOUR for ko in ahead[:1])])


def enter(L: dict[str, Any], m: dict[str, Any], now: float) -> None:
    """Judge one match in the ten minutes before kick-off, and sell the token if the expected fall pays."""
    try:
        L["lend"], public = lending(), True
    except Exception:  # the limits of the last reading stand in; the log says so
        log.exception("Binance's margin list did not answer")
        if not L["lend"]:
            raise
        public = False
    loan = L["lend"].get(m["s"])
    borrow = {"borrow": "not on the public margin list" if not loan else "borrow not confirmed", "list_answered": public, **(loan or {})}
    if not loan:
        return note(L, m, now, "skipped: cannot be borrowed", **borrow)
    h = m["ko"] // HOUR * HOUR
    past = [r for r in [*SEED, *L["memory"]] if r[2] is not None]
    x, at = facts(m, klines(m["s"], h - 720 * HOUR, 721), klines("BTC", h - 72 * HOUR, 73), past)
    quote, year = book(m["s"]), rule(m["ko"])
    bid, ask = quote["bids"][0][0], quote["asks"][0][0]
    half = max(at["tick"] / at["price"] / 2, (ask - bid) / at["price"] / 2, 0.0003)
    fall = forecast(x, year)
    w = weights(L, m["ko"], fall, half, year["picks"])
    seen = borrow | {"expected_pct": {str(k): round(100 * v, 3) for k, v in fall.items()}, "spread_pct": round(200 * half, 3)}
    if not sum(w):
        return note(L, m, now, "no trade: the expected fall does not pay, or the day is full", **seen)
    if m["kind"] != "f1":  # last look: is it still on, at the same hour?
        fresh = [f for f in schedule(m["s"], fixture="true") if f["status"] == "STATUS_SCHEDULED"]
        if (m["id"], m["ko"]) not in {(f["id"], f["ko"]) for f in fresh}:
            L["room"]["left"] = [a + b for a, b in zip(L["room"]["left"], w, strict=True)]
            L["calendar"] = sorted([c for c in L["calendar"] if c["s"] != m["s"]] + fresh, key=lambda c: c["ko"])
            return note(L, m, now, "skipped: the match was moved or called off", **seen)
    want = {k: L["equity"] * sum(v for v, p in zip(w, year["picks"], strict=True) if p[0] == k) / len(w) for k in (6, 24)}
    total = sum(want.values())
    dollars = min(total, OF_VOLUME * at["v24"], loan["limit"] * at["price"])
    coins, price = walk(quote["bids"], dollars, dollars=True)
    for hours, part in want.items():
        if part:
            size = coins * price * part / total
            L["lots"].append({"s": m["s"], "match": m["match"], "kind": m["kind"], "ko": m["ko"], "hours": hours,
                              "due": m["ko"] + hours * HOUR, "opened": now, "entry": price, "price": price, "qty": size / price, "size": size, "borrow": borrow["borrow"]})
            L["balance"], L["cost"] = L["balance"] - FEE * size, L["cost"] + FEE * size
    value(L)
    note(L, m, now, "sold", **seen, wanted=round(total, 2), size=round(coins * price, 2), price=price)


def cover(L: dict[str, Any], lots: list[dict[str, Any]], now: float) -> None:
    """Buy back at the asks. Fees on the amount sold and borrowing from kick-off, as the review counts them."""
    for p in lots:
        coins, price = walk(book(p["s"])["asks"], p["qty"], dollars=False)
        if coins < 0.999 * p["qty"]:
            raise RuntimeError(f"{p['s']}: the order book is too thin to buy back {p['qty']:.0f} coins")
        paid = p["size"] * (FEE + BORROW * (now - p["ko"]) / DAY)
        gain = p["qty"] * (p["entry"] - price)
        L["balance"], L["cost"] = L["balance"] + gain - paid, L["cost"] + paid
        pnl = gain - paid - FEE * p["size"]
        L["coins"][p["s"]] = L["coins"].get(p["s"], 0.0) + pnl
        L["lots"].remove(p)
        L["trades"].append({"symbol": f"BINANCE:{p['s']}USDT", "side": "short", "closed": now, "exit": price,
                            "late_min": round((now - p["due"]) / 60, 1),
                            **{k: p[k] for k in ("match", "kind", "ko", "hours", "opened", "entry", "borrow")},
                            "size": round(p["size"], 2), "cost": round(paid + FEE * p["size"], 4), "pnl": round(pnl, 4),
                            "ret_pct": round(100 * pnl / p["size"], 4)})
    value(L)


def mark(L: dict[str, Any], now: float) -> None:
    """Today's row, and the stop rule."""
    for p in L["lots"]:
        q = book(p["s"])
        p["price"] = (q["bids"][0][0] + q["asks"][0][0]) / 2
    value(L)
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        cover(L, list(L["lots"]), now)
        L["killed"] = now
    L["since"], L["last"] = L["since"] or now, now
    cr.record(L, now, sum(p["qty"] * p["price"] for p in L["lots"]), len(L["lots"]))
    if len(L["days"]) == 1:  # the shared row starts from 100,000
        d = L["days"][0]
        d["ret_pct"], d["price"] = round(100 * (L["equity"] / EQUITY0 - 1), 4), round(L["equity"] - EQUITY0 + d["cost"], 2)


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call. Without a match, a cover, a new hour of an open trade or a calendar to read it touches no network."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        ready = lambda: [m for m in L["calendar"] if m["ko"] - WINDOW <= now and key(m) not in judged(L)]
        start = ready()
        due = any(p["due"] <= now for p in L["lots"])
        old = L["last"] is None or now // (HOUR if L["lots"] else DAY) != L["last"] // (HOUR if L["lots"] else DAY)
        if L["killed"] or not (start or due or old or now >= L["next_try"]) or bot.lid_closed():
            return

        def attempt(name: str, step: Any) -> bool:
            """One step on a copy: a read that fails leaves the account as it was, and does not hold up the other steps."""
            nonlocal L
            new = copy.deepcopy(L)
            try:
                step(new)
            except Exception as e:
                log.exception("kick-off short paper job failed: %s", name)
                L["errors"][name] = f"{type(e).__name__}: {str(e)[:150]}"
                return False
            new["errors"].pop(name, None)
            L = new
            return True

        if due:
            attempt("cover", lambda n: cover(n, [p for p in n["lots"] if p["due"] <= now], now))
        for m in [m for m in start if m["ko"] <= now]:
            note(L, m, now, "missed: no look in the ten minutes before kick-off, or a source did not answer")
            L["errors"].pop("enter", None)
        if now >= L["next_try"] and not attempt("calendar", lambda n: plan(n, now)):
            L["next_try"] = now + RETRY
        for m in ready():  # after the calendar: the averages need last night's matches
            attempt("enter", lambda n, m=m: enter(n, m, now))
        if due or start or old:
            attempt("mark", lambda n: mark(n, now))
        L["error"] = "; ".join(f"{k}: {v}" for k, v in L["errors"].items()) or None
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status on a 5,000 dollar account, plus the matches ahead, the log and the closed trades. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    eq = np.array([EQUITY0] + [d["equity"] for d in L["days"]])
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "WIN", "venue": "crypto", "halt_pct": HALT, "equity": round(L["equity"], 2),
        "return_pct": round(100 * (L["equity"] / EQUITY0 - 1), 3),
        "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3),
        "positions": [{"symbol": f"BINANCE:{p['s']}USDT", "side": "short", "qty": -p["qty"], "price": p["price"], "entry": p["entry"],
                       "weight": round(-p["qty"] * p["price"] / L["equity"], 5), "match": p["match"], "until": p["due"],
                       "borrow": p["borrow"]} for p in L["lots"]],
        "next": [{k: m[k] for k in ("s", "match", "kind", "ko")} for m in L["calendar"][:20]], "log": L["log"][-50:][::-1],
        "trades": L["trades"][-50:][::-1], "closed": len(L["trades"])}
