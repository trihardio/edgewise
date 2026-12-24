"""Lemma's own paper broker: orders, fills, positions and an account per market, on free live bars. Paper only.

Nothing here reaches an exchange or a broker. Orders fill against the bars the chart already loads:
- An order is checked only against bars that START at or after it was placed (no fill from a price that printed before).
- Market: fills at the open of the next 1-minute bar (so a market order placed while IDX is shut fills at the next
  session's open, gap included). Limit: fills when a bar trades at or through the limit, at the limit or the better
  open. Stop (breakout entry): fills when a bar trades through the stop, at the stop or the worse open.
- Every position carries a stop-loss, and a take-profit unless its strategy has none. On each bar the stop is checked
  first, so a bar that touches both counts as a loss (the backtest engine's pessimistic rule). On the bar the entry
  filled, only the stop is checked: we cannot know whether the target printed before or after the fill.
- A Screener setup's market order also runs its strategy's own exits (exits.py, D-128), and its stop and target keep
  their planned distances from the fill. Limit plans, orders by hand and older trades have only their stop and target.
- Costs from config/markets.yaml through the backtest engine's Costs: fees per side, slippage on market and stop fills
  (never on limit fills), IDX prices rounded to the tick against the trader, IDX lots of 100, crypto perp funding per
  8 hours held (charged to both sides, the engine's floor).
- Size comes from portfolio.risk.plan (risk % per trade, max position %). No portfolio limits apply to paper trades
  (Rassam, 2026-11-29, D-108): no open-risk, bucket, cluster, daily-loss or drawdown checks, no minimum
  reward:risk and no limit on the margin in use. Each order still passes the other per-trade checks and the account's
  mechanics (IDX and US cash within equity, IDX long only, one position or order per coin or symbol, never stacked), counting open positions AND pending orders. A failing check refuses the order.
- Crypto, forex and commodity orders use leverage (portfolio/leverage.py, D-108): the size and bucket caps count margin,
  the leverage stays within Binance's max for the size (risk.yaml's max for markets Binance does not list), and the
  stop must trigger before the liquidation price. Risk per trade is the same 1% at the stop whatever the leverage.
- Bars: 1m while the oldest open item is under 4 days old, then 5m (yfinance keeps 59 days), then 1h. Coarser bars
  make the stop-first rule bite more often. Fills happen when the account is read (the app polls while the panel is
  open), so a closed laptop catches up on the next read by walking the bars it missed.
- Early exits (early.py, 2026-12-10): a bot trade can close before its stop when a rule in config/screener.yaml
  forward_bot.early decides on a closed bar of its setup that its reason is gone; it closes at the next bar's open with
  reason "early" and a `detail`. Only rules measured to help are listed, and each bot's settings can switch them off.
- Each order keeps the Screener setup it came from (setups.py), and each position its first stop and target and the
  best and worst price since the fill: the forward-test brief (brief.py) reviews trades from these.
- An account's start follows config/screener.yaml: changing it there moves the balance and keeps every trade.

Screener limit orders (`expires`) end unfilled at their time limit, or when the price reaches the target first. Those
and cancelled ones go to `unfilled`, so the brief counts the orders that never traded.

A setup whose strategy enters on a buy stop (`entry.stop`, D-164; wired here by D-165) is a stop order at the plan's
entry, with the strategy's own exits and its stop and target at their planned distances from the fill. It lives the
strategy's `within_bars` trading days after its signal bar's day (`sessions`), counted from the bars themselves, then
ends unfilled as `expired`: no fill, no trade, as in the backtest. When a bar since the signal has already traded
through its price, the backtest's order has filled, so the setup goes in at market instead, unless the price is `late_r`
or more away from it.

shortcut: limit orders fill on a touch (no queue position), and IDX auto-rejection limits (ARA/ARB) are not modelled;
upgrade if forward results diverge from fills seen at the broker.
"""

from __future__ import annotations

import json
import math
import os
import threading
import time
import uuid
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from zoneinfo import ZoneInfo

import yaml

from lemma.backtest import batch
from lemma.backtest.engine import Costs
from lemma.core import fcntl_compat as fcntl  # Windows too (D-203)
from lemma.data.market import CEX, load_ohlcv
from lemma.forwardtest import early, exits, setups
from lemma.portfolio import leverage as levmod
from lemma.portfolio import risk as riskmod
from lemma.screener import scan
from lemma.screener.hunt import _tick, bucket_of, idx_tick, risk_check

ROOT = Path(__file__).resolve().parents[3]
STORE = ROOT / "data" / "portfolio" / "paper.json"
DAY = 86_400
# finest bars per age of the oldest open item; the date-only start reaches one more day back, and yfinance keeps stock
# 1m bars about 6 days and 5m about 58 (Decision Log D-095), so each step stays two days inside its limit
STEPS = ((4 * DAY, "1m", 60), (55 * DAY, "5m", 300), (math.inf, "1h", 3_600))
TYPES = ("market", "limit", "stop")
KEEP_TRADES = 2_000  # about 100 days at 20 trades a day: the forward-test gates need 30


class _LedgerLock:
    """One writer at a time, across processes too: `make api` and the Mac app share the ledger, every read of the
    account saves it, and the forward-testing bot writes on its own. Without this the later save drops the other's orders."""

    def __init__(self, ledger: Path) -> None:
        self._threads = threading.Lock()
        self._path = ledger.with_name(f".{ledger.stem}.lock")

    def __enter__(self) -> None:
        self._threads.acquire()
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._file = self._path.open("w")
            fcntl.flock(self._file, fcntl.LOCK_EX)
        except BaseException:
            self._threads.release()
            raise

    def __exit__(self, *exc: object) -> None:
        self._file.close()  # closing the file releases its lock
        self._threads.release()


_locks: dict[Path, _LedgerLock] = {}


def _locked(ledger: Path) -> _LedgerLock:
    """Each ledger has its own lock: Rassam's own trades (hand.py) never wait for the bots' (D-205)."""
    return _locks.setdefault(ledger, _LedgerLock(ledger))


# ── storage ──────────────────────────────────────────────────
def _blank() -> dict[str, Any]:
    return {"v": 1, "accounts": {}, "orders": [], "positions": [], "trades": [], "unfilled": []}


def load(path: Path = STORE) -> dict[str, Any]:
    if not path.exists():
        return _blank()
    return {**_blank(), **json.loads(path.read_text(encoding="utf-8"))}


