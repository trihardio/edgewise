"""Crypto flow book on paper: long the coins being bought that are cheap to hold, short the opposite, hedged (round 17).

The rule is `scripts/research/round17/` (book.py, audit_book.ens; FREEZE_flow_book.md), copied into `weights` and not
changed (tests/test_flow_book.py runs both on the same bars):
- Score, on closed UTC days: percentile rank of the 7-day mean taker-buy share minus that of the 3-day mean funding.
- Long the top fifth, short the bottom fifth, each leg half the book, inverse 30-day volatility inside a leg.
- The average of four books: the 40 and the 80 most traded coins (30-day median volume, at least $2M a day, 30+ days
  old), held 7 and 14 days in overlapping daily tranches. About 1x gross, close to market neutral.
- Costs as tested: taker 0.05% plus 2 bps (majors) or 10 bps of slippage a side, and the real funding.

One rebalance a UTC day, from 00:02, at the price of that moment: a day the Mac slept through is traded late, never
back-filled. It has its own 100,000 USDT account in `flow_book.json`, in the crypto forward-bot folder under the bot's
lock; the paper broker's ledger is not touched and nothing reaches an exchange. Runs only while the crypto bot plays and
the Mac is fully awake. At config/risk.yaml's drawdown_halt_pct from its peak it closes everything and stops.
"""

from __future__ import annotations

import copy
import logging
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import Any

import numpy as np
import pandas as pd
import yaml

from lemma.data.crypto_universe import not_a_coin
from lemma.forwardtest import bot
from lemma.screener.crypto import Binance, _get

log = logging.getLogger(__name__)
RULE, FILE = "crypto-flow-book", "flow_book.json"
TOPS, HOLDS, SLICE = (40, 80), (7, 14), 0.2
MIN_QV, MIN_AGE, MIN_NAMES = 2e6, 30, 15
MAJORS = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
EQUITY0 = 100_000.0
TESTED = {"sharpe": 1.67, "year_pct": 29.2, "max_drawdown_pct": 11.3, "window": "2024-01 to 2026-11"}
AFTER = 120          # seconds past 00:00 UTC: the daily bar is closed and the 00:00 funding is posted
RETRY = 900          # seconds before another try after a failed read
DAYS = 99            # daily bars a coin (Binance charges the least up to 99); the rule needs 45
MIN_COINS = 0.95     # share of the coins that must answer, or the day is tried again
MIN_LISTED = 200     # Binance prices over 800 perps; a list this short is a broken answer
BLANK: dict[str, Any] = {"since": None, "equity": EQUITY0, "peak": EQUITY0, "last": None, "positions": {}, "coins": {},
                         "days": [], "killed": None, "next_try": 0.0, "error": None}


def side_cost(sym: str) -> float:
    return 5e-4 + (2e-4 if sym in MAJORS else 1e-3)


def weights(close: pd.DataFrame, qv: pd.DataFrame, taker: pd.DataFrame, fund: pd.DataFrame) -> pd.DataFrame:
    """Target weights by UTC day x coin. Row d uses days up to and including d and is held from the next 00:00."""
    med = qv.rolling(30, min_periods=15).median()
    age = close.notna().cumsum().where(close.notna())
    inv = 1 / close.pct_change(fill_method=None).rolling(30, min_periods=20).std().clip(lower=0.01)
    t7, f3 = taker.rolling(7, min_periods=5).mean(), fund.rolling(3, min_periods=2).mean()
    books = []
    for top in TOPS:
        u = (med.rank(axis=1, ascending=False) <= top) & (med >= MIN_QV) & (age >= MIN_AGE)
        # the research's own order of sums: scores tie often, and rounding decides which tied coin makes the fifth
        score = ((t7.where(u).rank(axis=1, pct=True) - 0.5) + -1 * (f3.where(u).rank(axis=1, pct=True) - 0.5)).where(u)
        rk = score.rank(axis=1, pct=True)
        long, short = inv.where(rk > 1 - SLICE), inv.where(rk <= SLICE)
        day = (0.5 * long.div(long.sum(axis=1), axis=0).fillna(0) - 0.5 * short.div(short.sum(axis=1), axis=0).fillna(0))
        day = day.mul((score.notna().sum(axis=1) >= MIN_NAMES).astype(float), axis=0)
        books += [day.rolling(h, min_periods=1).mean() for h in HOLDS]
    return sum(books) / len(books)


