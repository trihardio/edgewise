"""One paper account for a daily stock book: decide after the close, trade at the next open, on real daily bars.

Each round 19 stock strategy has its own module with a `Book` (its rule, costs, stop rule and tested numbers) and its own ledger
file. Once a session, after the bar is final, `tick` first plays the new sessions against the orders saved before they
opened, then asks the rule for the next orders. Orders are only made while the next session has not opened: when the Mac was
asleep past that open, the day is marked `late` and nothing is ordered.

An order is a dict: `sym`, `at` ("open" or "close" of the next session), and one of
  {"buy": 0.1}   buy for that share of the account (a held name is added to); `max_value` caps the money spent
  {"sell": 1.0}  sell that share of the holding; kept for the next session when nobody could sell
  {"to": 0.35}   hold that share of the account
A buy may carry `stop_dist`: a stop that far under the opening price, live from the first session; `stop_to_open`: an add that
lifts the stop to the opening price of the first buy; `slots`: no new name while that many are held. `why` is shown to Rassam.
"""

from __future__ import annotations

import copy
import logging
import math
import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from datetime import time as clock
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import yaml

from lemma.data.snapshot import idx_limits, idx_tick
from lemma.forwardtest import bot

log = logging.getLogger(__name__)
RETRY = 1800         # seconds before another try after a failed or missing read
VENUE = {            # opening and closing time, and the index whose bars say which days were sessions
    "idx": {"tz": ZoneInfo("Asia/Jakarta"), "open": clock(9), "close": clock(16, 15), "index": "^JKSE", "lot": 100,
            "buy": 0.0015, "sell": 0.0025, "div_tax": 0.10},
    "us": {"tz": ZoneInfo("America/New_York"), "open": clock(9, 30), "close": clock(16), "index": "SPY", "lot": 1,
           "buy": 0.0005, "sell": 0.0005, "div_tax": 0.0}}
BLANK: dict[str, Any] = {"since": None, "last": None, "checked": None, "equity": None, "cash": None, "peak": None,
                         "positions": {}, "orders": [], "made": None, "trades": [], "days": [], "killed": None,
                         "late": 0, "next_try": 0.0, "error": None}
Bars = dict[str, pd.DataFrame]


@dataclass(frozen=True)
class Book:
    rule: str
    file: str
    venue: str                                                    # "idx" or "us"
    decide: Callable[[pd.Timestamp, dict[str, Any]], list[dict[str, Any]]]  # (last closed session, ledger) -> orders
    halt_pct: float                                               # fall from the peak that ends the book for good
    tier: str                                                     # WIN or MOONSHOT, as reviewed
    tested: dict[str, Any]
    equity0: float
    ready: float = 1.5                                            # hours after the close when the rule's data is complete
    slip: Callable[[str, float], float] | None = None             # money a share lost to the spread, one side
    bars: Callable[[list[str], pd.Timestamp], Bars] | None = None
    until: str = "open"                                           # "close": every order is for the close, so later data still counts


def _idx_cfg() -> dict[str, Any]:
    cfg = yaml.safe_load((bot.ROOT / "config/markets.yaml").read_text(encoding="utf-8"))
    return next(v for v in _dicts(cfg) if "auto_rejection" in v and "tick_size_bands" in v)


def _dicts(node: Any) -> Any:
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _dicts(v)


def _last_price(name: str, day: pd.Timestamp) -> float | None:
    """The regular session's last price from Yahoo's quote, when that quote is of this day."""
    import yfinance as yf

    try:
        q = yf.Ticker(name).get_history_metadata()
        when = pd.Timestamp(q["regularMarketTime"], unit="s", tz="UTC").tz_convert(VENUE["us"]["tz"])
        return float(q["regularMarketPrice"]) if when.date() == day.date() else None
    except Exception as e:  # noqa: BLE001 - the hourly price stays
        log.warning("no last price of %s: %s", name, e)
        return None