def save(state: dict[str, Any], path: Path = STORE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=1), encoding="utf-8")
    os.replace(tmp, path)  # atomic: a crash mid-write never leaves half a ledger


def _start_equity() -> dict[str, float]:
    cfg = yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8")) or {}
    return {m: float(v) for m, v in ((cfg.get("hunter") or {}).get("paper_equity") or {}).items()}


def account(state: dict[str, Any], market: str) -> dict[str, Any]:
    start = _start_equity().get(market)
    if market not in state["accounts"]:
        if not start:
            raise ValueError(f"No paper account for {market}: add it to config/screener.yaml → hunter.paper_equity.")
        state["accounts"][market] = {"start": start, "realized": 0.0, "peak": start}
    a = state["accounts"][market]
    if start and a["start"] != start:  # the balance was changed in the config: a deposit, not a gain or a drawdown
        a["peak"] += start - a["start"]
        a["start"] = start
    return a


# ── costs and prices ─────────────────────────────────────────
def costs(symbol: str, market: str) -> Costs:
    # Costs.from_spec reads only these four fields of a strategy spec
    tier = "majors" if bucket_of(symbol, market) == "crypto_majors" else "alts"
    return Costs.from_spec(SimpleNamespace(costs=None, market=market, raw={"crypto_tier": tier}, symbols=[symbol]))


def slipped(price: float, buy: bool, c: Costs, market: str) -> float:
    """A market or stop fill: slippage against the trader, IDX rounded to the tick against the trader too."""
    px = price * (1 + (c.slippage_bps if buy else -c.slippage_bps) / 10_000)
    return _tick(px, idx_tick(px), down=not buy) if market == "idx" else px


def _around(price: float, side: str, anchor: dict[str, Any], market: str, tight: bool = False) -> tuple[float, float | None]:
    """A setup's stop and target at their planned distances from `price`, as the backtest places them around its fill.
    `tight` (the fill): an IDX stop is rounded towards the price, so it never risks more than the order was sized for."""
    d = 1 if side == "long" else -1
    stop = price - d * anchor["dist"]
    target = None if anchor["target"] is None else price + d * anchor["target"]
    if market == "idx":
        stop = _tick(stop, idx_tick(stop), down=(d == 1) != tight)
        target = None if target is None else _tick(target, idx_tick(target), down=d == 1)
    return stop, target


def _late_r() -> float:
    cfg = yaml.safe_load((ROOT / "config" / "screener.yaml").read_text(encoding="utf-8")) or {}
    return float(cfg["forward_bot"]["late_r"])


def _check_tick(market: str, name: str, price: float) -> None:
    if market == "idx":
        t = idx_tick(price)
        if abs(price / t - round(price / t)) > 1e-9:
            raise ValueError(f"{name} {price:g} is off the IDX tick: prices at this level move in steps of {t:g}.")


# ── bars ─────────────────────────────────────────────────────
def _crypto(symbol: str) -> bool:
    return symbol.partition(":")[0].upper() in CEX


def bars(symbol: str, since: float, now: float) -> tuple[list[tuple[float, float, float, float, float]], int]:
    """Bars (t, open, high, low, close) starting at or after `since`, at the finest timeframe the source still keeps."""
    _, tf, step = next(s for s in STEPS if now - since <= s[0])
    if _crypto(symbol):  # trades around the clock: an hour of margin, so a minute's check asks for ~60 bars, not days
        start = datetime.fromtimestamp(since - 3600 - step, UTC).strftime("%Y-%m-%dT%H:%M:%S")
    else:
        # at least 4 days back: a trade opened on a weekend otherwise asks for no session, which Yahoo answers with an error
        start = datetime.fromtimestamp(min(since - DAY, now - 4 * DAY), UTC).strftime("%Y-%m-%d")
    df = load_ohlcv(symbol, tf, start)
    out = []
    for ts, o, h, lo, c in zip(df.index, df["open"], df["high"], df["low"], df["close"]):
        t = ts.timestamp()
        if t >= since and t <= now and all(math.isfinite(x) for x in (o, h, lo, c)):
            out.append((t, float(o), float(h), float(lo), float(c)))
    return out, step


def last_price(symbol: str, now: float) -> float:
    b, _ = bars(symbol, now - (600 if _crypto(symbol) else 3 * DAY), now)
    if not b:  # a long market holiday: look further back on 5m bars
        b, _ = bars(symbol, now - 20 * DAY, now)
    if not b:
        raise ValueError(f"No recent price for {symbol}.")
    return b[-1][4]


def _closes(ready: dict[str, tuple[float, Any]], now: float) -> dict[str, float]:
    """The last price of each symbol whose newest 1-minute bar is among the ones `_read` just got: the same bar
    `last_price` would ask for again."""
    return {s: v[0][-1][4] for s, (_, v) in ready.items() if not isinstance(v, Exception) and v[1] == 60 and v[0]
            and v[0][-1][0] >= now - (600 if _crypto(s) else 3 * DAY)}


def _each(fn: Callable[[str], Any], symbols: Iterable[str]) -> dict[str, Any]:
    """fn(symbol) for every symbol, or the exception it raised. Coins 8 at a time, as the quotes route reads them (27
    coins: 5.9 s one by one, 0.5 s this way, the same bars); Yahoo's symbols one by one."""
    def safe(s: str) -> Any:
        try:
            return fn(s)
        except Exception as e:  # noqa: BLE001 - network or provider errors: the caller reports them per symbol
            return e

    coins = [s for s in symbols if _crypto(s)]
    with ThreadPoolExecutor(8) as ex:
        out = dict(zip(coins, ex.map(safe, coins), strict=True))
    return out | {s: safe(s) for s in symbols if s not in out}


# ── the fill engine ──────────────────────────────────────────
def _fill_price(o: dict[str, Any], bar: tuple[float, ...], c: Costs) -> float | None:
    _, op, hi, lo, _ = bar
    buy = o["side"] == "long"
    if o["type"] == "market":
        return slipped(op, buy, c, o["market"])
    p = o["price"]
    if o["type"] == "limit":
        if buy and lo <= p:
            return min(p, op)
        if not buy and hi >= p:
            return max(p, op)
        return None
    if buy and hi >= p:  # stop entry
        return slipped(max(p, op), True, c, o["market"])
    if not buy and lo <= p:
        return slipped(min(p, op), False, c, o["market"])
    return None