# ── Binance public data ──
def coins() -> list[str]:
    syms = Binance().perps()
    bases = {s[:-4] for s in syms}
    return [s for s in syms if not not_a_coin(s[:-4], bases)]


def _many(fn: Any, syms: list[str]) -> dict[str, Any]:
    def one(s: str) -> Any:
        try:
            return fn(s)
        except Exception as e:  # noqa: BLE001 - one coin failing is counted by the caller
            log.warning("flow book: %s not read (%s)", s, type(e).__name__)
            return None

    with ThreadPoolExecutor(8) as ex:
        return {s: r for s, r in zip(syms, ex.map(one, syms), strict=True) if r is not None}


def _klines(sym: str, days: int = DAYS) -> list[list[Any]]:
    return _get(f"{Binance.base}/fapi/v1/klines", symbol=sym, interval="1d", limit=days)


def _funding(sym: str, start_ms: int) -> list[dict[str, Any]]:
    return _get(f"{Binance.base}/fapi/v1/fundingRate", symbol=sym, startTime=start_ms, limit=1000)


def paid(held: list[str], since: float, now: float) -> dict[str, list[dict[str, Any]]]:
    """Every funding stamp of the held coins from `since` to `now`, read for the whole market in pages of 1,000.

    About 3 requests a day of history. One request a coin and book would near Binance's 500 per 5 minutes now that many books share it."""
    a, end, got = int(since * 1000), int(now * 1000), {}
    while held:
        rows = _get(f"{Binance.base}/fapi/v1/fundingRate", startTime=a, endTime=end, limit=1000)
        times = [r["fundingTime"] for r in rows]
        if times != sorted(times) or (len(rows) == 1000 and times[-1] <= a):
            raise RuntimeError("funding pages came back out of order")
        got |= {(r["symbol"], r["fundingTime"]): r for r in rows}
        if len(rows) < 1000:
            break
        a = times[-1]  # the next page starts inside this stamp: the keys drop the repeats
    if held and not got and end - int(since * 1000) > 9 * 3_600_000:
        raise RuntimeError("no funding read")
    out: dict[str, list[dict[str, Any]]] = {s: [] for s in held}
    for (s, _), r in got.items():
        if s in out:
            out[s].append(r)
    return out


def prices() -> dict[str, float]:
    """The last price of every perp. A coin without one counts as delisted and is closed, so a cut-off list must fail here."""
    px = {r["symbol"]: float(r["price"]) for r in _get(f"{Binance.base}/fapi/v1/ticker/price")}
    if len(px) < MIN_LISTED:
        raise RuntimeError(f"Binance gave only {len(px)} prices")
    return px


