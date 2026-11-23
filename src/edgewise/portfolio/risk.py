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
    return "idx" if prefix == "IDX" else "crypto" if prefix in CRYPTO_PREFIXES else "us"


def _positive(name: str, v: Any) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v <= 0:
        raise ValueError(f"{name} must be a positive number.")
    return float(v)


def _floor(x: float, step: float) -> float:
    return round(math.floor(x / step + 1e-9) * step, 6)  # 1e-9 absorbs float noise on exact multiples


def _fees(market: str, m: dict[str, Any]) -> tuple[float, float]:
    """(buy_pct, sell_pct) per side from config/markets.yaml."""
    f = m.get("fees") or {}
    if market == "idx":
        return float(f.get("buy_pct", 0)), float(f.get("sell_pct", 0))
    pct = float(f.get("spot_taker_pct" if market == "crypto" else "pct", 0) or 0)
    return pct, pct


def plan(symbol: str, side: str, entry: float, stop: float, targets: list[float],
         equity: float) -> dict[str, Any]:
    """Size the trade and run the checks. Raises ValueError (plain sentence) on bad input."""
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
    risk_pct, max_pct, min_rr = (float(acct["risk_per_trade_pct"]), float(pos["max_position_pct"]),
                                 float(pos["min_reward_risk"]))

    risk_amount = equity * risk_pct / 100
    dist = abs(entry - stop)
    qty = _floor(min(risk_amount / dist, equity * max_pct / 100 / entry), step)
    value = qty * entry
    value_pct = 100 * value / equity

    buy_pct, sell_pct = _fees(market, m)
    entry_pct, exit_pct = (buy_pct, sell_pct) if side == "long" else (sell_pct, buy_pct)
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
              value_pct <= max_pct + 1e-9, value_pct, max_pct),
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


def _round(x: Any) -> Any:
    if isinstance(x, dict):
        return {k: _round(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_round(v) for v in x]
    return round(x, 6) if isinstance(x, float) else x
