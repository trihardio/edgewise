"""Limit-entry plans for crypto coins, long and short (Rassam, 2026-11-29, for forward testing).

Two kinds, both made inside a crypto scan (scan.py) from the closed candles it already loaded:
- beside(): next to a setup's market plan. The limit waits at the nearest level between the price and the strategy's
  stop, and keeps the strategy's stop and target. None when there is no such level.
- for_coin(): a long and a short plan for any coin, with no strategy behind them. The limit waits at the nearest level,
  the stop goes past that level, and the target is the crypto R:R minimum (tradegrade: 2R intraday, 3R swing).

A level is an open fair value gap (the chart's own, research/structure_map.py), a valid order block, or a support or
resistance price with 3 or more touches (ta/zones.py). The limit sits on the edge the price reaches first.

UNTESTED: the backtest engine enters at the next bar's open, so no backtest covers a limit entry. A limit also fills
more easily when the price keeps going against it, and misses the moves that never come back. That is why the paper
broker (forwardtest/broker.py) also keeps the orders that never filled.
"""

from __future__ import annotations

import math
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from typing import Any

import pandas as pd

from edgewise.portfolio import risk as riskmod
from edgewise.research.structure_map import open_gaps
from edgewise.screener import tradegrade
from edgewise.ta import indicators as ind
from edgewise.ta import zones

PLAN_TF = {"intraday": "1h", "swing": "1d"}  # the candles the every-coin plans read
TARGET_R = {"intraday": tradegrade.CRYPTO_RR_MIN, "swing": tradegrade.CRYPTO_RR_SWING}
SPEC = "limit:"        # "limit:intraday": stands in for a strategy file on the every-coin plans
VALID_BARS = 10        # bars the order waits, counted from the close of the bar the plan was read on
MIN_PULL, MAX_PULL = 0.25, 3.0  # ATRs from the price: nearer is a market order, further rarely fills in VALID_BARS
MIN_ROOM = 0.25        # ATRs between a setup's limit and its stop: any closer and normal price noise hits the stop
STOP_PAD, MIN_STOP = 0.25, 1.0  # ATRs: the stop past the level, and the least distance from the limit
MAX_AWAY = 0.5         # the limit from the price and the stop from the limit: a crash leaves ATRs too wide to use
MAX_COST_R, COST_NOTE_R = 0.5, 0.15  # fees both ways as a share of the risk: no plan above / named above (brief.py's line)
SR_WIDTH = 0.15        # ATRs: how far a support or resistance price reaches (the same as ta/zones.py)
UNTESTED = "No backtest covers limit entries."


def _decimals(df: pd.DataFrame) -> int:
    """The decimals the venue quotes this coin in, read from its latest candles."""
    last = df[["open", "high", "low", "close"]].tail(50).to_numpy(float).ravel()
    return max(0, *(-int(Decimal(repr(float(x))).normalize().as_tuple().exponent) for x in last if math.isfinite(x)))


def _fit(x: float, decimals: int, up: bool) -> float:
    """`x` on the venue's decimals, rounded up or down. The 12 digits first drop float noise such as 1.2000000000000002."""
    step = Decimal(1).scaleb(-decimals)
    return float(Decimal(f"{x:.12g}").quantize(step, rounding=ROUND_CEILING if up else ROUND_FLOOR))


def levels(df: pd.DataFrame, side: str) -> list[dict[str, Any]]:
    """Levels a limit on this side could wait at, nearest first: {kind, near, far}. The price reaches `near` first."""
    up = side == "long"
    close, atr = float(df["close"].iloc[-1]), float(ind.atr(df, 14).iloc[-1])
    if not (math.isfinite(atr) and atr > 0 and close > 0):
        return []
    found = [("fair value gap", bottom, top)
             for _, bottom, top in open_gaps(df["high"].to_numpy(float), df["low"].to_numpy(float), atr)]
    if block := zones.ob_now(df, up):
        found.append(("order block", *block))
    pad = SR_WIDTH * atr
    found += [("support" if up else "resistance", p - (pad if up else 0), p + (0 if up else pad)) for p in zones.sr_now(df)]
    out = [{"kind": k, "near": high if up else low, "far": low if up else high} for k, low, high in found]
    sgn = 1 if up else -1
    out = [z for z in out if sgn * (close - z["near"]) >= MIN_PULL * atr and z["far"] > 0]
    return sorted(out, key=lambda z: abs(close - z["near"]))


def _plan(symbol: str, side: str, z: dict[str, Any], price: float, stop: float, target: float,
          expires: float) -> dict[str, Any] | None:
    sgn = 1 if side == "long" else -1
    risk = sgn * (price - stop)
    if not (price > 0 and stop > 0 and target > 0 and 0 < risk <= MAX_AWAY * price and sgn * (target - price) > 0):
        return None
    markets, limits = riskmod._config()
    acct = limits["account"]
    cost_r = sum(riskmod._fees("crypto", markets["crypto"], symbol)) / 100 * price / risk
    if cost_r > MAX_COST_R:
        return None
    return {"entry": price, "stop": stop, "targets": [target], "level": z["kind"], "zone": sorted((z["near"], z["far"])),
            "rr": round(abs(target - price) / risk, 2), "expires": expires, "cost_r": round(cost_r, 3),
            # the position's value as a share of the account at the normal risk per trade, before the position cap
            "size_pct": round(float(acct["risk_per_trade_pct"]) * price / risk, 1)}


