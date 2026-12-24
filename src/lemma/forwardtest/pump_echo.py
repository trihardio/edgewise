"""Pump Echo on paper: bets on tomorrow's US petrol and diesel price at Kalshi (round 21, lab "wildcard"). A MOONSHOT.

Kalshi lists, each day, "will the AAA national average be above X tomorrow?" for many X. People there lean too hard on the last
daily move. A small model, fitted on settled petrol days only, turns each quoted price into a corrected chance; where the
gap to the price shown is wider than the fee plus 2 or 5 cents, the account buys that side and holds it to the result.

The reviewer's rule (`scripts/research/round21/review_wildcard/check.py`), unchanged: five decisions a day (17, 20, 22, 00 and 02 UTC,
12 to 3 hours before 05:00 UTC of the price's day) times two gaps = ten settings, a tenth of the money each. A bet is 5% of
its tenth, 20% a decision, and 1% of the contracts of one hour. The record is 176 days, on the months the idea was found in.

Live, unlike the test: the next hour's volume is not known, so the 1% is taken of the hour just ended, and the two settings of
one decision together never take more than the size shown at the best price. Fills only at the ask, or for NO at one minus the bid,
as shown at that moment. Open bets are carried at cost until Kalshi posts the result. Public market data, no login. Own 5,000
dollar account in `pump_echo.json`. The settled days up to the build are in `config/round21/pump_echo.json` (made by
`scripts/research/round21/wire_pump_echo.py`); later ones are read from Kalshi and kept in the ledger, so the model refits itself
every 5 days, in a few milliseconds.
"""

from __future__ import annotations

import copy
import json
import logging
import math
import time
import urllib.parse
import urllib.request
from collections.abc import Iterable
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd

from lemma.forwardtest import bot
from lemma.forwardtest import flow_book as fb

log = logging.getLogger(__name__)
RULE, FILE = "us-pump-echo", "pump_echo.json"
API = "https://api.elections.kalshi.com/trade-api/v2/"
CONFIG = bot.ROOT / "config" / "round21" / "pump_echo.json"
PETROL, DIESEL = SERIES = ("KXAAAGASD", "KXDIESELD")
HOURS = {17: 12, 20: 9, 22: 7, 0: 5, 2: 3}  # UTC hour of a decision: hours left to 05:00 UTC of the price's day
EDGES = (0.02, 0.05)
STAKE, DAY_CAP, HOUR_SHARE = 0.05, 0.20, 0.01
WIDE, REFIT = 0.30, 5
EQUITY0 = 5_000.0
HALT = 15.0          # percent under the peak: 1.25 x the reviewer's worst fall of 10.1% is 12.6, and 15 is the least
AFTER = 45           # seconds past the hour: the hour's volume is complete
RETRY, LOOK, GIVE_UP = 180, 900, 1800
SETTLED = 600        # seconds since the last market of a day was settled: then all of its markets are
WINDOW = "1 July to 23 December 2026: the TOTAL of 176 days, not a year"
TESTED = {"sharpe": 4.86, "year_pct": 81.4, "max_drawdown_pct": 10.1, "window": WINDOW,
          "note": "81.4% is the total of 176 days, not a yearly return, and it was found on the same months."}
NOTE = ("A long shot: 176 days of history, on the months where the idea was found. The market is tiny. Whether a Kalshi account "
        "may be opened from Indonesia has not been checked.")
BLANK: dict[str, Any] = fb.BLANK | {
    "equity": EQUITY0, "peak": EQUITY0, "acc": {f"{h}|{e}": EQUITY0 / 10 for h in HOURS.values() for e in EDGES}, "lots": [],
    "trades": [], "closed": 0, "won": 0, "log": [], "slot": 0, "next_look": 0.0, "next_day": None,
    "prints": {s: {} for s in SERIES}, "rows": {}}


# ── Kalshi's public data ──
def get(path: str, **q: Any) -> dict[str, Any]:
    url = f"{API}{path}?{urllib.parse.urlencode(q, safe=',')}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-research-reader"}), timeout=20) as r:
        return json.loads(r.read(16 * 2**20))


def markets(**q: Any) -> list[dict[str, Any]]:
    out, cursor = [], ""
    while True:
        r = get("markets", limit=1000, **q, **({"cursor": cursor} if cursor else {}))
        out += r["markets"]
        cursor = r.get("cursor") or ""
        if not cursor:
            return out