def bars(syms: list[str], today: pd.Timestamp, days: int = DAYS,
         need: float = MIN_COINS) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Close, quote volume and taker-buy share by UTC day, closed days only."""
    raw = _many(lambda s: _klines(s, days), syms)
    if len(raw) < need * len(syms):
        raise RuntimeError(f"only {len(raw)} of {len(syms)} coins answered")
    close, qv, taker = {}, {}, {}
    for s, rows in raw.items():
        i = pd.DatetimeIndex(pd.to_datetime([r[0] for r in rows], unit="ms", utc=True))
        q = pd.Series([float(r[7]) for r in rows], i)
        close[s], qv[s] = pd.Series([float(r[4]) for r in rows], i), q
        taker[s] = pd.Series([float(r[10]) for r in rows], i) / q.where(q > 0)
    frame = lambda d: pd.DataFrame(d).sort_index()[lambda x: x.index < today]
    close, qv, taker = frame(close), frame(qv), frame(taker)
    if close.index[-1] != today - pd.Timedelta(days=1):
        raise RuntimeError(f"last closed day is {close.index[-1].date()}")
    return close, qv, taker


def target(now: float) -> pd.Series:
    """Today's target weights, from days closed before today's 00:00 UTC."""
    today = pd.Timestamp(now, unit="s", tz="UTC").floor("D")
    close, qv, taker = bars(coins(), today)
    # funding only for coins the largest universe held in the tranche window (Binance allows 500 of these per 5 minutes)
    rank = qv.rolling(30, min_periods=15).median().rank(axis=1, ascending=False).tail(max(HOLDS))
    need = list(rank.columns[(rank <= max(TOPS)).any()])
    start = today - pd.Timedelta(days=max(HOLDS) + 4)
    got = _many(lambda s: _funding(s, int(start.timestamp() * 1000)), need)
    if len(got) < MIN_COINS * len(need):
        raise RuntimeError(f"funding: only {len(got)} of {len(need)} coins answered")
    fund = {}
    for s, rows in got.items():
        f = pd.Series([float(r["fundingRate"]) for r in rows],
                      pd.DatetimeIndex(pd.to_datetime([r["fundingTime"] for r in rows], unit="ms", utc=True)).floor("D"))
        fund[s] = f.groupby(level=0).sum()
    fu = pd.DataFrame(fund).reindex(index=close.index, columns=close.columns)
    w = weights(close, qv, taker, fu).iloc[-1]
    return w[w.abs() > 1e-9]


# ── the account ──
def settle(L: dict[str, Any], px: dict[str, float], stamps: dict[str, list[dict[str, Any]]], now: float) -> dict[str, float]:
    """Mark every position to `px` and book the funding stamped after the last rebalance, up to now."""
    out = {"price": 0.0, "funding": 0.0}
    for s, p in L["positions"].items():
        new = px.get(s, p["price"])  # a coin with no price any more (delisted) keeps its last one, and closes at it
        move = p["qty"] * (new - p["price"])
        paid = sum(p["qty"] * float(r.get("markPrice") or p["price"]) * float(r["fundingRate"])
                   for r in stamps.get(s, []) if L["last"] < r["fundingTime"] / 1000 <= now)
        p["price"] = new
        out["price"] += move
        out["funding"] -= paid
        L["coins"][s] = L["coins"].get(s, 0.0) + move - paid
    L["equity"] += out["price"] + out["funding"]
    return out


def priced(names: Any, px: dict[str, float]) -> None:
    """Raise when a coin that still trades has no price: the list came back short. One that stopped trading passes, and `trade_to` leaves
    its part in cash as the tests did. Averages of the past days keep a weight in a dead coin for up to two weeks (LYN, December 2026)."""
    if (lost := set(names) - set(px)) and (lost := sorted(lost & set(coins()))):
        raise RuntimeError(f"no price for {', '.join(lost[:5])}")


def trade_to(L: dict[str, Any], w: pd.Series, px: dict[str, float]) -> float:
    """Move the positions to the target weights of the current equity; returns the cost paid."""
    eq, cost, pos = L["equity"], 0.0, {}
    for s in sorted(set(L["positions"]) | set(w.index)):
        old = L["positions"].get(s)
        price = px.get(s, old["price"] if old else None)
        if price is None:
            continue
        qty = float(w.get(s, 0.0)) * eq / price if s in px else 0.0
        c = abs(qty - (old["qty"] if old else 0.0)) * price * side_cost(s)
        cost += c
        L["coins"][s] = L["coins"].get(s, 0.0) - c
        if qty:
            pos[s] = {"qty": qty, "price": price, "weight": round(qty * price / eq, 5)}
    L["positions"], L["equity"] = pos, eq - cost
    return cost


def halt_pct() -> float:
    return float(yaml.safe_load((bot.ROOT / "config/risk.yaml").read_text(encoding="utf-8"))["account"]["drawdown_halt_pct"])


def rebalance(L: dict[str, Any], w: pd.Series, px: dict[str, float], stamps: dict[str, list[dict[str, Any]]],
              now: float, judge: int | None = None, halt: float | None = None) -> None:
    """`judge`: from that many paper days on, the book also stops for good while it is at or below its start.
    `halt`: this book's own limit on the fall from its peak, in percent; risk.yaml's when left out."""
    before = L["equity"]
    got = settle(L, px, stamps, now) if L["positions"] else {"price": 0.0, "funding": 0.0}
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - (halt or halt_pct()) / 100) or (
            judge and len(L["days"]) >= judge and L["equity"] <= EQUITY0):
        L["killed"], w = now, w.iloc[:0]
    cost = trade_to(L, w, px)
    held = pd.Series({s: p["weight"] for s, p in L["positions"].items()}, dtype=float)
    L["since"], L["last"] = L["since"] or now, now
    L["days"].append({"day": datetime.fromtimestamp(now, UTC).date().isoformat(), "t": now, "equity": round(L["equity"], 2),
                      "ret_pct": round(100 * (L["equity"] / before - 1), 4), "price": round(got["price"], 2),
                      "funding": round(got["funding"], 2), "cost": round(cost, 2), "longs": int((held > 0).sum()),
                      "shorts": int((held < 0).sum()), "gross": round(float(held.abs().sum()), 4),
                      "net": round(float(held.sum()), 4)})


def due(L: dict[str, Any], now: float) -> bool:
    if L["killed"] or now < L["next_try"] or now % 86_400 < AFTER:
        return False
    return L["last"] is None or int(now // 86_400) > int(L["last"] // 86_400)


def tick(now: float | None = None, file: str = FILE, rule: Callable[[float], pd.Series] | None = None,
         judge: int | None = None, halt: float | None = None) -> None:
    """The bot loop's one guarded call: at most one rebalance a UTC day. trend_book.py passes its own file and rule."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(file, {})
        if not due(L, now) or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            w = (rule or target)(now)
            stamps = paid(list(L["positions"]), L["last"] or now, now)
            rebalance(new, w, prices(), stamps, now, judge, halt)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the bot loop: it is shown and tried again
            log.exception("%s paper job failed", file)
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(file, L)


