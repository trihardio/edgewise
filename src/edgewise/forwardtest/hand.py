"""Rassam's own paper trades: the chart's and the Screener's Paper buttons (D-205). Paper only, nothing reaches an exchange.

They live in their own ledger beside the bots' (paper-hand.json), with their own balance and lock, so a press never waits
for the bots' trades to be read and a bot's position on a coin never refuses it. A market order is filled at once at the
price on screen (or the last price, when the caller has none) with the usual fees and no slippage. That is kinder than
the bots' fills, which wait for the next 1-minute open. Size, checks, stops, targets, leverage and a strategy's own exits
are the broker's (broker.py), and so are limit and stop orders, with this ledger as their `path`.

shortcut: the rest of the minute a trade opens in is not walked, so a stop touched in those seconds is missed; upgrade if
hand trades are ever used as evidence for a strategy.
"""

from __future__ import annotations

import math
import time
from pathlib import Path
from typing import Any

from edgewise.forwardtest import broker, exits
from edgewise.portfolio import risk as riskmod
from edgewise.screener.hunt import _tick, idx_tick

NAME = "paper-hand.json"
STORE = broker.STORE.with_name(NAME)  # never a default argument: a test once wrote its trade to the live ledger through one


def ledger_of(item_id: str) -> Path:
    """The ledger that holds this order or position: this one, else the bots'."""
    state = broker.load(STORE)
    return STORE if any(x["id"] == item_id for x in [*state["orders"], *state["positions"]]) else broker.STORE


def _price(symbol: str, at: float | None, now: float) -> float:
    px = broker.last_price(symbol, now) if at is None else float(at)
    if not math.isfinite(px) or px <= 0:
        raise ValueError(f"No usable price for {symbol}.")
    return px


def _fill(state: dict[str, Any], market: str, symbol: str, side: str, stop: float, target: float | None, price: float,
          now: float, leverage: float | None = None, setup: dict[str, Any] | None = None,
          anchor: dict[str, Any] | None = None, managed: dict[str, Any] | None = None) -> dict[str, Any]:
    """Size, check and open a market order at `price`. Returns {ok, position, checks}."""
    out = broker._queue(state, market, symbol, side, "market", stop, target, None, now, leverage, setup,
                        anchor=anchor, managed=managed, at=price)
    if not out["ok"]:
        return {"ok": False, "position": None, "checks": out["checks"]}
    state["orders"].remove(out["order"])
    pos = broker._open(state, out["order"], now, price, broker.costs(symbol, market))
    return {"ok": True, "position": broker._slim(pos) | {"last": price, "upnl": -pos["entry_fee"], "r": None},
            "checks": out["checks"]}


def open_now(symbol: str, side: str, stop: float, target: float, path: Path, at: float | None = None,
             leverage: float | None = None, now: float | None = None) -> dict[str, Any]:
    now = time.time() if now is None else now
    if riskmod.market_of(symbol) == "idx":  # a stop from the chart can sit between two ticks: move it, never refuse it
        stop, target = (_tick(v, idx_tick(v), down=side == "long") for v in (stop, target))
    market = broker._check_input(symbol, "market", stop, target, None, leverage)
    price = _price(symbol, at, now)
    with broker._locked(path):
        state = broker.load(path)
        out = _fill(state, market, symbol, side, stop, target, price, now, leverage)
        broker.save(state, path)
        return out