def _open(state: dict[str, Any], o: dict[str, Any], t: float, price: float, c: Costs) -> dict[str, Any]:
    fee_pct = c.buy_fee_pct if o["side"] == "long" else c.sell_fee_pct
    stop, target, anchor = o["stop"], o["target"], o.get("anchor")
    if anchor:
        stop, target = _around(price, o["side"], anchor, o["market"], tight=True)
        if o["market"] == "idx":  # the fill may sit in a price band with bigger ticks than the order's
            below = price - idx_tick(price)
            stop = min(stop, _tick(below, idx_tick(below), down=True))  # at least one step under the fill, on a valid price
            risk = o["qty"] * abs(o["ref"] - o["stop"])  # what the order was sized for
            if o["qty"] * (price - stop) > risk + 1e-6:
                lots = max(1, math.floor(risk / (price - stop) / c.lot_size + 1e-9))
                o = {**o, "qty": lots * c.lot_size, "lots": lots}
    pos = {"id": o["id"], "symbol": o["symbol"], "market": o["market"], "side": o["side"], "qty": o["qty"],
           "lots": o.get("lots"), "type": o["type"], "entry": price, "entry_fee": o["qty"] * price * fee_pct / 100,
           "opened": t, "fill_bar": t, "cursor": t, "stop": stop, "target": target,
           "risk": o["qty"] * abs(price - stop), "dist": abs(price - stop), "exits": o.get("exits"), "currency": o.get("currency"), "closing": None,
           "high": price, "low": price, "setup": o.get("setup"),
           "init": {"stop": stop, "target": target, "ref": o["ref"], "placed": o["created"]}}
    lev, tr = o.get("leverage") or 1.0, o.get("tier") or {}  # orders from before D-108 carry neither: 1×
    while anchor and lev > 1 and not levmod.stop_before_liquidation(
            o["side"], stop, levmod.liquidation(o["side"], price, o["qty"], lev, tr.get("mmr"), tr.get("cum", 0.0))):
        lev = max(1.0, lev - 1)  # the price moved between the order and the fill, and its levels with it
    pos.update(leverage=lev, margin=o["qty"] * price / lev,
               liquidation=levmod.liquidation(o["side"], price, o["qty"], lev, tr.get("mmr"), tr.get("cum", 0.0)))
    state["positions"].append(pos)
    return pos


def _sold(p: dict[str, Any], t: float, price: float, qty: float, c: Costs) -> tuple[float, float, float]:
    """(profit before the entry fee, exit fee, funding) of closing `qty` at `price`."""
    d = 1 if p["side"] == "long" else -1
    fee = qty * price * (c.sell_fee_pct if d == 1 else c.buy_fee_pct) / 100
    perp = p["market"] == "crypto" and p["symbol"].endswith(".P")
    funding = qty * p["entry"] * c.funding_pct_8h / 100 * (t - p["opened"]) / (8 * 3_600) if perp else 0.0
    return d * qty * (price - p["entry"]) - fee - funding, fee, funding


def _take_part(p: dict[str, Any], t: float, price: float, qty: float, c: Costs) -> None:
    """A partial take-profit. Its profit joins the account when the rest closes, so one trade stays one trade."""
    pnl, fee, funding = _sold(p, t, price, qty, c)
    p.setdefault("qty0", p["qty"])
    p.setdefault("lots0", p["lots"])
    p.setdefault("margin0", p["margin"])
    b = p.setdefault("booked", {"pnl": 0.0, "fee": 0.0, "funding": 0.0})
    b["pnl"], b["fee"], b["funding"] = b["pnl"] + pnl, b["fee"] + fee, b["funding"] + funding
    p.setdefault("parts", []).append({"t": t, "price": price, "qty": qty, "pnl": pnl})
    p["margin"] *= 1 - qty / p["qty"]
    p["qty"] -= qty
    if p["lots"] is not None:
        p["lots"] = round(p["qty"] / c.lot_size)


def _close(state: dict[str, Any], p: dict[str, Any], t: float, price: float, reason: str, c: Costs) -> dict[str, Any]:
    if "high" in p:
        p["high"], p["low"] = max(p["high"], price), min(p["low"], price)
    pnl, exit_fee, funding = _sold(p, t, price, p["qty"], c)
    b = p.get("booked") or {"pnl": 0.0, "fee": 0.0, "funding": 0.0}
    pnl, exit_fee, funding = pnl + b["pnl"] - p["entry_fee"], exit_fee + b["fee"], funding + b["funding"]
    trade = {**{k: v for k, v in p.items() if k not in ("cursor", "fill_bar", "closing", "qty0", "lots0", "margin0", "booked")},
             "qty": p.get("qty0", p["qty"]), "lots": p.get("lots0", p["lots"]),
             **({"margin": p["margin0"]} if "margin0" in p else {}),
             "exit": price, "exit_fee": exit_fee, "funding": funding, "closed": t, "reason": reason, "pnl": pnl,
             "r": pnl / p["risk"] if p["risk"] else None,
             **({"detail": p["early"]["detail"]} if reason == "early" else {})}
    state["positions"].remove(p)
    state["trades"] = (state["trades"] + [trade])[-KEEP_TRADES:]
    acct = account(state, p["market"])
    acct["realized"] += pnl
    acct["peak"] = max(acct["peak"], acct["start"] + acct["realized"])
    return trade


def _track(p: dict[str, Any], bar: tuple[float, ...]) -> None:
    """The best and worst price since the fill. Never from the bar that closed the trade, nor a limit or stop entry's
    fill bar: those prices may have printed outside the trade."""
    if _in_trade(p, bar):
        p["high"], p["low"] = max(p.get("high", p["entry"]), bar[2]), min(p.get("low", p["entry"]), bar[3])


def _in_trade(p: dict[str, Any], bar: tuple[float, ...]) -> bool:
    return bar[0] > p["opened"] or (bar[0] == p["opened"] and p["type"] == "market")


def _strategy_exit(state: dict[str, Any], p: dict[str, Any], t: float, op: float, c: Costs) -> bool:
    """Act on what its strategy's closed bars decided, at the open of the bar starting at `t`. True when it closed."""
    x, d = p["exits"], (1 if p["side"] == "long" else -1)
    while x["todo"] and x["todo"][0]["t"] <= t:
        e = x["todo"].pop(0)
        if e["close"]:
            _close(state, p, t, slipped(op, d == -1, c, p["market"]), e["close"], c)
            return True
        exits.move_stop(p, e["atr"], _breakeven(p, c))
        if p["market"] == "idx":
            p["stop"] = _tick(p["stop"], idx_tick(p["stop"]), down=d == 1)
    return False