def num(x: Any) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return math.nan


def candles(tickers: list[str], start: int, end: int) -> dict[str, dict[int, tuple[float, float, float]]]:
    """{ticker: {end of the hour: (bid, ask, contracts)}} for the hours that end from `start` to `end`."""
    out: dict[str, dict[int, tuple[float, float, float]]] = {}
    for i in range(0, len(tickers), 100):  # Kalshi's limit a request
        r = get("markets/candlesticks", market_tickers=",".join(tickers[i:i + 100]), start_ts=start, end_ts=end, period_interval=60)
        for m in r["markets"]:
            out[m["market_ticker"]] = {c["end_period_ts"]: (num(c["yes_bid"].get("close_dollars")), num(c["yes_ask"].get("close_dollars")),
                                                            num(c.get("volume_fp"))) for c in m["candlesticks"]}
    if tickers and not any(out.values()):
        raise RuntimeError("Kalshi gave no hourly prices")
    return out


def day_of(event: str) -> str:
    return datetime.strptime(event.split("-")[1], "%y%b%d").date().isoformat()


def five(day: str) -> int:
    """05:00 UTC of the price's day, from which the rule counts its hours back."""
    return int(datetime.fromisoformat(day).replace(tzinfo=UTC).timestamp()) + 5 * 3600


def ahead(day: str, n: int) -> str:
    return (date.fromisoformat(day) + timedelta(n)).isoformat()


def usable(bid: float, ask: float) -> bool:
    return bid > 0 and ask < 1 and ask - bid < WIDE  # False when either is missing


# ── the reviewed calculation ──
@lru_cache(maxsize=1)
def config() -> dict[str, Any]:
    """{"last", "refit": {hours left: last refit day}, "prints": {series: {day: price}}, "rows": {day: {hours left: [[bid + ask in cents, yes]]}}}"""
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def echoes(prints: dict[str, float | None]) -> pd.Series:
    """By price day: the last known daily move over its usual size (40 days, at least 8), cut at 3. Known the morning before."""
    x = pd.Series({pd.Timestamp(k): v for k, v in prints.items()}, dtype=float).sort_index()
    d = x.reindex(pd.date_range(x.index[0], x.index[-1] + pd.Timedelta(days=1))).diff()
    return (d / np.sqrt((d**2).rolling(40, min_periods=8).mean())).clip(-3, 3).shift(1)


def features(m: np.ndarray, u: np.ndarray) -> np.ndarray:
    c = m.clip(0.01, 0.99)
    return np.c_[np.log(c / (1 - c)), u * 4 * m * (1 - m), np.ones(len(m))]


def fit(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    """A logit with ridge 1, by Newton steps."""
    w, ridge = np.zeros(X.shape[1]), np.eye(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ w))
        step = np.linalg.solve((X * (p * (1 - p))[:, None]).T @ X + ridge, X.T @ (p - y) + w)
        w -= step
        if abs(step).max() < 1e-8:
            break
    return w


def refit_day(h: int, day: str) -> str:
    """The last refit on or before `day`, five days apart, counted on from the reviewer's own last one."""
    first = config()["refit"][str(h)]
    gap = (date.fromisoformat(day) - date.fromisoformat(first)).days
    if gap < 0:
        raise RuntimeError(f"no model for {day}: the settled days start being used on {first}")
    return ahead(first, gap - gap % REFIT)


def weights(h: int, day: str, prints: dict[str, float | None], rows: dict[str, Any]) -> np.ndarray:
    """The model for this hour, from petrol days before the refit day."""
    until, u = refit_day(h, day), echoes(prints)
    X, y = [], []
    for d, by_hour in rows.items():
        got, e = by_hour.get(str(h), []), u.get(pd.Timestamp(d), math.nan)
        if d < until and got and not math.isnan(e):
            a = np.array(got, dtype=float)
            X.append(features(a[:, 0] / 200, np.full(len(a), e)))
            y.append(a[:, 1])
    if len(y) < 45:
        raise RuntimeError(f"only {len(y)} settled petrol days for the model")
    return fit(np.concatenate(X), np.concatenate(y))