def _costs(p: dict[str, Any]) -> str:
    return f" Fees cost {p['cost_r']:.2f}R a trade." if p["cost_r"] >= COST_NOTE_R else ""


def beside(symbol: str, df: pd.DataFrame, side: str, plan: dict[str, Any], expires: float, strategy: str,
           watch_only: bool = False) -> dict[str, Any] | None:
    """The limit plan next to a setup's market plan, at the setup's own stop and target."""
    up = side == "long"
    sgn = 1 if up else -1
    entry, stop, target = float(plan["entry"]), float(plan["stop"]), float(plan["targets"][-1])
    atr = float(ind.atr(df, 14).iloc[-1])
    for z in levels(df, side):
        price = _fit(z["near"], _decimals(df), up)  # towards the market: never past the level's near edge
        if sgn * (entry - price) <= 0:
            continue
        if sgn * (price - stop) < MIN_ROOM * atr:
            return None  # nearest first: every other level is closer still to the stop
        out = _plan(symbol, side, z, price, stop, target, expires)
        return out and out | {
            # the exits stay at the same prices, so their R changes with the entry
            "tps": [t | {"r": round(sgn * (t["price"] - price) / abs(price - stop), 2)} for t in plan.get("tps") or []],
            "thesis": f"{strategy}, entered on a pullback to the {z['kind']} at {price:g} instead of at market.",
            "invalidation": f"The stop at {stop:g}. Unfilled, the order ends at its time limit or when the price reaches {target:g} first.",
            "against": (f"{strategy} failed testing, and its test entered at market. {UNTESTED}" if watch_only else
                        f"{strategy} was tested entering at market. The moves that never pull back are missed. {UNTESTED}")
                       + _costs(out)}
    return None


def for_coin(symbol: str, df: pd.DataFrame, side: str, kind: str, expires: float, flags: dict[str, bool],
             extra: dict[str, Any]) -> dict[str, Any] | None:
    """A limit plan on one side of any coin, graded on the chart checks alone. `extra`: value_traded, market and pump,
    as in a setup's plan. None when no level is in reach, fees would eat the trade, or the levels are too far apart."""
    up = side == "long"
    sgn = 1 if up else -1
    close, atr, dec = float(df["close"].iloc[-1]), float(ind.atr(df, 14).iloc[-1]), _decimals(df)
    z = next(iter(levels(df, side)), None)
    if z is None or sgn * (close - z["near"]) > min(MAX_PULL * atr, MAX_AWAY * close):
        return None
    price = _fit(z["near"], dec, up)
    if sgn * (close - price) <= 0:  # the venue's decimals are too coarse for this level
        return None
    stop = _fit(min(z["far"] - STOP_PAD * atr, price - MIN_STOP * atr) if up else
                max(z["far"] + STOP_PAD * atr, price + MIN_STOP * atr), dec, not up)  # away from the limit
    r = TARGET_R[kind]
    out = _plan(symbol, side, z, price, stop, _fit(price + sgn * r * abs(price - stop), dec, up), expires)  # at least r, never under
    if out is None:
        return None
    g = tradegrade.grade_trade({**out, **extra, "atr_pct": 100 * atr / close}, None, None, flags)
    # what stands in the way: the first opposing level between the limit and the target
    wall = next((w for w in levels(df, "short" if up else "long") if sgn * (out["targets"][0] - w["near"]) > 0), None)
    tf = PLAN_TF[kind]
    against = ("The pump screen flagged this coin: its move can reverse at any moment." if extra.get("pump") else
               f"The {tf} trend is against this {side}." if not flags.get("trend") else
               f"The {wall['kind']} at {_fit(wall['near'], dec, not up):g} stands before the target, "
               f"{abs(wall['near'] - price) / abs(price - out['stop']):.1f}R away." if wall else
               "No strategy backs it, only the level.")
    agree = [k.replace("_", " ") for k, v in flags.items() if v]
    return out | {"grade": g["grade"], "score": g["score"], "risk": g["risk"], "why": g["why"],
                  "met": len(agree), "total": len(flags), "flags": flags,
                  "thesis": f"The {tf} {z['kind']} at {price:g} holds. "
                            + (f"Checks that agree: {', '.join(agree)}." if agree else "No chart check agrees."),
                  "invalidation": f"The stop at {stop:g}, past the {z['kind']}. Unfilled, the order ends at its time limit or "
                                  f"when the price reaches {out['targets'][0]:g} first.",
                  "against": f"{against} {UNTESTED}{_costs(out)}"}


def row_for(coin: dict[str, Any], side: str, kind: str) -> dict[str, Any] | None:
    """One side of a scan's `coins` entry in the shape of a setup row, for the forward-test record."""
    plan = coin.get(side)
    return plan and {"symbol": coin["symbol"], "side": side, "strategy": f"Level limits, {kind}", "spec": SPEC + kind,
                     "tf": PLAN_TF[kind], "strategy_grade": None, "fired": False, "missing": None, "hold": None,
                     "watch_only": False, "plan": {"limit": plan},
                     **{k: plan[k] for k in ("grade", "risk", "rr", "met", "total", "flags", "why")}}