def _breakeven(p: dict[str, Any], c: Costs) -> float:
    """The entry plus both sides' costs, as in the backtest engine."""
    cost = (c.buy_fee_pct + c.sell_fee_pct) / 100 + 2 * c.slippage_bps / 10_000
    return p["entry"] * (1 + (1 if p["side"] == "long" else -1) * cost)


def guard_cfg(path: Path = ROOT / "config" / "screener.yaml") -> dict[str, Any] | None:
    """forward_bot.protect: how the bot manages its own open positions (D-135). None when the block is gone."""
    return (yaml.safe_load(path.read_text(encoding="utf-8")).get("forward_bot") or {}).get("protect")


def early_cfg(path: Path = ROOT / "config" / "screener.yaml") -> dict[str, Any] | None:
    """forward_bot.early: the early-exit rules measured to help, by market and trade group (early.py)."""
    return (yaml.safe_load(path.read_text(encoding="utf-8")).get("forward_bot") or {}).get("early")


def _early_rules(p: dict[str, Any], cfg: dict[str, Any] | None) -> dict[str, Any]:
    """The early rules this position runs: a bot trade, its bot's switch on, rules in forward_bot.early."""
    if not cfg or not early.group(p):
        return {}
    from lemma.forwardtest import bot  # bot imports this module
    return early.rules_for(p, cfg, bot.settings(p["market"])) if p["market"] in bot.MARKETS else {}


def _own_management(p: dict[str, Any]) -> bool:
    x = p.get("exits")
    return bool(x and (x["partials"] or x["lock"] or x["breakeven_at_r"] is not None or x["trail"]))


def _guard_stop(p: dict[str, Any], c: Costs, bar: tuple[float, ...]) -> None:
    """The bot's break-even, SL+ and trail in R, from the best price of the closed bars it walked itself (D-135). Acts
    from the next bar, and the stop only ever moves towards profit. Never from prices before the guard was on: a position
    that was +1R before then and has fallen back would get a stop beyond the price and close at once (D-137)."""
    g, d = p["guard"], (1 if p["side"] == "long" else -1)
    if _in_trade(p, bar):
        g["best"] = max(g.get("best", bar[2]), bar[2]) if d == 1 else min(g.get("best", bar[3]), bar[3])
    best = g.get("best", p["entry"])
    reached = d * (best - p["entry"]) / g["dist"]
    levels = [p["entry"] + d * to * g["dist"] for at, to in g.get("lock") or [] if reached >= at]
    if g.get("breakeven_at_r") is not None and reached >= g["breakeven_at_r"]:
        levels.append(_breakeven(p, c))
    if g.get("trail") and reached >= g["trail"][0]:
        levels.append(best - d * g["trail"][1] * g["dist"])
    for level in levels:
        p["stop"] = max(p["stop"], level) if d == 1 else min(p["stop"], level)
    if p["market"] == "idx":
        p["stop"] = _tick(p["stop"], idx_tick(p["stop"]), down=d == 1)


def _partials(p: dict[str, Any], t: float, op: float, hi: float, lo: float, c: Costs,
              x: dict[str, Any] | None = None) -> None:
    """`x`: the partials and how many are done; the strategy's own unless the bot's guard is given."""
    x, long = x or p["exits"], p["side"] == "long"
    dist = x.get("dist") or p["dist"]
    while x["done"] < len(x["partials"]):
        at_r, pct = x["partials"][x["done"]]
        level = p["entry"] + (1 if long else -1) * at_r * dist
        if p["market"] == "idx":
            level = _tick(level, idx_tick(level), down=not long)
        if not ((hi >= level) if long else (lo <= level)):
            return
        x["done"] += 1
        qty = p.get("qty0", p["qty"]) * pct / 100
        if c.lot_size >= 1:
            qty = math.floor(qty / c.lot_size) * c.lot_size
        if 0 < qty < p["qty"]:  # the last lot always rides to the stop, the target or an exit rule
            _take_part(p, t, max(level, op) if long else min(level, op), qty, c)


def _walk_position(state: dict[str, Any], p: dict[str, Any], rows: list[tuple[float, ...]], step: int, now: float,
                   c: Costs, known: float = math.inf, guard: dict[str, Any] | None = None) -> None:
    """`known`: how far its strategy's own exits have been decided (exits.check); the walk stops there. Close and Reverse
    end the wait: otherwise unreadable bars would keep the trade open, and a Reverse would open a second one beside it.
    `guard`: forward_bot.protect. A bot position with a target whose strategy has no partials or stop moves of its own
    takes it on at its next walk, open ones included (Rassam, 2026-12-03: "analyze running positions", D-135), and keeps
    that copy. A trade with no target is a trend trade: on the daily trend strategies the guard halved the return (D-136)."""
    long, managed = p["side"] == "long", p.get("exits")
    if (guard and "guard" not in p and (p.get("setup") or {}).get("bot") and p["target"] is not None
            and not _own_management(p)):
        p["guard"] = {**guard, "done": 0, "dist": p.get("dist") or abs(p["entry"] - first_stop(p))}
    g = p.get("guard")
    if p["closing"] is not None:
        known = math.inf
    for bar in rows:
        t, op, hi, lo, _ = bar
        if t < p["cursor"]:
            _track(p, bar)  # only here when the bars go further back: a position from before these were kept
            continue
        if t >= known:
            break
        if p["closing"] is not None and t >= p["closing"]:  # Close button: a market exit at the next bar's open
            _close(state, p, t, slipped(op, not long, c, p["market"]), "manual", c)
            return
        if (p.get("early") or {}).get("t") is not None and t >= p["early"]["t"]:  # early.py: its reason is gone
            _close(state, p, t, slipped(op, not long, c, p["market"]), "early", c)
            return
        if managed and _strategy_exit(state, p, t, op, c):
            return
        # shortcut: liquidation is not walked; every order and amend keeps the stop before it, so the stop always hits
        # first, but a gap through both fills at the open as a stop would. Upgrade if paper fills are used for sizing.
        if (lo <= p["stop"]) if long else (hi >= p["stop"]):
            px = min(p["stop"], op) if long else max(p["stop"], op)
            _close(state, p, t, slipped(px, not long, c, p["market"]), "stop", c)
            return
        if managed and t != p["fill_bar"]:
            _partials(p, t, op, hi, lo, c)
        if g and t != p["fill_bar"]:
            _partials(p, t, op, hi, lo, c, g)
        if t != p["fill_bar"] and p["target"] is not None and ((hi >= p["target"]) if long else (lo <= p["target"])):
            _close(state, p, t, max(p["target"], op) if long else min(p["target"], op), "target", c)
            return
        _track(p, bar)
        if t + step > now:  # the bar still forming: look at it again on the next read
            break
        if g:
            _guard_stop(p, c, bar)
        p["cursor"] = t + step
    if rows:  # no bars at all: try the whole stretch again on the next read
        p.setdefault("high", p["entry"])
        p.setdefault("low", p["entry"])