def fee(p: float) -> float:
    """Kalshi's general taker fee a contract. The API gives both series fee_type quadratic, fee_multiplier 1."""
    return 0.07 * p * (1 - p)


def paid(n: float, p: float) -> tuple[float, float]:
    """(all paid, the fee in it). docs.kalshi.com/getting_started/fee_rounding: the fee goes up to a millionth of a dollar,
    then the balance of a direct member is kept to a hundredth of a cent, in Kalshi's favour."""
    raw = n * p
    total = math.ceil(round((raw + math.ceil(round(n * fee(p) * 1e6, 4)) / 1e6) * 1e4, 4)) / 1e4
    return total, total - raw


def bets(lines: Iterable[dict[str, Any]], edge: float, equity: float) -> list[dict[str, Any]]:
    """One setting at one decision. A line has t, bid, ask, P and the most contracts for yes and no (max_yes, max_no)."""
    got = []
    for x in lines:
        if x["P"] - x["ask"] - fee(x["ask"]) > edge:
            got.append({"t": x["t"], "side": "yes", "p": x["ask"], "most": x["max_yes"]})
        elif x["bid"] - x["P"] - fee(x["bid"]) > edge:
            got.append({"t": x["t"], "side": "no", "p": round(1 - x["bid"], 6), "most": x["max_no"]})
    w = min(STAKE, DAY_CAP / len(got)) if got else 0.0
    for b in got:
        b["n"] = math.floor(min(w * equity / (b["p"] + fee(b["p"])), b["most"]) * 10) / 10  # Kalshi sells hundredths
    return [b for b in got if b["n"] > 0]


# ── the account ──
def known(L: dict[str, Any], s: str) -> dict[str, float | None]:
    return config()["prints"][s] | L["prints"][s]


def waiting(L: dict[str, Any], s: str, now: float) -> list[str]:
    """Price days whose result should be out (from 12:00 UTC) and is not stored yet. A gap over ten days old is given up."""
    have = known(L, s)
    d, last, out = ahead(config()["last"], 1), max(have), []
    d = max(d, ahead(last, -10))
    while five(d) + 7 * 3600 <= now:
        if d not in have:
            out.append(d)
        d = ahead(d, 1)
    return out


def update(L: dict[str, Any], now: float) -> None:
    """Store each newly settled day (its price, and petrol's quotes for the model) and pay out the bets on it."""
    for s in SERIES:
        if not (days := waiting(L, s, now)):
            continue
        found: dict[str, list[dict[str, Any]]] = {}
        for m in markets(series_ticker=s, status="settled", min_close_ts=five(days[0]) - 5 * 3600):
            found.setdefault(day_of(m["event_ticker"]), []).append(m)
        for d in days:
            ms = found.get(d, [])
            if not ms or max(datetime.fromisoformat(m["settlement_ts"]).timestamp() for m in ms) > now - SETTLED:
                continue
            if s == PETROL:
                L["rows"][d] = quotes(d, [m for m in ms if num(m["volume_fp"]) > 0])
            x = float(np.median([num(m["expiration_value"]) for m in ms]))
            L["prints"][s][d] = None if math.isnan(x) else x
            settle(L, s, d, {m["ticker"]: float(m["settlement_value_dollars"]) for m in ms})


def quotes(day: str, ms: list[dict[str, Any]]) -> dict[str, list[list[float]]]:
    """The model's rows of one settled petrol day, from the hourly bid and ask at the five decisions."""
    t0, out = five(day), {}
    got = candles([m["ticker"] for m in ms], t0 - 12 * 3600, t0 - 3 * 3600)
    for h in HOURS.values():
        rows = [(got.get(m["ticker"], {}).get(t0 - h * 3600), m["result"] == "yes") for m in ms]
        out[str(h)] = [[round(100 * (q[0] + q[1]), 4), int(yes)] for q, yes in rows if q and usable(q[0], q[1])]
    return out


def settle(L: dict[str, Any], s: str, day: str, pays: dict[str, float]) -> None:
    for b in [b for b in L["lots"] if b["s"] == s and b["day"] == day]:
        if b["t"] not in pays:
            raise RuntimeError(f"no result for {b['t']}")
        back = b["n"] * (pays[b["t"]] if b["side"] == "yes" else 1 - pays[b["t"]])
        pnl = back - b["cost"]
        L["acc"][b["acc"]] += pnl
        L["lots"].remove(b)
        L["closed"] += 1
        L["won"] += pnl > 0
        L["trades"] = [*L["trades"], b | {"back": round(back, 4), "pnl": round(pnl, 4)}][-500:]
    L["equity"] = sum(L["acc"].values())