def status(file: str = FILE, rule: str = RULE, tested: dict[str, Any] = TESTED) -> dict[str, Any]:
    """For the API (GET /api/forward-bot, the crypto `flow_book` block). Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(file, {})
    r = np.array([d["ret_pct"] for d in L["days"][1:]])
    eq = np.array([EQUITY0] + [d["equity"] for d in L["days"]])
    coins_ = sorted(L["coins"].items(), key=lambda kv: kv[1])
    return {"rule": rule, "since": L["since"], "state": "killed" if L["killed"] else "running" if L["since"] else "waiting",
            "error": L["error"], "next_try": L["next_try"], "equity": round(L["equity"], 2), "return_pct": round(100 * (L["equity"] / EQUITY0 - 1), 3),
            "max_drawdown_pct": round(float(100 * (1 - eq / np.maximum.accumulate(eq)).max()), 3),
            "days_up_pct": round(float(100 * (r > 0).mean()), 1) if len(r) else None,
            "tested": tested,
            "positions": [{"symbol": f"BINANCE:{s}.P", "side": "long" if p["qty"] > 0 else "short", **p}
                          for s, p in sorted(L["positions"].items(), key=lambda kv: -abs(kv[1]["weight"]))],
            "best": coins_[::-1][:5], "worst": coins_[:5], "days": L["days"][-90:]}