def _session(t: float, market: str, daily: bool = False) -> str:
    """The trading day a bar belongs to, in its exchange's own time. `daily`: `t` is a daily bar's stamp, the start of
    its day in UTC (Yahoo, Binance) or in the exchange's time. Read as it is, 00:00 UTC is the evening before in New
    York (SPY's 2021-12-06 bar, a Monday, read as Sunday), so a daily stamp is read 12 hours on: inside its own day
    under either convention, for any exchange within 12 hours of UTC."""
    return datetime.fromtimestamp(t + (DAY / 2 if daily else 0), ZoneInfo(batch.MARKETS[market]["tz"])).date().isoformat()


def _ends(o: dict[str, Any], rows: list[tuple[float, ...]]) -> float:
    """When a pending order stops waiting: a limit plan at its `expires`; a strategy's buy stop (`sessions`: {after, n,
    from}) at the first bar after the n-th trading day that follows its signal bar's day (`after`), which is how the
    backtest's `within_bars` counts. The days come from the bars, so a holiday (no bars) costs the order no session;
    `inf` until that later day's first bar has been read. `rows` must go back to `from`."""
    s = o.get("sessions")
    if not s:
        return o.get("expires") or math.inf
    days = sorted({d for r in rows if (d := _session(r[0], o["market"])) > s["after"]})
    if len(days) <= s["n"]:
        return math.inf
    return next(r[0] for r in rows if _session(r[0], o["market"]) == days[s["n"]])


def _unfilled(state: dict[str, Any], o: dict[str, Any], t: float, reason: str) -> None:
    """Take a Screener limit order (or a strategy's buy stop that ran out of sessions) off the book and keep it:
    without these, limit trades would only count their fills.
    `reason`: expired, target (the price reached the target first), cancelled, or dropped (the bot cancelled it)."""
    state["orders"].remove(o)
    state["unfilled"] = (state["unfilled"] + [{**o, "ended": t, "reason": reason}])[-KEEP_TRADES:]


def _walk_order(state: dict[str, Any], o: dict[str, Any], rows: list[tuple[float, ...]], step: int, now: float,
                c: Costs) -> None:
    """Fill a pending order, or end a limit order that has a time limit. A bar that touches both the limit and the
    target counts as a fill (the order inside a bar is unknown, and a fill is the harder result)."""
    ends = _ends(o, rows)
    for bar in rows:
        t, _, hi, lo, _ = bar
        if t < o["created"]:
            continue
        if t >= ends:
            break
        px = _fill_price(o, bar, c)
        if px is not None:
            state["orders"].remove(o)
            _open(state, o, t, px, c)
            return
        # closed bars only: the limit could still fill in the rest of a bar that is forming
        if o.get("expires") and t + step <= now and ((hi >= o["target"]) if o["side"] == "long" else (lo <= o["target"])):
            _unfilled(state, o, t + step, "target")
            return
    if now >= ends and rows and rows[-1][0] + step >= ends:  # only once the bars up to its end have been read
        _unfilled(state, o, ends, "expired")


def _since(state: dict[str, Any]) -> dict[str, float]:
    """From when each symbol with a pending order or open position needs its bars."""
    since: dict[str, float] = {}
    for x in [*state["orders"], *state["positions"]]:
        t = x["created"] if "created" in x else x["cursor"] if "high" in x else x["opened"]
        if x.get("sessions"):  # a buy stop counts its trading days from its signal bar, which is before the order
            t = min(t, x["sessions"]["from"])
        since[x["symbol"]] = min(t, since.get(x["symbol"], t))
    return since


def _read(since: dict[str, float], now: float) -> dict[str, tuple[float, Any]]:
    """{symbol: (from when, its bars or the error)}."""
    return {s: (since[s], v) for s, v in _each(lambda s: bars(s, since[s], now), sorted(since)).items()}


def sync(state: dict[str, Any], now: float | None = None, path: Path = STORE,
         ready: dict[str, tuple[float, Any]] | None = None) -> dict[str, str]:
    """Walk every symbol with a pending order or open position through the bars since it was last checked. `path`: the
    ledger, which the copies of its trades' strategies are kept next to. `ready`: bars already read (`_read`)."""
    now = time.time() if now is None else now
    errors: dict[str, str] = {}
    since = _since(state)
    have = {s: v for s, v in (ready or {}).items() if s in since and v[0] <= since[s]}
    have |= _read({s: t for s, t in since.items() if s not in have}, now)
    got = {s: v for s, (_, v) in have.items()}
    guard = guard_cfg() if state["positions"] or state["orders"] else None  # an order can fill and be walked in one sync
    ecfg = early_cfg() if state["positions"] or state["orders"] else None  # an order can fill and be walked in one sync
    for sym in sorted(since):
        if isinstance(got[sym], Exception):  # keep the ledger as it is, say why
            errors[sym] = str(got[sym])[:200]
            continue
        rows, step = got[sym]
        orders = [o for o in state["orders"] if o["symbol"] == sym]
        c = costs(sym, riskmod.market_of(sym))
        for o in sorted(orders, key=lambda x: x["created"]):
            _walk_order(state, o, rows, step, now, c)
        for p in [p for p in state["positions"] if p["symbol"] == sym]:
            known = math.inf
            if p.get("exits"):
                try:
                    known = exits.check(p, now, path)
                except Exception as e:  # noqa: BLE001 - say why, and walk only as far as its exits are known
                    errors[sym] = f"its strategy's exits: {e}"[:200]
                    known = exits.due(p)
            if rules := _early_rules(p, ecfg):
                try:
                    known = min(known, early.check(p, now, rules, c.funding_pct_8h))
                except Exception as e:  # noqa: BLE001 - say why, and walk only as far as its rules are decided
                    errors[sym] = f"its early exits: {e}"[:200]
                    known = min(known, early.due(p))
            else:  # switched off (or no rule): nothing closes it early, and it starts afresh if one comes back on
                p.pop("early", None)
            _walk_position(state, p, rows, step, now, c, known, guard)
    return errors