def book_days(L: dict[str, Any], now: float) -> None:
    """One row a price day once both results are in and its bets are paid, then the stop rule."""
    while d := L["next_day"]:
        out = all(d in L["prints"][s] for s in SERIES) or now > five(d) + 2 * 86_400
        if not out or five(d) + 7 * 3600 > now or any(b["day"] <= d for b in L["lots"]):
            return
        done, runs = [b for b in L["trades"] if b["day"] == d], [r for r in L["log"] if r["day"] == d]
        before = L["days"][-1]["equity"] if L["days"] else EQUITY0
        staked, fees, pnl = (sum(b[k] for b in done) for k in ("cost", "fee", "pnl"))
        L["days"].append({"day": d, "t": now, "equity": round(before + pnl, 4), "ret_pct": round(100 * pnl / before, 4),
                          "price": round(pnl + fees, 2), "funding": 0.0, "cost": round(fees, 2),
                          "longs": sum(b["side"] == "yes" for b in done), "shorts": sum(b["side"] == "no" for b in done),
                          "gross": round(staked / before, 4), "net": 0.0, "bets": len(done), "staked": round(staked, 2),
                          "checks": len(runs), "missed": len(HOURS) - len(runs)})
        L["peak"], L["next_day"] = max(L["peak"], L["days"][-1]["equity"]), ahead(d, 1)
        if not L["killed"] and L["days"][-1]["equity"] <= L["peak"] * (1 - HALT / 100):
            L["killed"] = now


