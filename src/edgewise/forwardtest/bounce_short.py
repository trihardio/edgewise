"""Failed-bounce short on paper: short weak coins after a bounce runs out, long the same dollars of BTC (round 19, lab
"rescue_crypto").

The rule is the reviewer's rebuild, `scripts/research/round19/review_rescue_crypto/eng.py` with its fixed settings, copied and
not changed (tests/test_bounce_short.py plays its trades again on the same bars):
- Coins: Binance USDT perps ranked 1 to 40 by 30-day median daily volume through yesterday, at least $2M a day, 30 full days old.
  BTC is the hedge, so it is neither ranked nor shorted (the lab did both; the reviewer took it out).
- Signal at each 4-hour close: close under its EMA200, and RSI(14) now under 60 after 60 or more on the bar before.
- Short 2.5% of the account and buy BTC perp for the same 2.5%. 20 slots, biggest coins first, one position a coin.
- Close both legs after 336 hours, or at the hour after an hourly open 50% or more above the entry.
- Costs a side: 0.05% plus 10 bps on coins, 0.05% plus 2 bps on BTC. Real funding on BOTH legs: the lab left out BTC's.

Everything happens at the price of the moment the Mac is awake. The hourly opens it slept through still count for the stop, which
then closes at the price of now. A signal is taken up to 4 hours late, until the next 4-hour close (reviewed: 1 and 4 hours late
change nothing); older ones are counted in `missed` and never entered. Its own 100,000 USDT account in `bounce_short.json`, under
the crypto bot's lock; nothing reaches an exchange. Daily volumes and 4-hour closes are kept in `data/cache/bounce_short/`.
"""

from __future__ import annotations

import copy
import logging
import os
import time
from datetime import UTC, datetime
from typing import Any

import pandas as pd

from edgewise.data import binance_budget
from edgewise.forwardtest import bot
from edgewise.forwardtest import flow_book as fb
from edgewise.screener.crypto import Binance, _get

log = logging.getLogger(__name__)
RULE, FILE = "crypto-failed-bounce-short", "bounce_short.json"
LEVEL, EMA, TOP, HOLD, SLOTS, SHARE, STOP = 60, 200, 40, 336, 20, 0.025, 0.5
COIN_COST, BTC_COST = 1.5e-3, 7e-4
MIN_QV, MIN_DAYS = 2e6, 30
HALT = 36.0          # percent under the peak: 1.25 x the reviewer's worst fall of 28.4%; frozen 2026-12-22, it then stops for good
LAG = 120            # seconds an hour's first candle and funding stamp get to be posted
RETRY = 300
BARS = 1000          # 4-hour closes a coin: the EMA then weighs what came before by under 0.01%
DAYS = 40            # daily volumes a coin: the 30 of the median and the days of a signal the Mac slept through
HOUR_MS = 3_600_000
BTC = "BTCUSDT"
CACHE = bot.ROOT / "data" / "cache" / "bounce_short"
# the reviewer's corrected ROLLING series; before July 2020 it shorts spot coins at an assumed borrow fee (perps only: +13.2%, 0.80)
TESTED = {"sharpe": 0.89, "year_pct": 14.4, "max_drawdown_pct": 28.4, "window": "2019-01 to 2026-12"}
# hour: the last hour looked at; bar: the last 4-hour close used for signals. Both in hours since 1970.
BLANK: dict[str, Any] = fb.BLANK | {"shorts": [], "trades": [], "hour": None, "bar": None, "missed": 0, "funding": 0.0, "cost": 0.0}


# ── the rule ──
def ranks(qv: pd.DataFrame) -> pd.DataFrame:
    """Volume rank by UTC day x coin for the day AFTER the row: row d uses the 30 full days up to and including d."""
    med = qv.drop(columns=BTC, errors="ignore").rolling(MIN_DAYS, min_periods=MIN_DAYS).median()
    return med.where(med >= MIN_QV).rank(axis=1, ascending=False)


def fires(close: pd.Series) -> pd.Series:
    """True on each 4-hour bar that is a signal. Wilder RSI and an EMA from the first close, not used before they are warm."""
    s = close.astype(float).ffill()
    d, wilder = s.diff(), {"alpha": 1 / 14, "adjust": False, "min_periods": 14}
    up, down = d.clip(lower=0).ewm(**wilder).mean(), (-d.clip(upper=0)).ewm(**wilder).mean()
    rsi = 100 - 100 / (1 + up / down.replace(0, 1e-12))
    return (s < s.ewm(span=EMA, adjust=False, min_periods=EMA).mean()) & (rsi < LEVEL) & (rsi.shift(1) >= LEVEL)