def first_stop(x: dict[str, Any]) -> float:
    """The stop the trade started with. Positions from before `init` was kept: worked out from the risk at the fill."""
    if x.get("init"):
        return float(x["init"]["stop"])
    if not x.get("risk"):  # a pending order: its stop cannot be moved
        return float(x["stop"])
    return x["entry"] - (1 if x["side"] == "long" else -1) * x["risk"] / x["qty"]


def _setup(symbol: str, side: str, stop: float, at: float) -> dict[str, Any] | None:
    try:
        return setups.find(symbol, side, stop, at)
    except Exception:  # noqa: BLE001 - the record is for the brief: a broken scan log must never stop an order
        return None


def _link(state: dict[str, Any]) -> None:
    """Look up the setup of every order and trade from before setups were kept, once each (None when there is none)."""
    for x in [*state["orders"], *state["positions"], *state["trades"]]:
        if "setup" not in x:
            x["setup"] = _setup(x["symbol"], x["side"], first_stop(x), x.get("created") or x["opened"])


# ── the book the risk checks count ───────────────────────────
def book(state: dict[str, Any], now: float) -> dict[str, Any]:
    today = datetime.fromtimestamp(now, UTC).date()
    held = [{"symbol": x["symbol"], "market": x["market"], "side": x["side"], "kind": "position",
             "plan": {"position_value": x["qty"] * x["entry"], "loss_at_stop": x["risk"],
                      "margin": x["qty"] * x["entry"] / (x.get("leverage") or 1.0)}} for x in state["positions"]]
    held += [{"symbol": o["symbol"], "market": o["market"], "side": o["side"], "kind": f"{o['type']} order",
              "plan": o["sized"]} for o in state["orders"]]
    dd, day = {}, {}
    for m, a in state["accounts"].items():
        eq = a["start"] + a["realized"]
        dd[m] = round(100 * (a["peak"] - eq) / a["peak"], 2) if a["peak"] else 0.0
        lost = sum(-t["pnl"] for t in state["trades"]
                   if t["market"] == m and t["pnl"] < 0 and datetime.fromtimestamp(t["closed"], UTC).date() == today)
        day[m] = round(100 * lost / a["start"], 2)
    return {"open": held, "drawdown_pct": dd, "lost_today_pct": day}


# ── actions ──────────────────────────────────────────────────
def _check_input(symbol: str, type_: str, stop: float, target: float, price: float | None,
                 leverage: float | None) -> str:
    """The market, or a ValueError for input no price could make valid."""
    if type_ not in TYPES:
        raise ValueError(f"Order type must be one of {', '.join(TYPES)}.")
    if type_ != "market" and not price:
        raise ValueError(f"A {type_} order needs a price.")
    market = riskmod.market_of(symbol)
    margined = market in levmod.MARGIN_MARKETS
    if leverage is not None and (leverage < 1 or (not margined and leverage != 1)):
        raise ValueError("Leverage must be 1 or more." if leverage < 1 else f"{market.upper()} is a cash account: no leverage.")
    for name, v in (("Stop", stop), ("Target", target)) + ((("Price", price),) if type_ != "market" else ()):
        _check_tick(market, name, float(v))
    return market


def _queue(state: dict[str, Any], market: str, symbol: str, side: str, type_: str, stop: float, target: float | None,
           price: float | None, now: float, leverage: float | None, setup: dict[str, Any] | None,
           expires: float | None = None, risk_pct: float | None = None,
           anchor: dict[str, Any] | None = None, managed: dict[str, Any] | None = None,
           sessions: dict[str, Any] | None = None, at: float | None = None) -> dict[str, Any]:
    """Size and check one order against the synced ledger and queue it. The caller holds the lock and saves.
    `expires` (Screener limit orders): when it ends unfilled. Any other order waits until it fills or is cancelled.
    `risk_pct` (the forward-testing bot): a smaller risk than config/risk.yaml's limit, never a larger one.
    `anchor` (a setup's market order, {entry, dist, target}): its stop and target are placed at their planned distances
    from the price now, for the size and every check, and again from the fill, so the risk is the one it was sized for.
    `managed`: its strategy's own exits (exits.freeze). `target` None: only its strategy's exits or the stop close it.
    `sessions` (a strategy's buy stop): how long it waits, see `_ends`.
    `at` (hand.py, D-205): a market order's price, filled by the caller at once: no price read, setup search or late check."""
    ref = float(price) if type_ != "market" else last_price(symbol, now) if at is None else at
    if anchor:
        moved = (1 if side == "long" else -1) * (ref - anchor["entry"]) / anchor["dist"]
        if at is None and abs(moved) >= _late_r():
            raise ValueError(f"Too late: the price is already {abs(moved):.2f}R "
                             f"{'past the entry' if moved > 0 else 'back towards the stop'}.")
        stop, target = _around(ref, side, anchor, market)
    if type_ != "market":
        last = last_price(symbol, now)
        # a buy limit above the market or a buy stop below it would fill at once: that is a market order
        above = ref > last
        if (type_ == "limit") == (above if side == "long" else not above):
            raise ValueError(f"A {side} {type_} at {ref:g} would fill at once (last {last:g}): "
                             f"{'use a market order' if type_ == 'limit' else 'use a limit order'}.")
    acct = account(state, market)
    equity = acct["start"] + acct["realized"]
    _, limits = riskmod._config()
    margined = market in levmod.MARGIN_MARKETS
    # with no target, 2R stands in for the checks only: paper orders have no minimum reward:risk
    goal = [target if target is not None else ref + 2 * (ref - stop)]
    lev = (leverage or levmod.highest(symbol, market, side, ref, stop, goal, equity, limits, risk_pct)) if margined else None
    chk = risk_check({"symbol": symbol, "market": market}, side, {"entry": ref, "stop": stop, "targets": goal},
                     equity, book(state, now), [], limits, lev, portfolio=False, risk_pct=risk_pct)
    if not chk["ok"]:
        return {"ok": False, "order": None, "checks": chk["checks"]}
    order = {"id": uuid.uuid4().hex[:10], "symbol": symbol, "market": market, "side": side, "type": type_,
             "price": float(price) if type_ != "market" else None, "ref": ref, "stop": float(stop),
             "target": None if target is None else float(target), "qty": chk["qty"], "lots": chk["lots"],
             "currency": chk["currency"],
             "created": now, "leverage": chk["leverage"],
             "tier": {k: v for k, v in levmod.tier(symbol, market, chk["position_value"], limits).items() if k in ("mmr", "cum")},
             "sized": {"position_value": chk["position_value"], "loss_at_stop": chk["loss_at_stop"], "margin": chk["margin"]},
             "setup": setup or (_setup(symbol, side, float(stop), now) if at is None else None), "anchor": anchor, "exits": managed}
    if expires:
        order["expires"] = expires
    if sessions:
        order["sessions"] = sessions
    state["orders"].append(order)
    return {"ok": True, "order": order, "checks": chk["checks"]}


