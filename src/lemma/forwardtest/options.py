"""V36 on paper: the weekly BTC and ETH iron condor, an unpassed forward test on the paper route (D-188).

The rule is `scripts/research/round14/w3_options/PAPER_SPEC.md`, copied here with one change: every Friday, decision at 08:00 UTC,
act from 08:05 on that Friday. The spec stopped at 09:00, so on 18 December 2026 a Mac that woke at noon missed the week for both
coins. Since 25 December the window runs to 23:00 (round 22): an entry later that day, still on the DVOL of 08:00, costs about 0.01
to 0.02R of the 0.06R a trade (167 trades from 2023 on); a missed week costs all of it. After 23:00 the week is skipped. One decision
a coin and Friday, whatever the hour. Filter F2: the coin's DVOL at 08:00 is at or above the median of its own 08:00 values over the
previous 365 days (90 days at least). Sell the 0.30 and buy the 0.10 delta put and call of the Friday 7 days out, same quantity on all
four legs, hold to expiry, one position a coin. Paper fills cross the measured half-spread; fees are Deribit's; size = 0.25% of the
crypto paper account at risk.

Free public Deribit data only, no key. Nothing here reaches an exchange and nothing here edits the paper broker's
ledger: the state is `options.json` in the crypto forward-bot folder, under the bot's own lock. The job runs from the
bot's loop only while Rassam has pressed Play and the Mac is fully awake (`tick`).
"""

from __future__ import annotations

import copy
import logging
import math
import time
from bisect import bisect_right
from datetime import UTC, date, datetime, timedelta
from statistics import NormalDist, median
from typing import Any

from lemma.forwardtest import bot, broker
from lemma.portfolio import risk as riskmod
from lemma.quant.data import get_json

log = logging.getLogger(__name__)
RULE, SINCE, FILE = "crypto-options-v36-condor", "2026-12-13", "options.json"
API = "https://www.deribit.com/api/v2/public/"
COINS = ("BTC", "ETH")
KINDS = ("short_put", "wing_put", "short_call", "wing_call")
# Measured effective half-spread of a tenor under 10 days (prints 2024-11..2026-12), by |delta| band; PAPER_SPEC.md.
EDGES = (0.04, 0.08, 0.15, 0.25, 0.40)
HALF = {"BTC": (0.212, 0.086, 0.065, 0.046, 0.030, 0.017), "ETH": (0.183, 0.099, 0.060, 0.045, 0.029, 0.017)}
FEE, CAP, DFEE = 0.0003, 0.125, 0.00015   # Deribit: 3 bp of the index capped at 12.5% of the price; delivery 1.5 bp
FROM, UNTIL = (8, 5), (23, 0)             # UTC, Fridays: the window to enter
DAY, RETRY, KEEP = 86_400, 300, 200       # seconds in a day; seconds between tries after a failure; checks kept
BLANK: dict[str, Any] = {"positions": [], "trades": [], "checks": [], "ran": 0.0, "error": None}


class Skip(Exception):
    """The coin sits this Friday out; the message is the reason."""


# ── Deribit (public, no key) ─────────────────────────────────
def _api(method: str, **params: Any) -> Any:
    got = get_json(API + method, params)
    if "error" in got or "result" not in got:  # a refusal can come back as HTTP 200
        raise RuntimeError(f"Deribit {method}: {got.get('error')}")
    return got["result"]


def dvol08(coin: str, now: float) -> dict[date, float]:
    """DVOL at 08:00 UTC of each day for 366 days: the close of the hourly candle that OPENS at 07:00. (`brief.challengers.dvol`
    stamps candles by open and is BTC only.) The API sends the newest 1,000 rows and a `continuation`: pages walk back."""
    out, to, lo = {}, int(now * 1000), int((now - 366 * DAY) * 1000)
    while True:
        res = _api("get_volatility_index_data", currency=coin, resolution="3600", start_timestamp=lo, end_timestamp=to)
        for row in res["data"]:  # [open_ms, open, high, low, close]
            t = datetime.fromtimestamp(row[0] / 1000, UTC)
            if t.hour == 7 and row[0] / 1000 + 3600 <= now:
                out[t.date()] = float(row[4])
        nxt = res.get("continuation")
        if not nxt or nxt >= to or not res["data"]:
            return out
        to = int(nxt)