def _lost_days(raw: pd.DataFrame, download: Callable[..., pd.DataFrame]) -> pd.DataFrame:
    """Yahoo sometimes gives a finished day without its close, or not at all (22 December 2026: ^JKSE and every US name, first the one,
    then the other). The hourly bars rebuild it: their last price is a median of 0.05% and at most 0.4% from the official close, over 70
    names and days. A day without hourly bars was a holiday, or the name did not trade: it stays out.
    On 24 December 2026 the last hour was missing too and SOXL's price before it was 2.9% off: a US day like that closes at Yahoo's quote."""
    end = raw.index.max()
    week = pd.bdate_range(end - pd.Timedelta(days=10), end)
    names = raw.columns.get_level_values(0).unique()
    opened = raw.xs("Open", axis=1, level=1).notna()
    alive = opened.loc[:, opened.reindex(week, fill_value=False).any()]
    gone = week.difference(raw.index[alive.mean(axis=1) > 0.5])  # most, not all: on 22 December one fund still had its bar
    holes = {n: gone.union(week.intersection(raw.index[raw[n]["Open"].notna() & raw[n]["Close"].isna()])) for n in names}
    holes = {n: days for n, days in holes.items() if len(days)}
    if not holes:
        return raw
    hours = download(sorted(holes), start=min(d.min() for d in holes.values()).date(), interval="1h", auto_adjust=False, actions=True,
                     progress=False, group_by="ticker", threads=4)
    raw, fixed = raw.reindex(raw.index.union(gone)), 0
    how = {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum", "Dividends": "sum", "Stock Splits": "sum"}
    for n in [n for n in holes if n in hours.columns.get_level_values(0)]:
        h = hours[n].reindex(columns=list(how)).dropna(subset=["Close"])  # a name without hourly bars comes with fewer columns
        if h.empty:
            continue
        us = not n.endswith((".JK", "JKSE"))
        clocks = h.index.tz_convert(VENUE["us" if us else "idx"]["tz"]).tz_localize(None)
        day = h.groupby(clocks.normalize()).agg(how)
        hour_of_last = pd.Series(clocks, clocks.normalize()).groupby(level=0).max()
        for d in holes[n].intersection(day.index):
            keep = raw.loc[d, n].reindex(list(how))  # what the day itself says comes first
            until = hour_of_last[d]
            # shortcut: the quote knows the newest session only, an older day keeps its hourly price
            if us and pd.isna(keep["Close"]) and until + pd.Timedelta(hours=1) < pd.Timestamp.combine(d.date(), closing("us", d.date())):
                day.loc[d, "Close"] = _last_price(n, d) or day.loc[d, "Close"]
                day.loc[d, "High"], day.loc[d, "Low"] = max(day.loc[d, ["High", "Close"]]), min(day.loc[d, ["Low", "Close"]])
            raw.loc[d, [(n, k) for k in how]] = keep.fillna(day.loc[d]).to_numpy()
            fixed += 1
    if fixed:
        log.warning("Yahoo lost %d recent days of %d names: rebuilt from hourly bars", fixed, len(holes))
    return raw


def yahoo(syms: list[str], start: pd.Timestamp) -> Bars:
    """Daily bars as quoted (splits applied, dividends not), with a `prev` close, a `div` and a `split` column."""
    import yfinance as yf

    raw = yf.download(sorted(set(syms)), start=(start - pd.Timedelta(days=10)).date(), auto_adjust=False, actions=True,
                      progress=False, group_by="ticker", threads=4)
    if len(raw):
        raw = _lost_days(raw, yf.download)
    out: Bars = {}
    for s in set(syms):
        if s not in raw.columns.get_level_values(0):
            continue
        d = raw[s].dropna(subset=["Open", "Close"])
        if len(d):
            d = d.rename(columns={"Dividends": "div", "Stock Splits": "split"}).rename(columns=str.lower)
            d.index = pd.DatetimeIndex(d.index).tz_localize(None).normalize()
            if "adj close" in d:  # hourly bars have none, so a rebuilt day takes the next day's ratio, less a dividend paid that day
                ratio = d["adj close"] / d["close"]
                after = ratio.shift(-1) * (1 - d["div"].shift(-1) / d["close"])
                d["adj close"] = d["adj close"].fillna(d["close"] * after.fillna(1.0))
            out[s] = d.assign(prev=d["close"].shift(1))
    return out


def was_session(day: pd.Timestamp) -> bool:
    """Did Jakarta trade that day, by the exchange's own daily summary: from the brief's file, or else asked."""
    from lemma.brief import data  # late: the brief is only needed for a lost day

    saved = pd.read_parquet(data.CACHE / "idx_official.parquet", columns=["date"], filters=[("date", "==", day)])
    return bool(len(saved) or data._official("GetStockSummary", day))


def mend(index: pd.DataFrame, since: pd.Timestamp, due: pd.Timestamp) -> pd.DataFrame:
    """Yahoo loses a day of ^JKSE now and then (22 December 2026) and the accounts would skip that session: it comes back, without values."""
    lost = [d for d in pd.bdate_range(since + pd.Timedelta(days=1), due).difference(index.index) if was_session(d)]
    return index.reindex(index.index.union(lost)) if lost else index


# ── the account ──
def _sell(b: Book, L: dict[str, Any], s: str, qty: float, price: float, day: str, why: str) -> None:
    p, v = L["positions"][s], VENUE[b.venue]
    price = max(0.0, price - _slip(b, s, price))
    money = qty * price * (1 - v["sell"])
    L["cash"] += money
    p["got"] += money
    p["qty"] -= qty
    if p["qty"] < 1e-9:
        L["trades"].append({"sym": s, "opened": p["day"], "closed": day, "exit": round(price, 4), "entry": p["entry"],
                            "pnl": round(p["got"] - p["paid"], 2), "ret_pct": round(100 * (p["got"] / p["paid"] - 1), 2),
                            "why": why})
        del L["positions"][s]


def _buy(b: Book, L: dict[str, Any], s: str, money: float, price: float, day: str) -> float:
    v = VENUE[b.venue]
    price += _slip(b, s, price)
    lot = v["lot"]
    qty = math.floor(min(money, L["cash"]) / (price * (1 + v["buy"])) / lot + 1e-9) * lot
    if qty <= 0:
        return 0.0
    paid = qty * price * (1 + v["buy"])
    L["cash"] -= paid
    p = L["positions"].setdefault(s, {"qty": 0.0, "paid": 0.0, "got": 0.0, "day": day, "stop": None})
    p["qty"] += qty
    p["paid"] += paid
    p["entry"] = round(p["paid"] / p["qty"], 4) if not p["got"] else p["entry"]
    p["price"] = price
    return qty


def _slip(b: Book, s: str, price: float) -> float:
    if b.slip:
        return b.slip(s, price)
    return idx_tick(price, _idx_cfg()["tick_size_bands"]) if b.venue == "idx" else 0.0


def _locked(b: Book, bar: pd.Series, side: str, day: str) -> bool:
    """IDX only: nobody sells at the opening limit up, nobody buys on a day stuck at the limit down."""
    if not bar["volume"] > 0:
        return True
    if b.venue != "idx" or not np.isfinite(bar["prev"]):
        return False
    lim = idx_limits(float(bar["prev"]), _idx_cfg(), day)
    return bar["open"] >= lim["ara"] if side == "buy" else bar["high"] == bar["low"] and bar["close"] <= lim["arb"]


def _fill(b: Book, L: dict[str, Any], bars: dict[str, pd.Series], at: str, day: str) -> None:
    """Fill the saved orders of this auction, sales first. Buys that cannot fill lapse, sales wait."""
    todo, wait, eq = [o for o in L["orders"] if o["at"] == at], [o for o in L["orders"] if o["at"] != at], L["equity"]
    jobs = []
    worth = L["cash"] + sum(p["qty"] * (float(bars[s][at]) if s in bars and np.isfinite(bars[s][at]) else p["price"])
                            for s, p in L["positions"].items())  # at this auction's own prices: a "to" is a share of that
    for o in todo:
        held = L["positions"].get(o["sym"], {}).get("qty", 0.0)
        bar = bars.get(o["sym"])
        px = float(bar[at]) if bar is not None else math.nan
        if "to" in o and np.isfinite(px):
            gap = o["to"] * worth - held * px
            o = {k: v for k, v in o.items() if k not in ("buy", "sell")}  # a waiting order still carries the size of its first day
            o |= ({"buy": gap / eq} if gap > 0 else {"sell": min(1.0, -gap / (held * px)) if held else 0.0})
        jobs.append((o, bar, px, held))
    for o, bar, px, held in jobs:
        if "sell" not in o or not held:
            continue
        if bar is None or not np.isfinite(px) or _locked(b, bar, "sell", day):
            wait.append({k: v for k, v in o.items()} | {"waits": True})
            continue
        lot = VENUE[b.venue]["lot"]
        qty = held if o["sell"] >= 1 else math.floor(held * o["sell"] / lot) * lot
        if qty:
            _sell(b, L, o["sym"], qty, px, day, o.get("why", "rule"))
    for o, bar, px, _ in jobs:
        if "buy" not in o or bar is None or not np.isfinite(px) or _locked(b, bar, "buy", day):
            continue
        if o["sym"] not in L["positions"] and len(L["positions"]) >= o.get("slots", math.inf):
            continue  # a sale that could not fill still holds its place
        if _buy(b, L, o["sym"], min(o["buy"] * eq, o.get("max_value", math.inf)), px, day):
            p = L["positions"][o["sym"]]
            p.setdefault("open", px)
            if o.get("stop_dist"):
                p["stop"] = max(p["stop"] or 0.0, px - o["stop_dist"])
            if o.get("stop_to_open"):
                p["stop"] = max(p["stop"] or 0.0, p["open"])
    L["orders"] = wait


def impossible(b: Book, bar: pd.Series, day: str) -> bool:
    """An IDX close under the lower price limit cannot be traded: Yahoo missed a rights issue or a split, or has a bad bar."""
    if b.venue != "idx" or not np.isfinite(bar["prev"]) or bar.get("split", 0) > 0:
        return False
    prev = float(bar["prev"])
    return bar["close"] < min(0.98 * idx_limits(prev, _idx_cfg(), day)["arb"], 0.895 * prev)  # watch-board stocks may fall 10%


def play(b: Book, L: dict[str, Any], bars: dict[str, pd.Series], day: str) -> None:
    """One session on real bars: splits and dividends, the opening orders, stops, the closing orders, the mark."""
    before, v = L["equity"], VENUE[b.venue]
    if bad := [s for s in L["positions"] if s in bars and impossible(b, bars[s], day)]:
        raise RuntimeError(f"{', '.join(bad)} closed under the lower price limit on {day}: a rights issue or a wrong bar")
    for s, p in L["positions"].items():
        bar = bars.get(s)
        if bar is None:
            continue
        if bar.get("split", 0) and bar["split"] > 0:
            p["qty"], p["entry"] = p["qty"] * bar["split"], p["entry"] / bar["split"]
            p["price"] /= bar["split"]
            p["stop"] = p["stop"] / bar["split"] if p["stop"] else None
            p["open"] /= bar["split"]
        if bar.get("div", 0) and bar["div"] > 0:
            got = p["qty"] * float(bar["div"]) * (1 - v["div_tax"])
            L["cash"] += got
            p["got"] += got
    _fill(b, L, bars, "open", day)
    for s in list(L["positions"]):
        p, bar = L["positions"][s], bars.get(s)
        if bar is not None and p["stop"] and bar["low"] <= p["stop"] and not _locked(b, bar, "sell", day):
            _sell(b, L, s, p["qty"], min(float(bar["open"]), p["stop"]), day, "stop")
    _fill(b, L, bars, "close", day)
    for s, p in L["positions"].items():
        if s in bars:
            p["price"] = float(bars[s]["close"])
    L["equity"] = L["cash"] + sum(p["qty"] * p["price"] for p in L["positions"].values())
    for p in L["positions"].values():
        p["weight"] = round(p["qty"] * p["price"] / L["equity"], 4)
    L["peak"], L["last"] = max(L["peak"], L["equity"]), day
    L["days"].append({"day": day, "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                      "names": len(L["positions"]), "invested": round(1 - L["cash"] / L["equity"], 4)})
    if L["equity"] <= L["peak"] * (1 - b.halt_pct / 100) and not L["killed"]:
        L["killed"] = day


# ── the clock ──
def trades(venue: str, day: date) -> bool:
    """Can the exchange be open that day? New York's holidays are known ahead; elsewhere a holiday shows as a day without a bar."""
    from lemma.forwardtest import us_filings  # late: it brings the filing reader along

    return day.weekday() < 5 and (venue != "us" or pd.Timestamp(day) in us_filings.sessions())


def session_due(b: Book, now: float) -> pd.Timestamp:
    """The latest session whose bar and the rule's own data are complete by now."""
    v = VENUE[b.venue]
    d = datetime.fromtimestamp(now, v["tz"])
    day = d.date()
    if d < datetime.combine(day, v["close"], v["tz"]) + timedelta(hours=b.ready):
        day -= timedelta(days=1)
    while not trades(b.venue, day):
        day -= timedelta(days=1)
    return pd.Timestamp(day)


def closing(venue: str, day: date) -> clock:
    """When the exchange closes that day. New York stops at 13:00 before Independence Day and Christmas and after Thanksgiving."""
    early = (day.month, day.day) in ((7, 3), (12, 24)) or (day.month == 11 and day.weekday() == 4 and 23 <= day.day <= 29)
    return clock(13) if venue == "us" and early else VENUE[venue]["close"]


def next_open(b: Book, session: pd.Timestamp) -> float:
    """The last moment for new orders: the next session's open, or 15 minutes before its close for a closing-auction book."""
    v = VENUE[b.venue]
    day = session.date() + timedelta(days=1)
    while not trades(b.venue, day):
        day += timedelta(days=1)
    if b.until == "close":
        return datetime.combine(day, closing(b.venue, day), v["tz"]).timestamp() - 900
    return datetime.combine(day, v["open"], v["tz"]).timestamp()


def advance(b: Book, L: dict[str, Any], now: float) -> None:
    """Play every new session, then make the next orders if the next session has not opened yet."""
    due, index = session_due(b, now), VENUE[b.venue]["index"]
    if L["cash"] is None:
        L["cash"] = L["equity"] = L["peak"] = b.equity0
    names = set(L["positions"]) | {o["sym"] for o in L["orders"]}
    since = pd.Timestamp(L["last"] or L["checked"] or due)
    frames = (b.bars or yahoo)([index, *sorted(names)], since)
    if index not in frames:
        raise RuntimeError("no index bars, so the session list is unknown")
    if b.venue == "idx":
        frames[index] = mend(frames[index], since, due)
    days = frames[index].index
    if L["since"]:
        for d in days[(days > since) & (days <= due)]:
            missing = [s for s in names if s not in frames]
            if len(missing) > 0.2 * max(len(names), 5):
                raise RuntimeError(f"no bars for {', '.join(missing[:5])}")
            play(b, L, {s: f.loc[d] for s, f in frames.items() if d in f.index}, d.date().isoformat())
    opens = next_open(b, due)
    if due not in days:
        if now < opens:
            raise RuntimeError(f"no bar for {due.date()} yet (or a holiday)")
        L["checked"] = due.date().isoformat()  # it was a holiday: the saved orders stay for the next session
        return
    L["checked"] = due.date().isoformat()
    waiting = [o for o in L["orders"] if o.get("waits")]
    L["orders"] = waiting
    if L["killed"]:
        L["orders"] = [{"sym": s, "sell": 1.0, "at": "open", "why": "stop rule"} for s in L["positions"]]
    elif now >= opens:
        L["late"] += 1
    else:
        new = b.decide(due, copy.deepcopy(L))
        if time.time() >= opens and now > time.time() - 86_400:  # the rule itself took past the open
            L["late"] += 1
            return
        L["since"], L["last"] = L["since"] or now, L["last"] or due.date().isoformat()
        L["orders"] = [o for o in waiting if o["sym"] not in {n["sym"] for n in new}] + new
        L["made"] = now


def tick(b: Book, now: float | None = None) -> None:
    """One guarded look. The slow part runs without the lock; the ledger is only written if nobody else moved it."""
    now, market = time.time() if now is None else now, "idx" if b.venue == "idx" else "crypto"
    if not bot.settings(market)["running"]:
        return
    old = copy.deepcopy(BLANK) | bot._read(b.file, {}, market)
    done = L_done(old)
    if done or now < old["next_try"] or old["checked"] == session_due(b, now).date().isoformat() or bot.lid_closed():
        return
    new = copy.deepcopy(old)
    try:
        advance(b, new, now)
        new["error"], new["next_try"] = None, 0.0
    except Exception as e:  # shown on the ledger and tried again; the account stays as it was
        log.exception("%s paper job failed", b.file)
        new = old | {"error": f"{type(e).__name__}: {str(e)[:150]}", "next_try": now + RETRY}
    with bot._lock(market) as got:
        if got and copy.deepcopy(BLANK) | bot._read(b.file, {}, market) == old:
            bot._write(b.file, new, market)


def L_done(L: dict[str, Any]) -> bool:
    """A stopped book is finished once its last holdings are sold."""
    return bool(L["killed"]) and not L["positions"]


def missed(b: Book, L: dict[str, Any]) -> bool:
    """Did its last look come too late to decide? Then the running session has no new orders from it. After a holiday `last`
    is older than `checked`, and nothing was missed."""
    if L["killed"] or L["error"] or not L["late"] or L["last"] not in (None, L["checked"]):
        return False
    v = VENUE[b.venue]
    return (L["made"] or 0) < datetime.combine(date.fromisoformat(L["checked"]), v["close"], v["tz"]).timestamp()


def status(b: Book) -> dict[str, Any]:
    """For the API. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(b.file, {}, "idx" if b.venue == "idx" else "crypto")
    eq = np.array([b.equity0] + [d["equity"] for d in L["days"]])
    won = [t["ret_pct"] > 0 for t in L["trades"]]
    return {"rule": b.rule, "tier": b.tier, "venue": b.venue, "currency": "IDR" if b.venue == "idx" else "USD",
            "since": L["since"], "state": "killed" if L["killed"] else "running" if L["since"] else "waiting",
            "error": L["error"], "next_try": L["next_try"], "late": L["late"], "missed": missed(b, L), "equity": round(L["equity"] or b.equity0, 2), "equity0": b.equity0,
            "return_pct": round(100 * (eq[-1] / b.equity0 - 1), 3), "halt_pct": b.halt_pct,
            "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3),
            "closed": len(won), "win_pct": round(100 * sum(won) / len(won), 1) if won else None, "tested": b.tested,
            "positions": [{"symbol": s, **p} for s, p in sorted(L["positions"].items(), key=lambda kv: -kv[1].get("weight", 0))],
            "orders": L["orders"], "made": L["made"], "trades": L["trades"][-50:], "days": L["days"][-90:]}