def place(symbol: str, side: str, type_: str, stop: float, target: float, price: float | None = None,
          now: float | None = None, path: Path = STORE, leverage: float | None = None) -> dict[str, Any]:
    """Size and check an order, then queue it. Returns {ok, order?, checks}. Raises ValueError on bad input.
    `leverage` (crypto, forex, commodities; D-108): None picks the highest whose liquidation sits past the stop."""
    now = time.time() if now is None else now
    market = _check_input(symbol, type_, stop, target, price, leverage)
    with _locked(path):
        state = load(path)
        sync(state, now, path)
        out = _queue(state, market, symbol, side, type_, stop, target, price, now, leverage, None)
        if out["ok"]:
            sync(state, now, path)  # an order whose bar already printed (rare) fills now
        save(state, path)
        return out


def place_setups(rows: list[dict[str, Any]], now: float | None = None, path: Path = STORE) -> list[dict[str, Any]]:
    """An order for each Screener setup ({symbol, side, setup} from setups.rows_for) at its plan's stop and target. A
    limit plan (`setup.order`) waits at its own price until it expires; a plan with `entry_stop` (its strategy enters on
    a buy stop) waits at its entry for its sessions, or goes in at market when a bar has already traded through it; any
    other is a market order. One sync for all of them, and one that fails or is refused never stops the rest. IDX levels move to a
    valid tick, the stop away from the price and the target closer to it."""
    now = time.time() if now is None else now
    out = []
    with _locked(path):
        state = load(path)
        sync(state, now, path)
        for r in rows:
            symbol, side, plan = r["symbol"], r["side"], r["setup"]["plan"]
            res: dict[str, Any] = {"symbol": symbol, "side": side, "spec": r["setup"]["spec"], "ok": False, "error": None, "refused": []}
            out.append(res)
            try:
                stop, target = float(plan["stop"]), float(plan["targets"][-1])
                if riskmod.market_of(symbol) == "idx":
                    stop, target = (_tick(v, idx_tick(v), down=side == "long") for v in (stop, target))
                type_, price, ends, anchor, managed, sessions = "market", None, None, None, None, None
                if r["setup"].get("order") == "limit":  # keeps its own prices; the exits are for the market entry
                    type_, price, ends = "limit", float(plan["entry"]), float(r["setup"]["expires"])
                    if ends <= now:
                        raise ValueError("This limit plan has run out. Run the scan again for a new one.")
                else:  # the plan's own prices: the order's are placed around the live price, then around the fill
                    managed = exits.freeze(r["setup"]["spec"], r["setup"].get("tf") or "", path)
                    entry = float(plan["entry"])
                    anchor = {"entry": entry, "dist": abs(entry - float(plan["stop"])),
                              # target_note: the strategy has no target, and the plan's 2R is only for reference
                              "target": None if plan.get("target_note") else abs(float(plan["targets"][-1]) - entry)}
                    if es := plan.get("entry_stop"):  # its strategy enters on a buy stop (sell stop for a short)
                        mkt, d = riskmod.market_of(symbol), 1 if side == "long" else -1
                        if mkt == "idx":  # onto a valid price, against the trader
                            entry = anchor["entry"] = _tick(entry, idx_tick(entry), down=d == -1)
                        waits = {"after": _session(es["bar_time"], mkt, daily=scan.TF_SECONDS.get(r["setup"].get("tf") or "", 0) >= DAY),
                                 "n": int(es["within_bars"]), "from": es["bar_time"]}
                        seen, _ = bars(symbol, es["bar_time"], now)
                        if _ends({"sessions": waits, "market": mkt}, seen) < math.inf:
                            raise ValueError("This buy-stop plan has run out. Run the scan again for a new one.")
                        # a bar since the signal's day already traded through it: the backtest's order has filled, so
                        # this one goes in at market (and `_queue` refuses it once the price is late_r away)
                        if not any(d * (b[2 if d == 1 else 3] - entry) >= 0 for b in seen if _session(b[0], mkt) > waits["after"]):
                            type_, price, sessions = "stop", entry, waits
                market = _check_input(symbol, type_, stop, target, price, None)
                placed = _queue(state, market, symbol, side, type_, stop, target, price, now, None, r["setup"], ends,
                                r.get("risk_pct"), anchor, managed, sessions)
                res |= {"ok": placed["ok"], "refused": [c for c in placed["checks"] if not c["pass"]],
                        "type": type_, "price": price}  # which order it became: the Screener's message names it
            except Exception as e:  # noqa: BLE001 - no price, no plan or a provider error: this one is reported
                res["error"] = str(e)[:200] or type(e).__name__
        if any(r["ok"] for r in out):
            sync(state, now, path)
        save(state, path)
    return out


def cancel(order_id: str, path: Path = STORE, reason: str = "cancelled") -> None:
    """`reason`: cancelled (Rassam's Cancel) or dropped (the forward bot's limit plan left its scan)."""
    with _locked(path):
        state = load(path)
        sync(state, None, path)
        hit = [o for o in state["orders"] if o["id"] == order_id]
        if not hit:
            raise KeyError("That order is no longer pending: it filled, ran out or was cancelled.")
        if hit[0].get("expires"):
            _unfilled(state, hit[0], time.time(), reason)
        else:
            state["orders"].remove(hit[0])
        save(state, path)


