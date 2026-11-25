"""Native bar-by-bar backtester for YAML strategies.

Why native (alongside backtesting.py): exact control over what matters for honest results.
- Signals on bar close → fill at NEXT bar open (no lookahead), with slippage.
- Stop and target checked intrabar; if both are touched in one bar the STOP is assumed first.
- Gaps through the stop fill at the open (worse than the stop).
- Risk-based sizing (risk % of equity ÷ stop distance), notional cap, lot rounding (IDX = 100).
- Fees per side on notional (asymmetric buy/sell supported), slippage in bps.
- One position at a time per symbol. R-multiples recorded for every trade.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.strategies.spec import StrategySpec, build_signals, target_distance
from edgewise.ta.indicators import atr as atr_fn

ROOT = Path(__file__).resolve().parents[3]


@dataclass
class Costs:
    buy_fee_pct: float = 0.1
    sell_fee_pct: float = 0.1
    slippage_bps: float = 5.0
    lot_size: float = 0.0  # 0 = fractional quantities allowed

    @classmethod
    def from_spec(cls, spec: StrategySpec) -> Costs:
        if isinstance(spec.costs, dict):
            fee = float(spec.costs.get("fee_pct", 0.1))
            return cls(float(spec.costs.get("buy_fee_pct", fee)), float(spec.costs.get("sell_fee_pct", fee)),
                       float(spec.costs.get("slippage_bps", 5)), float(spec.costs.get("lot_size", 0)))
        cfg = yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))
        m = cfg.get(spec.market, {})
        fees, slip = m.get("fees", {}) or {}, m.get("slippage_bps", m.get("slippage_ticks", 5))
        if spec.market == "idx":
            return cls(float(fees.get("buy_pct", 0.15)), float(fees.get("sell_pct", 0.25)), 10.0,
                       float(m.get("lot_size", 100)))
        if spec.market == "crypto":
            tier = spec.raw.get("crypto_tier", "majors")
            slip = (m.get("slippage_bps") or {}).get(tier, 5)
            fee = float(fees.get("spot_taker_pct", 0.1))
            return cls(fee, fee, float(slip), 0.0)
        if spec.market in ("forex", "commodity"):
            from edgewise.data import instruments  # tier (spread bps) from the first symbol's group

            r = instruments.row(spec.symbols[0]) if spec.symbols else None
            tiers = m["slippage_bps"]
            slip = tiers.get(spec.raw.get("cost_tier") or (r or {}).get("tier"), max(tiers.values()))  # unknown: worst tier
            fee = float(fees.get("pct", 0.0) or 0.0)
            return cls(fee, fee, float(slip), 0.0)
        fee = float(fees.get("pct", 0.0) or 0.0)
        return cls(fee, fee, float(slip if isinstance(slip, (int, float)) else 2), 1.0)

    def scaled(self, k: float) -> Costs:
        return Costs(self.buy_fee_pct * k, self.sell_fee_pct * k, self.slippage_bps * k, self.lot_size)


@dataclass
class Result:
    spec: StrategySpec
    symbol: str
    trades: pd.DataFrame
    equity: pd.Series
    signals: pd.DataFrame
    costs: Costs
    params: dict[str, Any] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)  # extra run facts (stop-order mode: day and fill counters)


def perp_problem(symbol: str) -> str | None:
    """Why a perpetual can't be backtested yet, or None. Perps pay or earn funding every 8 hours and the engine does
    not model it, so a result would leave out a real cost (CLAUDE.md: realistic costs)."""
    if symbol.upper().endswith(".P"):
        return (f"{symbol} is a perpetual contract. Its backtest needs funding payments, which the engine does not "
                "model yet, so the result would leave out a real cost. Test the spot pair instead "
                f"({symbol[:-2]}).")
    return None


def run(spec: StrategySpec, df: pd.DataFrame, symbol: str, costs: Costs | None = None) -> Result:
    if why := perp_problem(symbol):
        raise ValueError(why)
    costs = costs or Costs.from_spec(spec)
    if spec.raw.get("orders"):  # pending stop-order strategies (docs/strategy-dsl.md): their own bar loop
        from edgewise.backtest.orders import run_orders

        return run_orders(spec, df, symbol, costs)
    sig = build_signals(spec, df)
    risk = spec.risk
    equity0 = float(risk.get("initial_equity", 10_000))
    risk_pct = float(risk.get("risk_per_trade_pct", 1.0)) / 100
    max_pos = float(risk.get("max_position_pct", 100)) / 100
    tstop = spec.exit.get("time_stop_bars")
    # soft time stop: after this many bars, leave at the next open on the first close in profit (Rassam's "aim to close
    # after 7 days"); `time_stop_bars` stays the hard limit
    soft = spec.exit.get("soft_time_stop_bars")
    tgt = spec.exit.get("target", {"type": "rr", "value": 2})
    atr14 = atr_fn(df, 14).to_numpy()

    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    le, se = sig["long_entry"].to_numpy(bool), sig["short_entry"].to_numpy(bool)
    xl, xs = np.asarray(sig["exit_long"], bool), np.asarray(sig["exit_short"], bool)
    sd = sig["stop_dist"].to_numpy(float)
    sd_short = sig["stop_dist_short"].to_numpy(float) if "stop_dist_short" in sig else sd
    lscore, sscore = sig["long_score"].to_numpy(float), sig["short_score"].to_numpy(float)
    slip = costs.slippage_bps / 10_000
    idx = df.index

    cash, pos = equity0, None
    trades: list[dict[str, Any]] = []
    eq = np.empty(len(df))

    def close_pos(i: int, price: float, reason: str) -> None:
        nonlocal cash, pos
        d = pos["dir"]
        fill = price * (1 - slip) if d == 1 else price * (1 + slip)
        fee = abs(fill * pos["qty"]) * ((costs.sell_fee_pct if d == 1 else costs.buy_fee_pct) / 100)
        pnl = d * (fill - pos["entry"]) * pos["qty"] - pos["entry_fee"] - fee
        cash += d * (fill - pos["entry"]) * pos["qty"] - fee
        # MFE / MAE: best and worst price while open, in R. An intrabar stop or target caps its side at the exit
        # price (the rest of that bar happened after the exit); an exit at the open leaves that bar out.
        hi, lo = pos.get("hi", pos["entry"]), pos.get("lo", pos["entry"])
        if reason in ("stop", "target"):
            hi, lo = (min(hi, price), lo) if (reason == "target") == (d == 1) else (hi, max(lo, price))
        per = pos["risk_amt"] / pos["qty"] if pos["qty"] else 0.0
        best, worst = (hi, lo) if d == 1 else (lo, hi)
        trades.append({"entry_time": idx[pos["i"]], "exit_time": idx[i], "side": "long" if d == 1 else "short",
                       "entry": pos["entry"], "exit": fill, "stop": pos["stop"], "target": pos["target"],
                       "qty": pos["qty"], "pnl": pnl, "r": pnl / pos["risk_amt"] if pos["risk_amt"] else 0.0,
                       "bars": i - pos["i"] + 1, "reason": reason, "score": pos["score"],
                       "mfe_r": d * (best - pos["entry"]) / per if per else 0.0,
                       "mae_r": d * (worst - pos["entry"]) / per if per else 0.0})
        pos = None

    for i in range(len(df)):
        # 1) entries from the previous bar's signal, at this bar's open
        if pos is None and i > 0:
            d = 1 if le[i - 1] else (-1 if se[i - 1] else 0)
            dist = sd[i - 1] if d == 1 else sd_short[i - 1]
            if d and np.isfinite(dist) and dist > 0:
                entry = o[i] * (1 + slip) if d == 1 else o[i] * (1 - slip)
                stop = entry - d * dist
                tdist = target_distance(tgt, dist, c[i - 1], atr14[i - 1] if np.isfinite(atr14[i - 1]) else None)
                target = entry + d * tdist if np.isfinite(tdist) else np.nan
                equity_now = cash
                risk_amt = equity_now * risk_pct
                qty = min(risk_amt / dist, equity_now * max_pos / entry)
                if costs.lot_size >= 1:
                    qty = np.floor(qty / costs.lot_size) * costs.lot_size
                if qty > 0:
                    fee = entry * qty * ((costs.buy_fee_pct if d == 1 else costs.sell_fee_pct) / 100)
                    cash -= fee
                    pos = {"dir": d, "i": i, "entry": entry, "stop": stop, "target": target, "qty": qty,
                           "risk_amt": dist * qty, "entry_fee": fee,
                           "score": float(lscore[i - 1] if d == 1 else sscore[i - 1])}
        # 2) pending exits decided on the previous close (exit_when / time stop) → this open
        if pos is not None and i > pos["i"]:
            d = pos["dir"]
            if (d == 1 and xl[i - 1]) or (d == -1 and xs[i - 1]):
                close_pos(i, o[i], "exit_rule")
            elif tstop and (i - 1 - pos["i"] + 1) >= int(tstop):
                close_pos(i, o[i], "time_stop")
            elif soft and (i - 1 - pos["i"] + 1) >= int(soft) and d * (c[i - 1] - pos["entry"]) > 0:
                close_pos(i, o[i], "soft_time_stop")
        # 3) intrabar stop / target (stop first when both touched)
        if pos is not None:
            pos["hi"], pos["lo"] = max(pos.get("hi", h[i]), h[i]), min(pos.get("lo", l[i]), l[i])  # for MFE / MAE
            d, stop, target = pos["dir"], pos["stop"], pos["target"]
            if d == 1:
                if o[i] <= stop:
                    close_pos(i, o[i], "stop_gap")
                elif l[i] <= stop:
                    close_pos(i, stop, "stop")
                elif np.isfinite(target) and h[i] >= target:
                    close_pos(i, max(target, o[i]) if o[i] >= target else target, "target")
            else:
                if o[i] >= stop:
                    close_pos(i, o[i], "stop_gap")
                elif h[i] >= stop:
                    close_pos(i, stop, "stop")
                elif np.isfinite(target) and l[i] <= target:
                    close_pos(i, min(target, o[i]) if o[i] <= target else target, "target")
        # 4) mark to market
        eq[i] = cash + (pos["dir"] * (c[i] - pos["entry"]) * pos["qty"] if pos else 0.0)

    if pos is not None:
        close_pos(len(df) - 1, c[-1], "end_of_data")
        eq[-1] = cash

    tdf = pd.DataFrame(trades)
    return Result(spec=spec, symbol=symbol, trades=tdf, equity=pd.Series(eq, index=idx, name="equity"),
                  signals=sig, costs=costs)