def delivery(coin: str, day: date, today: date) -> float | None:
    """The delivery price (a 30-minute index average to 08:00) of the expiry on `day`, None until Deribit has it.
    Rows come newest first, one a day, at most 100 a call: the read starts 10 rows before `day`'s place, so an expiry
    left unsettled for months (Play off) is still found."""
    skip = max(0, (today - day).days - 10)
    rows = _api("get_delivery_prices", index_name=f"{coin.lower()}_usd", offset=skip, count=30)["data"]
    return next((float(r["delivery_price"]) for r in rows if r["date"] == day.isoformat()), None)


def _regime(day: date) -> str | None:
    """The shared BTC regime label (data/regime.py) of the session before `day`: a log field, never a gate."""
    try:
        import pandas as pd

        from lemma.data import regime

        return {1.0: "bull", 0.0: "mixed", -1.0: "bear"}.get(regime.table("crypto").get(pd.Timestamp(day - timedelta(days=1))))
    except Exception:  # noqa: BLE001 - the label is only logged
        return None


# ── the rule ─────────────────────────────────────────────────
def f2(closes: dict[date, float], today: date) -> tuple[bool, float | None, float | None, int]:
    """(on, DVOL today, median of the previous 365 days, days of history): on = today's value is at or above the median
    and there are 90 days of history at least."""
    hist = [v for d, v in closes.items() if today - timedelta(days=365) <= d < today]
    v, med = closes.get(today), median(hist) if hist else None
    return v is not None and len(hist) >= 90 and v >= med, v, med, len(hist)  # type: ignore[operator]


def half(coin: str, delta: float) -> float:
    return HALF[coin][bisect_right(EDGES, abs(delta))]


def delta(f: float, k: float, iv: float, years: float, call: bool) -> float:
    """Black-76 on the forward; `iv` in percent."""
    s = iv / 100 * math.sqrt(years)
    n = NormalDist().cdf((math.log(f / k) + 0.5 * s * s) / s)
    return n if call else n - 1


def legs_for(rows: list[dict[str, Any]], coin: str, expiry: datetime, now: float) -> list[dict[str, Any]]:
    """short put |delta| nearest 0.30 (strike below the forward), wing put nearest 0.10 strictly below it, short call
    nearest 0.30 (strike at or above the forward), wing call nearest 0.10 strictly above it. Skip: no leg, or a leg without a mark."""
    years, cand = (expiry.timestamp() - now) / (365 * DAY), []
    for r in rows:
        name = r["instrument_name"].split("-")  # BTC-18DEC26-50000-P
        try:
            ok = len(name) == 4 and name[0] == coin and datetime.strptime(name[1], "%d%b%y").date() == expiry.date()
        except ValueError:
            continue
        if ok and r.get("mark_iv"):
            k, call, f = float(name[2]), name[3] == "C", r["underlying_price"]
            cand.append({"name": r["instrument_name"], "strike": k, "call": call, "iv": r["mark_iv"], "mark": r.get("mark_price"),
                         "bid": r.get("bid_price"), "ask": r.get("ask_price"), "forward": f,
                         "delta": delta(f, k, r["mark_iv"], years, call)})
    if not cand:
        raise Skip("no_leg")

    def near(call: bool, ok: Any, target: float) -> dict[str, Any]:
        xs = [c for c in cand if c["call"] == call and ok(c["strike"])]
        if not xs:
            raise Skip("no_leg")
        return min(xs, key=lambda c: abs(abs(c["delta"]) - target))

    f = cand[0]["forward"]
    sp = near(False, lambda k: k < f, 0.30)
    sc = near(True, lambda k: k >= f, 0.30)
    legs = [sp, near(False, lambda k: k < sp["strike"], 0.10), sc, near(True, lambda k: k > sc["strike"], 0.10)]
    legs = [c | {"kind": kind, "sign": sign} for c, kind, sign in zip(legs, KINDS, (-1, 1, -1, 1), strict=True)]
    if any(not (x["mark"] or 0) > 0 for x in legs):
        raise Skip("no_mark")
    return legs