def close(position_id: str, now: float | None = None, path: Path = STORE) -> None:
    """Exit at the next bar's open (a market order), like the entry side."""
    now = time.time() if now is None else now
    with _locked(path):
        state = load(path)
        sync(state, now, path)
        p = next((x for x in state["positions"] if x["id"] == position_id), None)
        if p is None:
            raise KeyError("That position is already closed.")
        p["closing"] = p["closing"] or now
        save(state, path)


def reverse(position_id: str, now: float | None = None, path: Path = STORE) -> dict[str, Any]:
    """Close a position and open the opposite one at the same next open. The new stop and target sit as far from the
    last price as the trade's first ones sat from its entry, on the other sides. It is sized and checked like any other
    order, and a refusal (IDX is long only) leaves the position as it was. Returns what `place` returns."""
    now = time.time() if now is None else now
    with _locked(path):
        state = load(path)
        sync(state, now, path)
        p = next((x for x in state["positions"] if x["id"] == position_id), None)
        if p is None:
            raise KeyError("That position is already closed.")
        if p["closing"] is not None:
            raise ValueError("That position is already closing.")
        last, d = last_price(p["symbol"], now), 1 if p["side"] == "long" else -1
        stop = _tick(last + d * abs(p["entry"] - first_stop(p)), 0, False)
        first = (p.get("init") or p)["target"]
        target = None if first is None else _tick(last - d * abs(first - p["entry"]), 0, False)
        if min(stop, stop if target is None else target) <= 0:
            raise ValueError("The mirrored stop or target would be below zero: close it and place the new order yourself.")
        rest = {**state, "positions": [x for x in state["positions"] if x is not p]}  # the checks count the book without it
        out: dict[str, Any] = {}
        for lev in (p.get("leverage"), None):  # the same leverage, else the highest the new side allows
            out = _queue(rest, p["market"], p["symbol"], "short" if d == 1 else "long", "market", stop, target, None,
                         now, lev, None)
            if out["ok"]:
                p["closing"] = now
                sync(state, now, path)
                break
        save(state, path)
        return out


def amend(position_id: str, stop: float | None = None, target: float | None = None, now: float | None = None,
          path: Path = STORE) -> None:
    """Move the stop or target. Each must stay on its own side of the last price, or it would fill at once."""
    now = time.time() if now is None else now
    with _locked(path):
        state = load(path)
        sync(state, now, path)
        p = next((x for x in state["positions"] if x["id"] == position_id), None)
        if p is None:
            raise KeyError("That position is already closed.")
        last, d = last_price(p["symbol"], now), 1 if p["side"] == "long" else -1
        if stop is not None:
            _check_tick(p["market"], "Stop", stop)
            if (last - stop) * d <= 0:
                raise ValueError(f"The stop must be {'below' if d == 1 else 'above'} the last price {last:g}: close instead.")
            if not levmod.stop_before_liquidation(p["side"], stop, p.get("liquidation")):
                raise ValueError(f"The stop must trigger before liquidation at {p['liquidation']:g}.")
            p["stop"] = float(stop)
        if target is not None:
            _check_tick(p["market"], "Target", target)
            if (target - last) * d <= 0:
                raise ValueError(f"The target must be {'above' if d == 1 else 'below'} the last price {last:g}: close instead.")
            p["target"] = float(target)
        save(state, path)


def _slim(x: dict[str, Any]) -> dict[str, Any]:
    """A ledger row with its setup cut to the strategy: the panel reads this every minute, the brief reads it all."""
    su = x.get("setup")
    return {**x, "setup": su and {k: su.get(k) for k in ("how", "strategy", "spec", "tf", "grade", "watch_only")}}


def summary(path: Path = STORE) -> dict[str, Any]:
    """The stored book in totals, without prices or a sync, so it answers at once: closed results only (Today screen)."""
    state = load(path)
    accounts = {}
    for m, a in state["accounts"].items():
        mine = [t for t in state["trades"] if t["market"] == m]
        accounts[m] = {"start": a["start"], "realized": a["realized"], "trades": len(mine), "wins": sum(1 for t in mine if t["pnl"] > 0),
                       "open": sum(1 for p in state["positions"] if p["market"] == m)}
    return {"accounts": accounts, "orders": len(state["orders"])}


def snapshot(now: float | None = None, path: Path = STORE) -> dict[str, Any]:
    """Sync, then the account per market, open positions with live P&L, pending orders and recent trades."""
    now = time.time() if now is None else now
    copy = load(path)
    ready = _read(_since(copy), now)  # before the lock: 30 s of Yahoo reads must not hold up an order (D-205)
    with exits.reads_once():
        sync(copy, now, path, ready)  # never saved: this walk reads the strategies' own bars, also before the lock
        with _locked(path):
            state = load(path)
            for m in list(state["accounts"]):
                account(state, m)  # picks up a balance changed in the config
            errors = sync(state, now, path, ready)
            _link(state)
            save(state, path)
    marks = _closes(ready, now)
    got = _each(lambda s: last_price(s, now), sorted({p["symbol"] for p in state["positions"]} - marks.keys()))
    for s, e in got.items():  # one symbol without a price must not hide the rest
        if isinstance(e, Exception):
            errors.setdefault(s, str(e)[:200])
    marks |= {s: v for s, v in got.items() if not isinstance(v, Exception)}
    positions = []
    for p in state["positions"]:
        last = marks.get(p["symbol"])
        d = 1 if p["side"] == "long" else -1
        upnl = None if last is None else (d * p["qty"] * (last - p["entry"]) - p["entry_fee"]
                                          + (p.get("booked") or {}).get("pnl", 0.0))
        positions.append({**_slim(p), "last": last, "upnl": upnl, "r": upnl / p["risk"] if upnl is not None and p["risk"] else None})
    accounts, markets = {}, riskmod._config()[0]
    for m, a in state["accounts"].items():
        open_pnl = sum(x["upnl"] or 0 for x in positions if x["market"] == m)
        mine = [t for t in state["trades"] if t["market"] == m]
        accounts[m] = {**a, "equity": a["start"] + a["realized"] + open_pnl, "open_pnl": open_pnl,
                       "trades": len(mine), "wins": sum(1 for t in mine if t["pnl"] > 0),
                       "currency": (markets.get(m) or {}).get("currency") or (markets.get(m) or {}).get("quote_currency")}
    return {"as_of": now, "accounts": accounts, "positions": positions, "orders": [_slim(o) for o in state["orders"]],
            "trades": [_slim(t) for t in reversed(state["trades"])], "errors": errors}  # every kept trade (KEEP_TRADES), newest first