def slot(now: float) -> tuple[int, int, str] | None:
    """(the hour's start, hours left, the price's day) while `now` is inside a decision's hour."""
    ts = int(now // 3600 * 3600)
    h = HOURS.get(ts % 86_400 // 3600)
    if h is None or now - ts < AFTER:
        return None
    return ts, h, datetime.fromtimestamp(ts + h * 3600, UTC).date().isoformat()


def look(L: dict[str, Any], ts: int, h: int, day: str, give_up: bool) -> tuple[list[dict[str, Any]], list[str]]:
    """Every strike with a usable quote now: its corrected chance and the most the rule may take of it. And what was left out:
    diesel, or a strike whose volume is missing, once `give_up` says the hour is half gone. Petrol is never left out."""
    if not get("exchange/status")["trading_active"]:
        raise RuntimeError("Kalshi is not trading")
    w, lines, absent = weights(h, day, known(L, PETROL), config()["rows"] | L["rows"]), [], []
    for s in SERIES:
        ms = [m for m in markets(series_ticker=s, status="open") if day_of(m["event_ticker"]) == day]
        u = echoes(known(L, s)).get(pd.Timestamp(day), math.nan)
        if not ms or math.isnan(u):
            if s == PETROL or not give_up:
                raise RuntimeError(f"{s}: " + (f"the price of {ahead(day, -1)} is not out yet" if ms else f"nothing listed for {day}"))
            absent.append(s)
            continue
        # the reviewed quotes hold only strikes that traded
        ms = [m for m in ms if num(m["volume_fp"]) > 0 and usable(num(m["yes_bid_dollars"]), num(m["yes_ask_dollars"]))]
        opened = min((int(datetime.fromisoformat(m["open_time"]).timestamp()) for m in ms), default=ts)
        hour = candles([m["ticker"] for m in ms], opened, ts + 3600)
        read = [m for m in ms if ts in hour.get(m["ticker"], {})]
        # Kalshi leaves out an hour without a trade or a new quote, and so did the reviewed data. It is only late when the hours
        # that are there do not add up to the contracts traded so far.
        late = [m["ticker"] for m in ms if m not in read
                and sum(c[2] for c in hour.get(m["ticker"], {}).values()) < num(m["volume_fp"]) - 0.005]
        if late and not give_up:
            raise RuntimeError(f"{s}: the last hour's volume is not out yet")
        absent += late
        for m in read:
            bid, ask, vol = num(m["yes_bid_dollars"]), num(m["yes_ask_dollars"]), hour[m["ticker"]][ts][2]
            mid = np.array([(bid + ask) / 2])
            P = float(1 / (1 + np.exp(-features(mid, np.array([u])) @ w))[0])
            lines.append({"t": m["ticker"], "s": s, "bid": bid, "ask": ask, "P": P, "vol": vol,
                          "shown_yes": num(m["yes_ask_size_fp"]), "shown_no": num(m["yes_bid_size_fp"])})
    return lines, absent


def decide(L: dict[str, Any], now: float, ts: int, h: int, day: str) -> None:
    lines, absent = look(L, ts, h, day, now - ts > GIVE_UP)
    new = []
    for e in EDGES:
        acc, took = f"{h}|{e}", {(b["t"], b["side"]): b["n"] for b in new}  # the other setting's bets use up the shown size
        for x in lines:
            for side in ("yes", "no"):
                x[f"max_{side}"] = min(HOUR_SHARE * x["vol"], x[f"shown_{side}"] - took.get((x["t"], side), 0.0))
        for b in bets(lines, e, L["acc"][acc]):
            cost, charge = paid(b["n"], b["p"])
            P = next(x["P"] for x in lines if x["t"] == b["t"])
            new.append({"t": b["t"], "s": b["t"].split("-")[0], "day": day, "h": h, "acc": acc, "side": b["side"], "n": b["n"], "p": b["p"],
                        "chance": round(P if b["side"] == "yes" else 1 - P, 4), "cost": round(cost, 4), "fee": round(charge, 4),
                        "opened": now})
    L["lots"] += new
    L["since"], L["last"], L["next_day"] = L["since"] or now, now, L["next_day"] or day
    L["log"] = [*L["log"], {"t": now, "day": day, "h": h, "late_min": round((now - ts) / 60, 1), "strikes": len(lines), "bets": len(new),
                            "staked": round(sum(b["cost"] for b in new), 2), "absent": absent}][-200:]


def tick(now: float | None = None) -> None:
    """The bot loop's one guarded call: results every 15 minutes from 12:00 UTC until they are in, and the five decisions."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        at = None if L["killed"] else slot(now)
        at = at if at and at[0] > L["slot"] and now >= L["next_try"] else None
        read = now >= L["next_look"] and (L["lots"] or not L["killed"]) and any(waiting(L, s, now) for s in SERIES)
        if not (at or read) or bot.lid_closed():
            return
        try:
            new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
            if read or any(waiting(L, s, now) for s in SERIES):
                update(new, now)
                book_days(new, now)
                new["next_look"] = now + LOOK
            late = sorted({b["t"] for b in new["lots"] if now > five(b["day"]) + 2 * 86_400})
            new["error"] = f"no result yet for {', '.join(late)[:120]}" if late else None
            L = copy.deepcopy(new)
            if at and not new["killed"]:
                decide(new, now, *at)
                new["slot"], new["next_try"], L = at[0], 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("pump echo paper job failed")
            L["error"] = f"{type(e).__name__}: {str(e)[:150]}"
            L["next_try"], L["next_look"] = now + RETRY, max(L["next_look"], now + RETRY)
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API. The fields of flow_book.status on a 5,000 dollar account, plus the checks and the closed bets. No network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    eq = np.array([EQUITY0] + [d["equity"] for d in L["days"]])
    sign = {"yes": 1, "no": -1}
    return fb.status(FILE, RULE, TESTED) | {
        "tier": "MOONSHOT", "venue": "us", "currency": "USD", "halt_pct": HALT, "note": NOTE, "equity": round(L["equity"], 2),
        "return_pct": round(100 * (L["equity"] / EQUITY0 - 1), 3),
        "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3),
        "positions": [{"symbol": f"KALSHI:{b['t']}", "side": "long" if b["side"] == "yes" else "short", "bet": b["side"].upper(),
                       "qty": sign[b["side"]] * b["n"], "price": b["p"], "entry": b["p"], "chance": b["chance"], "opened": b["opened"],
                       "weight": round(sign[b["side"]] * b["cost"] / L["equity"], 5)} for b in L["lots"]],
        "best": [], "worst": [], "log": L["log"][-50:][::-1], "trades": L["trades"][-50:][::-1], "closed": L["closed"], "won": L["won"],
        "missed": sum(d["missed"] for d in L["days"])}