def size(coin: str, legs: list[dict[str, Any]], index: float, equity: float) -> dict[str, Any]:
    """Fills (sold at mark x (1 - h), bought at mark x (1 + h)), fees, credit, 1R and quantity, all in USD per unit
    unless named. Skip when the credit is not positive or the quantity rounds to 0.01 coin below."""
    legs = [dict(x) for x in legs]
    for x in legs:
        x["h"], x["mark_usd"] = half(coin, x["delta"]), x["mark"] * index
        x["fill"] = x["mark_usd"] * (1 + x["sign"] * x["h"])
        x["fee"] = min(FEE * index, CAP * x["fill"])
    credit = -sum(x["sign"] * x["fill"] for x in legs)
    if credit <= 0:
        raise Skip("no_credit")
    sp, wp, sc, wc = legs
    fees, width = sum(x["fee"] for x in legs), max(sp["strike"] - wp["strike"], wc["strike"] - sc["strike"])
    one_r = width - credit + fees + 2 * DFEE * max(sp["strike"], sc["strike"])
    risk = float(riskmod._config()[1]["paper_route"]["risk_pct"]) / 100 * equity
    qty = math.floor(risk / one_r * 100 + 1e-9) / 100 if one_r > 0 else 0.0
    if qty <= 0:
        raise Skip("qty_0")
    q = [x["bid"] if x["sign"] < 0 else x["ask"] for x in legs]  # would the quoted book have filled at least as well?
    quoted = None if None in q else -sum(x["sign"] * v * index for x, v in zip(legs, q, strict=True))
    return {"coin": coin, "index": index, "legs": legs, "credit": credit, "fees_in": fees, "width": width, "one_r": one_r,
            "risk_usd": risk, "qty": qty, "quoted_credit": quoted}


def mark(pos: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, float] | None:
    """Daily mark: cost to close per unit = sold marks - bought marks (no spread); None when a leg is not in the book."""
    book, index = {r["instrument_name"]: r.get("mark_price") for r in rows}, float(rows[0]["estimated_delivery_price"])
    if any(not book.get(x["name"]) for x in pos["legs"]):
        return None
    cost = -sum(x["sign"] * book[x["name"]] * index for x in pos["legs"])
    pnl = pos["qty"] * (pos["credit"] - cost - pos["fees_in"])
    return {"index": index, "cost": cost, "pnl": pnl, "r": pnl / (pos["qty"] * pos["one_r"])}


def settle(pos: dict[str, Any], price: float, now: float | None = None) -> dict[str, Any]:
    """Realised result at the delivery price: payoff, delivery fees (an in-the-money leg pays min(1.5 bp, 12.5% of its
    intrinsic)), P&L = qty x (credit - payoff - entry fees - delivery fees), R = P&L / (qty x 1R)."""
    intr = [max(price - x["strike"], 0.0) if x["call"] else max(x["strike"] - price, 0.0) for x in pos["legs"]]
    payoff = -sum(x["sign"] * i for x, i in zip(pos["legs"], intr, strict=True))
    dfees = sum(min(DFEE * price, CAP * i) for i in intr)
    unit = pos["credit"] - payoff - pos["fees_in"] - dfees
    return pos | {"delivery": price, "payoff": payoff, "delivery_fees": dfees, "pnl": pos["qty"] * unit,
                  "r": unit / pos["one_r"], "win": unit > 0, "closed": now}


def route(L: dict[str, Any]) -> dict[str, Any]:
    """killed / promote / running by config/risk.yaml's paper_route, through the bot's own `route_record`."""
    return bot.route_record(RULE, SINCE, {"trades": [{"setup": {"spec": RULE}, "opened": t["opened"], "r": t["r"]}
                                                      for t in L["trades"]]})


def equity() -> float:
    """The crypto paper account (100,000 to start), as the bot reads it. Options P&L is not added: the broker never sees it."""
    a = broker.account(broker.load(bot.LEDGER), "crypto")
    return float(a["start"] + a["realized"])


# ── the Friday job ───────────────────────────────────────────
def _expiry(d: datetime) -> datetime:
    e = (d + timedelta(days=(4 - d.weekday()) % 7)).replace(hour=8, minute=0, second=0, microsecond=0)
    return e if e > d else e + timedelta(days=7)


def _check(L: dict[str, Any], coin: str, day: date, now: float, outcome: str, **info: Any) -> None:
    L["checks"] = (L["checks"] + [{"coin": coin, "day": day.isoformat(), "at": now, "outcome": outcome, **info}])[-KEEP:]