def open_setups(rows: list[dict[str, Any]], path: Path, now: float | None = None) -> list[dict[str, Any]]:
    """Each Screener setup ({symbol, side, setup} from setups.rows_for) at its last price, with the stop and target at the
    plan's distances and its strategy's own exits. A strategy that enters on a buy stop goes in now too. One that fails
    never stops the rest."""
    now = time.time() if now is None else now
    prices = broker._each(lambda s: broker.last_price(s, now), sorted({r["symbol"] for r in rows}))
    out = []
    with broker._locked(path):
        state = broker.load(path)
        for r in rows:
            symbol, side, plan = r["symbol"], r["side"], r["setup"]["plan"]
            res: dict[str, Any] = {"symbol": symbol, "side": side, "spec": r["setup"]["spec"], "ok": False, "error": None,
                                   "refused": [], "type": "market", "price": None}
            out.append(res)
            try:
                if isinstance(prices[symbol], Exception):
                    raise prices[symbol]
                price = _price(symbol, prices[symbol], now)
                entry = float(plan["entry"])
                anchor = {"entry": entry, "dist": abs(entry - float(plan["stop"])),
                          "target": None if plan.get("target_note") else abs(float(plan["targets"][-1]) - entry)}
                managed = exits.freeze(r["setup"]["spec"], r["setup"].get("tf") or "", path)
                done = _fill(state, riskmod.market_of(symbol), symbol, side, 0.0, None, price, now,
                             setup=r["setup"], anchor=anchor, managed=managed)
                res |= {"ok": done["ok"], "refused": [c for c in done["checks"] if not c["pass"]], "price": price}
            except Exception as e:  # noqa: BLE001 - no price, no plan or a provider error: this one is reported
                res["error"] = str(e)[:200] or type(e).__name__
        broker.save(state, path)
    return out


def _held(state: dict[str, Any], position_id: str) -> dict[str, Any]:
    p = next((x for x in state["positions"] if x["id"] == position_id), None)
    if p is None:
        raise KeyError("That position is already closed.")
    return p


def close(position_id: str, path: Path, at: float | None = None, now: float | None = None) -> None:
    """Closed at once at the price on screen."""
    now = time.time() if now is None else now
    symbol = _held(broker.load(path), position_id)["symbol"]
    price = _price(symbol, at, now)
    with broker._locked(path):
        state = broker.load(path)
        p = _held(state, position_id)
        broker._close(state, p, now, price, "manual", broker.costs(symbol, p["market"]))
        broker.save(state, path)


def reverse(position_id: str, path: Path, at: float | None = None, now: float | None = None) -> dict[str, Any]:
    """Close and open the opposite side at once, its stop and target as far away as this trade's first ones. A refusal
    (IDX is long only) leaves the position as it was."""
    now = time.time() if now is None else now
    symbol = _held(broker.load(path), position_id)["symbol"]
    price = _price(symbol, at, now)
    with broker._locked(path):
        state = broker.load(path)
        p = _held(state, position_id)
        d, first = 1 if p["side"] == "long" else -1, p["init"]["target"]
        stop = price + d * abs(p["entry"] - p["init"]["stop"])
        target = None if first is None else price - d * abs(first - p["entry"])
        if min(stop, stop if target is None else target) <= 0:
            raise ValueError("The mirrored stop or target would be below zero: close it and place the new order yourself.")
        broker._close(state, p, now, price, "manual", broker.costs(symbol, p["market"]))
        out: dict[str, Any] = {"ok": False}
        for lev in (p["leverage"], None):  # the same leverage, else the highest the new side allows
            out = _fill(state, p["market"], symbol, "short" if d == 1 else "long", stop, target, price, now,
                        lev)
            if out["ok"]:
                broker.save(state, path)  # only now: a refused reverse changes nothing on disk
                break
        return out


def join(state: dict[str, Any], snap: dict[str, Any], now: float, path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    """The bots' ledger and snapshot with these trades added, for the forward-test brief: one balance a market, with both
    ledgers' results on it. `path`: the bots' ledger."""
    mine = path.with_name(NAME)
    if not mine.exists():
        return state, snap
    s2, st2 = broker.snapshot(now, mine), broker.load(mine)
    lists = ("orders", "positions", "trades", "unfilled")
    acc = {m: {**a, "realized": a["realized"] + (state["accounts"].get(m) or {}).get("realized", 0.0)}
           for m, a in st2["accounts"].items()}
    return ({**state, **{k: [*state[k], *st2[k]] for k in lists}, "accounts": state["accounts"] | acc},
            {**snap, "positions": [*snap["positions"], *s2["positions"]], "accounts": s2["accounts"] | snap["accounts"],
             "errors": snap["errors"] | s2["errors"]})