def signals(closes: dict[str, pd.Series], rank: pd.DataFrame, hour: int) -> list[tuple[str, float]]:
    """(coin, rank), biggest first, for the 4-hour bars that closed at `hour`. closes: by coin, indexed by the bar's first hour."""
    today = rank.loc[pd.Timestamp((hour // 24 - 1) * 86_400, unit="s", tz="UTC")]
    got = [(s, float(r)) for s, r in today[today <= TOP].items() if s in closes and fires(closes[s].loc[:hour - 4]).get(hour - 4, False)]
    return sorted(got, key=lambda x: x[1])


# ── public data ──
def _save(d: pd.DataFrame, name: str) -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = CACHE / f"{name}.{os.getpid()}.tmp"
    d.to_parquet(tmp)
    os.replace(tmp, CACHE / name)


def _bulk(sym: str, days: int) -> list[list[Any]]:
    with binance_budget.bulk():  # waits for room: the other daily books read at the same time
        return fb._klines(sym, days)


def volumes(today: pd.Timestamp) -> pd.DataFrame:
    """Quote volume by closed UTC day x coin, without BTC, right for every coin that can rank in the top TOP. A coin whose median
    would stay under the 40th even if every day not read yet had endless volume is not asked for: about 45 requests a day
    and 440 every second week, not 510 a day."""
    path, yesterday = CACHE / "qv.parquet", today - pd.Timedelta(days=1)
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame(index=pd.DatetimeIndex([], tz="UTC"))
    if len(known) and known.index[-1] == yesterday:
        return known
    syms = [s for s in fb.coins() if s != BTC]
    qv = known.reindex(index=pd.date_range(end=yesterday, periods=DAYS), columns=syms).astype(float)
    hole = qv.isna() & (qv.notna().cumsum() > 0)
    median = lambda x: qv.where(~hole, x).rolling(MIN_DAYS, min_periods=MIN_DAYS).median()
    least = median(0.0).apply(lambda r: r.nlargest(TOP).min(), axis=1).clip(lower=MIN_QV)
    maybe = median(1e18).ge(least, axis=0) & hole.cummax()
    ask = [s for s in syms if qv[s].isna().all() or maybe[s].any()]
    got = fb._many(lambda s: _bulk(s, DAYS + 1), ask)
    if len(got) < len(ask):
        raise RuntimeError(f"daily volume of {len(ask) - len(got)} of {len(ask)} coins not read")
    new = {s: pd.Series([float(r[7]) for r in rows], pd.to_datetime([r[0] for r in rows], unit="ms", utc=True)).reindex(qv.index)
           for s, rows in got.items()}
    late = [s for s, x in new.items() if x.notna().any() and pd.isna(x.iloc[-1])]
    if len(late) > 0.02 * len(ask):
        raise RuntimeError(f"yesterday's daily bar is not out for {len(late)} coins")
    qv = pd.concat([qv.drop(columns=list(new)), pd.DataFrame(new, index=qv.index)], axis=1)
    _save(qv, "qv.parquet")
    return qv


def four_hour(syms: list[str], hour: int) -> dict[str, pd.Series]:
    """4-hour closes up to the bar that closed at `hour`, from the cache plus what is missing in it."""
    path = CACHE / "close_4h.parquet"
    known = pd.read_parquet(path) if path.exists() else pd.DataFrame({"sym": [], "hour": [], "close": []})
    last = known.groupby("sym")["hour"].max()
    ask = {s: int(min((hour - 4 - last.get(s, 0)) // 4, BARS - 1)) + 1 for s in syms if last.get(s, 0) < hour - 4}
    got = fb._many(lambda s: _get(f"{Binance.base}/fapi/v1/klines", symbol=s, interval="4h", limit=ask[s]), list(ask))
    rows = [(s, int(r[0]) // HOUR_MS, float(r[4])) for s, bars in got.items() for r in bars
            if last.get(s, 0) < int(r[0]) // HOUR_MS <= hour - 4]
    if rows:
        known = pd.concat([known, pd.DataFrame(rows, columns=["sym", "hour", "close"])], ignore_index=True)
        known = known.sort_values(["sym", "hour"]).groupby("sym").tail(BARS + 6)
        _save(known, "close_4h.parquet")
    out = {s: g.set_index("hour")["close"] for s, g in known[known["sym"].isin(syms)].groupby("sym")}
    if late := [s for s in syms if s not in out or out[s].index[-1] != hour - 4]:
        raise RuntimeError(f"the last 4-hour bar is missing for {', '.join(late[:5])}")
    return {s: x.reindex(range(int(x.index[0]), hour, 4)) for s, x in out.items()}


def opens(syms: list[str], first: int, hour: int) -> dict[str, dict[int, float]]:
    """Hourly opens from hour `first` to `hour`, by coin."""
    got = fb._many(lambda s: _get(f"{Binance.base}/fapi/v1/klines", symbol=s, interval="1h", startTime=first * HOUR_MS,
                                  limit=min(hour - first + 1, 1000)), syms)
    return {s: {int(r[0]) // HOUR_MS: float(r[1]) for r in rows if int(r[0]) // HOUR_MS <= hour} for s, rows in got.items()}


# ── the account ──
def mark(L: dict[str, Any], p: dict[str, Any], px: dict[str, float], stamps: dict[str, list[dict[str, Any]]], now: float) -> None:
    """Value both legs at the price of now and book the funding stamped since the last look. A short receives a positive rate."""
    x, y = px.get(p["sym"], p["price"]), px[BTC]
    since = max(p["opened"], L["last"] or 0.0)
    due = lambda s, units, price: sum(units * float(r.get("markPrice") or price) * float(r["fundingRate"])
                                      for r in stamps.get(s, []) if since < r["fundingTime"] / 1000 <= now)
    paid = due(p["sym"], p["qty"], x) - due(BTC, p["btc_qty"], y)
    move = -p["qty"] * (x - p["price"]) + p["btc_qty"] * (y - p["btc"])
    p["price"], p["btc"] = x, y
    p["funding"] += paid
    L["funding"] += paid
    book(L, p, move + paid)


def book(L: dict[str, Any], p: dict[str, Any], pnl: float) -> None:
    p["pnl"] += pnl
    L["equity"] += pnl
    L["coins"][p["sym"]] = L["coins"].get(p["sym"], 0.0) + pnl


def charge(L: dict[str, Any], p: dict[str, Any]) -> None:
    c = p["qty"] * p["price"] * COIN_COST + p["btc_qty"] * p["btc"] * BTC_COST
    p["cost"] += c
    L["cost"] += c
    book(L, p, -c)


def close(L: dict[str, Any], p: dict[str, Any], now: float, why: str) -> None:
    """Close both legs at the price they were last marked at."""
    charge(L, p)
    L["shorts"].remove(p)
    L["trades"].append({"symbol": f"BINANCE:{p['sym']}.P", "opened": p["opened"], "closed": now, "why": why, "late_h": p["late_h"],
                        "entry": p["entry"], "exit": p["price"], "rank": p["rank"], "pnl": round(p["pnl"], 2),
                        "pnl_pct": round(100 * p["pnl"] / p["size"], 3), "funding": round(p["funding"], 2), "cost": round(p["cost"], 2)})


def look(L: dict[str, Any], hour: int, px: dict[str, float], hourly: dict[str, dict[int, float]],
         stamps: dict[str, list[dict[str, Any]]], gone: set[str], now: float) -> None:
    """Mark every pair, then close what is due. A stop seen at one hourly open closes at the next hour, so one seen only at the
    newest open waits; one that came up while the Mac slept closes now."""
    for p in list(L["shorts"]):
        mark(L, p, px, stamps, now)
        if p["stop_hour"] is None:
            p["stop_hour"] = next((h for h, o in sorted(hourly.get(p["sym"], {}).items())
                                   if h > p["hour"] and o >= p["entry"] * (1 + STOP)), None)
        why = ("time" if hour >= p["hour"] + HOLD else "stop" if p["stop_hour"] is not None and p["stop_hour"] < hour
               else "delisted" if p["sym"] in gone else None)
        if why:
            close(L, p, now, why)
    L["peak"] = max(L["peak"], L["equity"])
    if L["equity"] <= L["peak"] * (1 - HALT / 100):
        L["killed"] = now
        for p in list(L["shorts"]):
            close(L, p, now, "stop rule")


def enter(L: dict[str, Any], hour: int, bar: int, found: list[tuple[str, float]], px: dict[str, float], now: float) -> None:
    for sym, rank in found:
        if len(L["shorts"]) >= SLOTS or sym in {p["sym"] for p in L["shorts"]} or sym not in px:
            continue
        size = SHARE * L["equity"]
        p = {"sym": sym, "rank": rank, "hour": hour, "opened": now, "late_h": round(now / 3600 - bar, 2), "size": size,
             "entry": px[sym], "price": px[sym], "btc_entry": px[BTC], "btc": px[BTC], "qty": size / px[sym],
             "btc_qty": size / px[BTC], "stop_hour": None, "pnl": 0.0, "funding": 0.0, "cost": 0.0}
        L["shorts"].append(p)
        charge(L, p)


def record(L: dict[str, Any], now: float) -> None:
    """One line a UTC day, at its first look."""
    day = datetime.fromtimestamp(now, UTC).date().isoformat()
    if L["days"] and L["days"][-1]["day"] == day:
        return
    before = L["days"][-1]["equity"] if L["days"] else fb.EQUITY0
    short = sum(p["qty"] * p["price"] for p in L["shorts"]) / L["equity"]
    long = sum(p["btc_qty"] * p["btc"] for p in L["shorts"]) / L["equity"]
    L["days"].append({"day": day, "t": now, "equity": round(L["equity"], 2), "ret_pct": round(100 * (L["equity"] / before - 1), 4),
                      "price": round(L["equity"] - before - L["funding"] + L["cost"], 2), "funding": round(L["funding"], 2),
                      "cost": round(L["cost"], 2), "longs": int(bool(L["shorts"])), "shorts": len(L["shorts"]),
                      "gross": round(long + short, 4), "net": round(long - short, 4)})
    L["funding"] = L["cost"] = 0.0


def run(L: dict[str, Any], hour: int, now: float) -> None:
    """One look at `hour`, and new shorts when a 4-hour bar has closed since the last one."""
    bar, found = hour // 4 * 4, []
    if L["bar"] is None or bar > L["bar"]:
        first = bar if L["bar"] is None else max(L["bar"] + 4, bar - (DAYS - MIN_DAYS - 1) * 24)
        rank = ranks(volumes(pd.Timestamp(now, unit="s", tz="UTC").floor("D")))
        bars = range(first, bar + 1, 4)
        days = rank.loc[[pd.Timestamp((b // 24 - 1) * 86_400, unit="s", tz="UTC") for b in bars]]
        closes = four_hour(sorted(days.columns[(days <= TOP).any()]), bar)
        found = signals(closes, rank, bar)
        L["missed"] += sum(len(signals(closes, rank, b)) for b in bars if b < bar)
    held, hourly, gone = [p["sym"] for p in L["shorts"]], {}, set()
    if held:
        hourly = opens(held, L["hour"] + 1, hour)
        if late := {s for s in held if hour not in hourly.get(s, {})}:
            gone = late - set(fb.coins())
            if late - gone:
                raise RuntimeError(f"hourly candles not read: {', '.join(sorted(late - gone))}")
    stamps = fb.paid([*held, BTC], L["last"], now) if held else {}
    px = fb.prices()
    look(L, hour, px, hourly, stamps, gone, now)
    if not L["killed"]:
        enter(L, hour, bar, found, px, now)
    record(L, now)
    L["since"], L["last"], L["hour"], L["bar"] = L["since"] or now, now, hour, bar


def tick(now: float | None = None) -> None:
    """The loop's one guarded call: a look an hour while shorts are open, and the signals after each 4-hour close."""
    if not bot.settings()["running"]:
        return
    now = time.time() if now is None else now
    with bot._lock() as got:
        if not got:
            return
        L = copy.deepcopy(BLANK) | bot._read(FILE, {})
        hour = int((now - LAG) // 3600)
        due = L["bar"] is None or hour // 4 * 4 > L["bar"] or (L["shorts"] and hour > L["hour"])
        if L["killed"] or now < L["next_try"] or not due or bot.lid_closed():
            return
        new = copy.deepcopy(L)  # a failed read leaves the ledger as it was
        try:
            run(new, hour, now)
            new["error"], new["next_try"], L = None, 0.0, new
        except Exception as e:  # a failed read must not stop the loop: it is shown and tried again
            log.exception("failed-bounce paper job failed")
            L["error"], L["next_try"] = f"{type(e).__name__}: {str(e)[:150]}", now + RETRY
        bot._write(FILE, L)


def status() -> dict[str, Any]:
    """For the API: the fields of flow_book.status, plus the closed trades. Reads the file only: no network."""
    L = copy.deepcopy(BLANK) | bot._read(FILE, {})
    weight = lambda v: round(v / L["equity"], 5)
    held = [{"symbol": f"BINANCE:{p['sym']}.P", "side": "short", "qty": -p["qty"], "price": p["price"],
             "weight": weight(-p["qty"] * p["price"]), "entry": p["entry"], "stop": p["entry"] * (1 + STOP), "opened": p["opened"],
             "closes": (p["hour"] + HOLD) * 3600, "late_h": p["late_h"], "pnl": round(p["pnl"], 2)}
            for p in sorted(L["shorts"], key=lambda p: -p["qty"] * p["price"])]
    if held:
        btc = sum(p["btc_qty"] for p in L["shorts"])
        held.insert(0, {"symbol": f"BINANCE:{BTC}.P", "side": "long", "qty": btc, "price": L["shorts"][0]["btc"],
                        "weight": weight(btc * L["shorts"][0]["btc"])})
    return fb.status(FILE, RULE, TESTED) | {"positions": held, "trades": L["trades"][-50:][::-1], "closed": len(L["trades"]),
                                            "missed_signals": L["missed"], "halt_pct": HALT, "tier": "MOONSHOT", "venue": "crypto"}
