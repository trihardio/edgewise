"""Pending stop-order mode for the native engine (YAML key `orders:`, docs/strategy-dsl.md "Stop-order strategies").

Every day at `place_at` (wall clock in `place_tz`) the engine reads each leg's entry and stop LEVEL from DSL expressions
on the last bar that had CLOSED by then (so no lookahead), places the stop orders, and lets them live until `flat_at`
(wall clock in `flat_tz`, DST-aware). At `flat_at` every open leg is closed and every unfilled order is cancelled.

- Legs are independent (no OCO): a fill never cancels the other order, and both legs can be open at once.
- Each order is one-shot: after its leg closes it is not re-armed the same day.
- Fill: a bar whose open is already beyond the level fills at the open (worse); otherwise at the level.
  Slippage and fees as in engine.Costs.
- Stop = the level expression given for that leg. Target = `exit.target` measured from the ACTUAL fill.
- One bar that fills an order AND touches its stop: the stop is assumed hit (worst case) and the bar is counted
  as ambiguous (`meta["orders"]["ambiguous_entry_bars"]`). Both orders can trigger in one bar: both legs open.
- Flat time: the bar that contains `flat_at` is the last active bar. Fills and exits inside it are simulated as usual,
  then open legs close at that bar's CLOSE (up to one bar length after `flat_at`: bar granularity limit).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd

from edgewise.backtest.engine import Costs, Result
from edgewise.strategies.expr import Evaluator
from edgewise.strategies.spec import StrategySpec, target_distance
from edgewise.ta.indicators import atr as atr_fn

_HHMM = re.compile(r"([01]?\d|2[0-3]):([0-5]\d)")
_UNIT = {"m": "min", "h": "h", "d": "D", "w": "W"}
_KEYS = {"place_at", "place_tz", "flat_at", "flat_tz", "when", "long", "short"}
SIDES = (("long", 1), ("short", -1))


@dataclass(frozen=True)
class OrdersCfg:
    place_at: str
    place_tz: str
    flat_at: str
    flat_tz: str
    when: str | None
    legs: dict[str, tuple[str, str]]  # side -> (entry level expr, stop level expr)


def parse(raw: dict[str, Any]) -> OrdersCfg:
    if not isinstance(raw, dict):
        raise TypeError("orders: must be a mapping")
    if extra := set(raw) - _KEYS:
        raise ValueError(f"orders: unknown key(s) {sorted(extra)}. Allowed: {sorted(_KEYS)}")
    for k in ("place_at", "flat_at"):
        if not _HHMM.fullmatch(str(raw.get(k, ""))):
            raise ValueError(f"orders.{k} must be a wall-clock time 'HH:MM', got {raw.get(k)!r}")
    legs: dict[str, tuple[str, str]] = {}
    for side, _ in SIDES:
        if raw.get(side):
            leg = raw[side]
            if not isinstance(leg, dict) or not leg.get("entry") or not leg.get("stop"):
                raise ValueError(f"orders.{side} needs 'entry' and 'stop' level expressions")
            legs[side] = (str(leg["entry"]), str(leg["stop"]))
    if not legs:
        raise ValueError("orders: define orders.long and/or orders.short")
    ptz = str(raw.get("place_tz", "UTC"))
    ftz = str(raw.get("flat_tz", ptz))
    for tz in (ptz, ftz):  # fail early on a typo
        try:
            pd.Timestamp("2024-01-01").tz_localize(tz)
        except (KeyError, ValueError) as e:
            raise ValueError(f"orders: unknown timezone {tz!r}") from e
    return OrdersCfg(str(raw["place_at"]), ptz, str(raw["flat_at"]), ftz,
                     str(raw["when"]) if raw.get("when") else None, legs)


def bar_delta(tf: str) -> pd.Timedelta:
    m = re.fullmatch(r"(\d+)([mhdw])", str(tf).lower())
    if not m:
        raise ValueError(f"orders mode needs a fixed timeframe like 5m, 15m, 1h, 1d. Got '{tf}'")
    return pd.Timedelta(int(m[1]), _UNIT[m[2]])


def _at(day: date, hhmm: str, tz: str) -> pd.Timestamp:
    h, m = (int(x) for x in hhmm.split(":"))
    ts = pd.Timestamp(year=day.year, month=day.month, day=day.day, hour=h, minute=m)
    return ts.tz_localize(tz, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC")


def windows(idx: pd.DatetimeIndex, delta: pd.Timedelta, cfg: OrdersCfg) -> list[dict[str, Any]]:
    """One window per calendar day (in place_tz): placement instant, flat instant, active bars [lo, hi), sampling bar j."""
    first, last = idx[0].tz_convert(cfg.place_tz).date(), idx[-1].tz_convert(cfg.place_tz).date()
    ends = idx + delta
    out = []
    for d in pd.date_range(first - timedelta(days=1), last + timedelta(days=1)).date:
        place = _at(d, cfg.place_at, cfg.place_tz)
        local = place.tz_convert(cfg.flat_tz)
        flat = _at(local.date(), cfg.flat_at, cfg.flat_tz)
        if flat <= place:
            flat = _at(local.date() + timedelta(days=1), cfg.flat_at, cfg.flat_tz)
        lo, hi = int(idx.searchsorted(place, "left")), int(idx.searchsorted(flat, "left"))
        out.append({"day": d, "place": place, "flat": flat, "lo": lo, "hi": hi,
                    "j": int(ends.searchsorted(place, "right")) - 1})
    return [w for w in out if w["flat"] > idx[0] and w["place"] <= idx[-1]]  # days inside the data span


def _levels(spec: StrategySpec, df: pd.DataFrame, cfg: OrdersCfg) -> tuple[dict, np.ndarray | None]:
    ev = Evaluator(df)
    for name, expr in spec.indicators.items():
        ev.vars[name] = ev.eval(expr)

    def arr(expr: str) -> np.ndarray:
        v = ev.eval(expr)
        return (v if isinstance(v, pd.Series) else pd.Series(float(v), index=df.index)).to_numpy(float)

    lv = {side: (arr(e), arr(s)) for side, (e, s) in cfg.legs.items()}
    return lv, (ev.eval_bool(cfg.when).to_numpy(bool) if cfg.when else None)


def validate_orders(spec: StrategySpec, df: pd.DataFrame) -> list[str]:
    """Problems for `make validate`: bad keys, expressions that fail, or no day that ever places an order."""
    try:
        cfg = parse(spec.raw["orders"])
        idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
        lv, when = _levels(spec, df.set_axis(idx), cfg)
        ws = [w for w in windows(idx, bar_delta(spec.timeframe), cfg) if w["j"] >= 0 and w["hi"] > w["lo"]]
    except (ValueError, KeyError) as e:
        return [f"orders: {e}"]
    placed = 0
    for w in ws:
        j = w["j"]
        if when is not None and not when[j]:
            continue
        for side, d in SIDES:
            if side in lv and np.isfinite([lv[side][0][j], lv[side][1][j]]).all():
                placed += 1
    return [] if placed else ["orders: no day places an order on this data. Check the level expressions and `when`."]


def run_orders(spec: StrategySpec, df: pd.DataFrame, symbol: str, costs: Costs) -> Result:
    cfg = parse(spec.raw["orders"])
    idx = df.index if df.index.tz is not None else df.index.tz_localize("UTC")
    df = df.set_axis(idx)
    risk = spec.risk
    equity0 = float(risk.get("initial_equity", 10_000))
    risk_pct = float(risk.get("risk_per_trade_pct", 1.0)) / 100
    max_pos = float(risk.get("max_position_pct", 100)) / 100
    tgt = spec.exit.get("target", {"type": "rr", "value": 2})
    slip = costs.slip  # a fraction of the fill price (whole ticks on IDX)
    atr14 = atr_fn(df, 14).to_numpy()
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    lv, when = _levels(spec, df, cfg)
    ws = windows(idx, bar_delta(spec.timeframe), cfg)

    cash = equity0
    trades: list[dict[str, Any]] = []
    eq = np.full(len(df), np.nan)
    m = {"days_total": 0, "days_no_bars": 0, "days_skipped_when": 0, "days_skipped_levels": 0, "days_placed": 0,
         "legs_placed": 0, "legs_filled": 0, "legs_cancelled_unfilled": 0, "ambiguous_entry_bars": 0,
         "stop_and_target_same_bar": 0, "gap_fills": 0}
    daily: list[dict[str, Any]] = []

    def close_leg(leg: dict[str, Any], i: int, price: float, reason: str) -> None:
        nonlocal cash
        d = leg["dir"]
        fill = price * (1 - slip(price)) if d == 1 else price * (1 + slip(price))
        fee = abs(fill * leg["qty"]) * ((costs.sell_fee_pct if d == 1 else costs.buy_fee_pct) / 100)
        pnl = d * (fill - leg["entry"]) * leg["qty"] - leg["entry_fee"] - fee
        cash += d * (fill - leg["entry"]) * leg["qty"] - fee
        trades.append({"entry_time": idx[leg["i"]], "exit_time": idx[i], "side": leg["side"], "entry": leg["entry"],
                       "exit": fill, "stop": leg["stop"], "target": leg["target"], "qty": leg["qty"], "pnl": pnl,
                       "r": pnl / leg["risk_amt"] if leg["risk_amt"] else 0.0, "bars": i - leg["i"] + 1,
                       "reason": reason, "score": 0.0, "ambiguous": leg["ambiguous"], "day": str(leg["day"])})
        leg["state"] = "done"
        leg["pnl"] = pnl

    def exits(leg: dict[str, Any], i: int, first_bar: bool) -> None:
        """Stop first when both are touched. `first_bar`: the fill bar (no gap-through-stop at its open)."""
        d, stop, target = leg["dir"], leg["stop"], leg["target"]
        hit_stop = (l[i] <= stop) if d == 1 else (h[i] >= stop)
        hit_tgt = np.isfinite(target) and ((h[i] >= target) if d == 1 else (l[i] <= target))
        if hit_stop and hit_tgt:
            m["stop_and_target_same_bar"] += 1
        if hit_stop:
            gap = (not first_bar) and ((o[i] <= stop) if d == 1 else (o[i] >= stop))
            close_leg(leg, i, o[i] if gap else stop, "stop_gap" if gap else "stop")
        elif hit_tgt:
            gap = (o[i] >= target) if d == 1 else (o[i] <= target)
            close_leg(leg, i, (o[i] if gap and not first_bar else target), "target")

    last = 0
    for w in ws:
        eq[last:w["lo"]] = cash  # no position outside a window
        last = max(last, w["lo"])
        m["days_total"] += 1
        lo, hi, j = w["lo"], w["hi"], w["j"]
        if hi <= lo:
            m["days_no_bars"] += 1
            continue
        if j < 0 or (when is not None and not when[j]):
            m["days_skipped_when" if j >= 0 else "days_skipped_levels"] += 1
            continue
        legs: dict[str, dict[str, Any]] = {}
        for side, d in SIDES:
            if side not in lv:
                continue
            level, stop = lv[side][0][j], lv[side][1][j]
            if np.isfinite(level) and np.isfinite(stop) and ((level > stop) if d == 1 else (level < stop)):
                legs[side] = {"side": side, "dir": d, "level": float(level), "stop": float(stop), "state": "pending",
                              "ambiguous": False, "day": w["day"]}
        if not legs:
            m["days_skipped_levels"] += 1
            continue
        m["days_placed"] += 1
        m["legs_placed"] += len(legs)
        hi_lv = max(x["level"] for x in legs.values())
        lo_lv = min(x["level"] for x in legs.values())
        start_cash = cash
        for i in range(lo, hi):
            equity_now = cash
            for leg in legs.values():
                d = leg["dir"]
                if leg["state"] == "pending":
                    lvl = leg["level"]
                    gap = (o[i] >= lvl) if d == 1 else (o[i] <= lvl)
                    touched = (h[i] >= lvl) if d == 1 else (l[i] <= lvl)
                    if not (gap or touched):
                        continue
                    raw = o[i] if gap else lvl
                    entry = raw * (1 + slip(raw)) if d == 1 else raw * (1 - slip(raw))
                    dist = d * (entry - leg["stop"])
                    if not (np.isfinite(dist) and dist > 0):
                        leg["state"] = "done"
                        continue
                    tdist = target_distance(tgt, dist, c[i - 1] if i else c[i],
                                            atr14[i - 1] if i and np.isfinite(atr14[i - 1]) else None)
                    qty = min(equity_now * risk_pct / dist, equity_now * max_pos / entry)
                    if costs.lot_size >= 1:
                        qty = np.floor(qty / costs.lot_size) * costs.lot_size
                    if qty <= 0:
                        leg["state"] = "done"
                        continue
                    fee = entry * qty * ((costs.buy_fee_pct if d == 1 else costs.sell_fee_pct) / 100)
                    cash -= fee
                    leg.update(state="open", i=i, entry=entry, qty=qty, entry_fee=fee, risk_amt=dist * qty,
                               target=entry + d * tdist if np.isfinite(tdist) else np.nan)
                    m["legs_filled"] += 1
                    m["gap_fills"] += int(gap)
                    if not gap and ((l[i] <= leg["stop"]) if d == 1 else (h[i] >= leg["stop"])):
                        leg["ambiguous"] = True  # the touch of the stop may have come before the fill: assume after
                        m["ambiguous_entry_bars"] += 1
                    exits(leg, i, first_bar=True)
                elif leg["state"] == "open":
                    exits(leg, i, first_bar=False)
            if i == hi - 1:
                for leg in legs.values():
                    if leg["state"] == "open":
                        close_leg(leg, i, c[i], "flat_time")
                    elif leg["state"] == "pending":
                        m["legs_cancelled_unfilled"] += 1
            eq[i] = cash + sum(x["dir"] * (c[i] - x["entry"]) * x["qty"] for x in legs.values() if x["state"] == "open")
        last = hi
        filled = [x for x in legs.values() if "entry" in x]
        daily.append({"day": w["day"], "range_high": hi_lv, "range_low": lo_lv, "range": hi_lv - lo_lv,
                      "range_pct": 100 * (hi_lv - lo_lv) / c[j], "legs_filled": len(filled),
                      "both_legs": len(filled) == 2, "pnl": cash - start_cash, "start_equity": start_cash,
                      "r": sum(x["pnl"] / x["risk_amt"] for x in filled if "pnl" in x)})
    eq[last:] = cash

    tdf = pd.DataFrame(trades)
    if len(tdf):
        tdf = tdf.sort_values(["entry_time", "side"], kind="stable").reset_index(drop=True)
    m["days_both_legs"] = int(sum(r["both_legs"] for r in daily))
    m["days_with_fill"] = int(sum(r["legs_filled"] > 0 for r in daily))
    return Result(spec=spec, symbol=symbol, trades=tdf, equity=pd.Series(eq, index=idx, name="equity"),
                  signals=pd.DataFrame(index=idx), costs=costs, meta={"orders": m, "daily": pd.DataFrame(daily)})


def summary(res: Result, max_daily_loss_pct: float) -> dict[str, Any]:
    """Facts for the report: long vs short legs, range size, and how often a day lost more than the daily limit."""
    t, d = res.trades, res.meta["daily"]
    by_side = {}
    for side, _ in SIDES:
        x = t[t["side"] == side] if len(t) else t
        win, loss = (x[x["pnl"] > 0]["pnl"].sum(), -x[x["pnl"] <= 0]["pnl"].sum()) if len(x) else (0.0, 0.0)
        by_side[side] = {"trades": len(x), "win_rate_pct": 100 * float((x["pnl"] > 0).mean()) if len(x) else 0.0,
                         "expectancy_r": float(x["r"].mean()) if len(x) else 0.0, "sum_r": float(x["r"].sum()) if len(x) else 0.0,
                         "profit_factor": float(win / loss) if loss > 0 else float("inf")}
    day_pct = 100 * d["pnl"] / d["start_equity"] if len(d) else pd.Series(dtype=float)
    return {"by_side": by_side, "range_mean": float(d["range"].mean()), "range_median": float(d["range"].median()),
            "range_pct_mean": float(d["range_pct"].mean()), "range_pct_median": float(d["range_pct"].median()),
            "max_daily_loss_pct": max_daily_loss_pct, "worst_day_pct": float(day_pct.min()),
            "days_over_daily_limit": int((day_pct <= -max_daily_loss_pct).sum()),
            "days_two_legs_lost": int((t[t["pnl"] <= 0].groupby("day").size() >= 2).sum()) if len(t) else 0}
