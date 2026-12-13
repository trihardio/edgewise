"""Trade planner maths: size a trade from the risk limits and check it against them.

Pure function over two config files (`config/markets.yaml`, `config/risk.yaml`), read once.
It never places or sends anything.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from edgewise.data.instruments import MARKET_OF_PREFIX
from edgewise.data.market import CEX

ROOT = Path(__file__).resolve().parents[3]
CRYPTO_PREFIXES = set(CEX) | {"DEX"}
CRYPTO_STEP = 1e-6  # smallest crypto quantity we size to


@lru_cache(maxsize=1)
def _config() -> tuple[dict[str, Any], dict[str, Any]]:
    def read(name: str) -> dict[str, Any]:
        return yaml.safe_load((ROOT / "config" / name).read_text(encoding="utf-8")) or {}

    return read("markets.yaml"), read("risk.yaml")


def market_of(symbol: str) -> str:
    prefix = symbol.partition(":")[0].upper() if ":" in symbol else ""
    return ("idx" if prefix == "IDX" else "crypto" if prefix in CRYPTO_PREFIXES
            else MARKET_OF_PREFIX.get(prefix, "us"))


def _positive(name: str, v: Any) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
        raise ValueError(f"{name} must be a positive number.")
    return float(v)


def _floor(x: float, step: float) -> float:
    return round(math.floor(x / step + 1e-9) * step, 6)  # 1e-9 absorbs float noise on exact multiples


def _fees(market: str, m: dict[str, Any], symbol: str = "") -> tuple[float, float]:
    """(buy_pct, sell_pct) per side from config/markets.yaml."""
    f = m.get("fees") or {}
    if market == "idx":
        return float(f.get("buy_pct", 0)), float(f.get("sell_pct", 0))
    if market == "crypto":
        from edgewise.backtest.engine import crypto_fee
        pct = crypto_fee(symbol, f)
    else:
        pct = float(f.get("pct", 0) or 0)
    return pct, pct


def plan(symbol: str, side: str, entry: float, stop: float, targets: list[float],
         equity: float, leverage: float = 1.0, risk_pct: float | None = None) -> dict[str, Any]:
    """Size the trade and run the checks. Raises ValueError (plain sentence) on bad input. With `leverage` (paper
    margin trades, portfolio/leverage.py) the max position size counts the margin, position value ÷ leverage.
    `risk_pct` (the forward-testing bot) may be lower than `risk_per_trade_pct` in config/risk.yaml; a higher value
    is cut to that limit."""
    side = str(side).strip().lower()
    if side not in ("long", "short"):
        raise ValueError("Side must be 'long' or 'short'.")
    entry, stop, equity = _positive("Entry", entry), _positive("Stop", stop), _positive("Equity", equity)
    targets = [_positive("Each target", t) for t in targets]
    if entry == stop:
        raise ValueError("Entry and stop must be different prices.")
    d = 1 if side == "long" else -1
    for t in targets:
        if (t - entry) * d <= 0:
            raise ValueError(f"Target {t:g} must be {'above' if d == 1 else 'below'} entry "
                             f"for a {side}.")

    markets, limits = _config()
    market = market_of(symbol)
    m = markets.get(market) or {}
    acct, pos = limits["account"], limits["position"]
    lot = float(m.get("lot_size", 0) or 0)
    step = lot if lot >= 1 else CRYPTO_STEP
    limit, max_pct, min_rr = (float(acct["risk_per_trade_pct"]), float(pos["max_position_pct"]),
                              float(pos["min_reward_risk"]))
    risk_pct = limit if risk_pct is None else min(_positive("Risk %", risk_pct), limit)

    risk_amount = equity * risk_pct / 100
    dist = abs(entry - stop)
    lev = max(1.0, float(leverage))
    buy_pct, sell_pct = _fees(market, m, symbol)
    entry_pct, exit_pct = (buy_pct, sell_pct) if side == "long" else (sell_pct, buy_pct)
    per_unit = dist + entry * entry_pct / 100 + stop * exit_pct / 100  # fees too: risk.yaml's limit is the loss at the stop
    qty = _floor(min(risk_amount / per_unit, equity * max_pct / 100 * lev / entry), step)
    value = qty * entry
    value_pct = 100 * value / equity
    margin_pct = value_pct / lev

    entry_fee, exit_fee = value * entry_pct / 100, qty * stop * exit_pct / 100
    stop_ok = (stop - entry) * d < 0
    # no reward:risk when the stop is on the winning side: there is no loss to measure against
    out_targets = [{"price": t, "rr": abs(t - entry) / dist if stop_ok else None,
                    "profit": qty * abs(t - entry)} for t in targets]
    first_rr = out_targets[0]["rr"] if out_targets else None

    def check(id_: str, label: str, ok: bool, value: Any = None, limit: Any = None) -> dict[str, Any]:
        return {"id": id_, "label": label, "pass": bool(ok), "value": value, "limit": limit}

    checks = [
        check("stop_side", "Stop is on the losing side of entry", stop_ok),
        check("short_allowed", "Shorting is allowed on this market",
              side == "long" or bool(m.get("short_selling", True))),
        check("min_reward_risk", "First target meets the minimum reward:risk",
              first_rr is not None and first_rr >= min_rr - 1e-9, first_rr, min_rr),
        check("max_position_pct", "Position fits the max position size",
              margin_pct <= max_pct + 1e-9, margin_pct, max_pct),
        check("size_nonzero", "Size is at least one tradable unit", qty > 0, qty, step),
    ]
    out = {
        "market": market, "currency": m.get("currency") or m.get("quote_currency"),
        "lot_size": lot, "risk_per_trade_pct": risk_pct, "risk_amount": risk_amount,
        "stop_distance": dist, "qty": qty, "lots": qty / lot if lot >= 1 else None,
        "position_value": value, "position_pct": value_pct,
        "fees": {"buy_pct": buy_pct, "sell_pct": sell_pct, "entry": entry_fee,
                 "exit_at_stop": exit_fee},
        "loss_at_stop": qty * dist + entry_fee + exit_fee,
        "targets": out_targets, "checks": checks, "ok": all(c["pass"] for c in checks)}
    return _round(out)


SCENARIOS = (("low", "low_points", "Calm day (80% band, low)"), ("median", None, "Forecast (median)"),
             ("high", "high_points", "Wild day (80% band, high)"))
NOT_CHECKED = ["max_open_risk_pct", "max_daily_loss_pct", "buckets", "correlation", "min_reward_risk"]


def range_size(fc: dict[str, Any], equity: float, stop_pct: float = 50.0, contract: str | None = None,
               risk_pct: float | None = None) -> dict[str, Any]:
    """Size a trade from a range forecast (`edgewise.quant.range.forecast`).

    The stop sits `stop_pct` % of the forecast range away from entry (the trader's assumption, not a model output);
    size = risk amount / stop distance, rounded down, then capped by `max_position_pct`. `risk_pct` may be lower
    than `risk_per_trade_pct` in config/risk.yaml, never higher: a higher value is cut to the limit and fails its
    check. One row per scenario: the 80% band's low, the median, the band's high. No fees or margin (broker-specific).
    Limits that need the open positions (NOT_CHECKED) are not checked here. Raises ValueError on bad input."""
    from edgewise.quant.range import exceed  # local: keeps the planner's import light

    equity, stop_pct = _positive("Equity", equity), _positive("Stop % of range", stop_pct)
    _, limits = _config()
    limit, max_pct = float(limits["account"]["risk_per_trade_pct"]), float(limits["position"]["max_position_pct"])
    asked = limit if risk_pct is None else _positive("Risk %", risk_pct)
    used = min(asked, limit)
    specs = fc["contracts"]
    spec = next((c for c in specs if c["symbol"] == str(contract or "").upper()), None) if contract else (specs[0] if specs else None)
    if contract and spec is None:
        raise ValueError(f"Unknown contract '{str(contract)[:12]}' for {fc['key']}. Known: {', '.join(c['symbol'] for c in specs) or 'none'}.")
    # no contract (an index): one unit = one index point of exposure, so the row reads as a position value
    per_point, step = (float(spec["per_point"]), float(spec["step"])) if spec else (1.0, CRYPTO_STEP)
    close, risk_amount = float(fc["close"]), equity * used / 100
    unit_value = close * per_point
    by_cap = _floor(equity * max_pct / 100 / unit_value, step)
    rows = []
    for key, field, label in SCENARIOS:
        pts = float(fc["band80"][field] if field else fc["median"]["points"])
        stop = pts * stop_pct / 100
        by_risk = _floor(risk_amount / (stop * per_point), step)
        qty = min(by_risk, by_cap)
        rows.append({"scenario": key, "label": label, "range_points": pts, "stop_points": stop,
                     "stop_pct_of_price": 100 * stop / close, "range_exceeds_stop": exceed(fc, stop),
                     "qty_by_risk": by_risk, "qty_by_cap": by_cap, "qty": qty,
                     "binding": "max_position_pct" if by_cap < by_risk else "risk_per_trade_pct",
                     "risk_amount": qty * stop * per_point, "risk_pct": 100 * qty * stop * per_point / equity,
                     "position_value": qty * unit_value, "position_pct": 100 * qty * unit_value / equity})
    mid = rows[1]
    checks = [
        {"id": "risk_per_trade_pct", "label": "Risk per trade is within the limit", "pass": asked <= limit + 1e-9,
         "value": asked, "limit": limit},
        {"id": "max_position_pct", "label": "Position fits the max position size",
         "pass": mid["position_pct"] <= max_pct + 1e-9, "value": mid["position_pct"], "limit": max_pct},
        {"id": "size_nonzero", "label": "Size is at least one tradable unit", "pass": mid["qty"] > 0,
         "value": mid["qty"], "limit": step},
    ]
    return _round({"key": fc["key"], "for_date": fc["for_date"], "close": close, "equity": equity,
                   "contract": spec["symbol"] if spec else None, "per_point": per_point, "step": step,
                   "stop_pct": stop_pct, "risk_pct_asked": asked, "risk_pct_used": used, "risk_per_trade_pct": limit,
                   "max_position_pct": max_pct, "risk_amount": risk_amount, "rows": rows, "checks": checks,
                   "ok": all(c["pass"] for c in checks), "not_checked": NOT_CHECKED})


def _round(x: Any) -> Any:
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_round(v) for v in x]
    return round(x, 6) if isinstance(x, float) else x