def _enter(L: dict[str, Any], coin: str, d: datetime, now: float) -> None:
    day = d.date()
    if route(L)["state"] == "killed":
        return _check(L, coin, day, now, "killed")
    if any(p["coin"] == coin for p in L["positions"]):
        return _check(L, coin, day, now, "open")
    on, v, med, n = f2(dvol08(coin, now), day)
    if v is None:
        raise RuntimeError(f"no {coin} DVOL for the 08:00 UTC fixing yet")
    info = {"dvol": v, "dvol_median": med, "dvol_days": n}
    if not on:
        return _check(L, coin, day, now, "f2_off" if n >= 90 else "f2_history", **info)
    try:
        rows = _api("get_book_summary_by_currency", currency=coin, kind="option")
        expiry = _expiry(d)
        pos = size(coin, legs_for(rows, coin, expiry, now), float(rows[0]["estimated_delivery_price"]), equity())
    except Skip as e:
        return _check(L, coin, day, now, str(e), **info)
    L["positions"].append(pos | {"id": f"{coin}-{expiry:%Y%m%d}", "rule": RULE, "day": day.isoformat(), "opened": now,
                                 "expiry": expiry.timestamp(), "forward": pos["legs"][0]["forward"],
                                 "regime": _regime(day), "marks": [], **info})
    _check(L, coin, day, now, "entered", **info)


def _run(L: dict[str, Any], d: datetime, now: float) -> None:
    """Settle what expired, mark what is open (once a UTC day, from 08:05), enter on a Friday inside the window.
    A failed call is logged and kept in `error`; the other calls go on."""
    today, hm, errs = d.date().isoformat(), (d.hour, d.minute), []

    def go(fn: Any, *a: Any) -> None:
        try:
            fn(*a)
        except Exception as e:  # one failed call must not stop the others or the ledger write
            log.exception("options paper job failed")
            errs.append(f"{type(e).__name__}: {str(e)[:150]}")

    def settle_one(p: dict[str, Any]) -> None:
        price = delivery(p["coin"], datetime.fromtimestamp(p["expiry"], UTC).date(), d.date())
        if price is not None:  # not published yet: the next try
            L["positions"].remove(p)
            L["trades"].append(settle(p, price, now))

    def mark_one(p: dict[str, Any]) -> None:
        m = mark(p, _api("get_book_summary_by_currency", currency=p["coin"], kind="option"))
        p["marks"].append({"t": now, "day": today, "pnl": None, "r": None} | (m or {}))  # a leg gone from the book: no mark today

    for p in [p for p in L["positions"] if p["expiry"] <= now]:
        go(settle_one, p)
    for p in _to_mark(L, now, d):
        go(mark_one, p)
    if d.weekday() == 4 and today >= SINCE and FROM <= hm < UNTIL:
        for c in COINS:
            if not _checked(L, c, today) and not any(p["coin"] == c and p["expiry"] <= now for p in L["positions"]):
                go(_enter, L, c, d, now)
    L["error"] = "; ".join(errs) or None


def _to_mark(L: dict[str, Any], now: float, d: datetime) -> list[dict[str, Any]]:
    """Open positions not yet marked on this UTC day, from 08:05 and not on their entry day."""
    today = d.date().isoformat()
    return [p for p in L["positions"] if (d.hour, d.minute) >= FROM and p["expiry"] > now and p["day"] != today
            and not any(m["day"] == today for m in p["marks"])]


def _checked(L: dict[str, Any], coin: str, today: str) -> bool:
    return any(x["coin"] == coin and x["day"] == today for x in L["checks"])


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call. Only while the crypto bot plays and the Mac is fully awake. A Friday window that passed
    unseen is logged `late` (no entry, no network). Network work waits RETRY seconds after the last try."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    d = datetime.fromtimestamp(now, UTC)
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        today, hm = d.date().isoformat(), (d.hour, d.minute)
        friday = d.weekday() == 4 and today >= SINCE
        unchecked = [c for c in COINS if friday and not _checked(L, c, today)]
        late = unchecked if hm >= UNTIL else []
        work = (any(p["expiry"] <= now for p in L["positions"]) or _to_mark(L, now, d)
                or FROM <= hm < UNTIL and unchecked) and now - L["ran"] >= RETRY
        if not (late or work) or bot.lid_closed():
            return
        for c in late:
            _check(L, c, d.date(), now, "late")
        if work:
            L["ran"] = now
            _run(L, d, now)
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API (GET /api/forward-bot, the crypto `options` block): open positions with their latest mark, closed
    trades, the route state and the last checks. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    last = lambda p: (p["marks"] or [{}])[-1]
    return {"rule": RULE, "since": SINCE, "route": route(L), "error": L["error"],
            "open": [p | {"open_pnl": last(p).get("pnl"), "open_r": last(p).get("r")} for p in L["positions"]],
            "closed": L["trades"], "checks": L["checks"][-20:]}
