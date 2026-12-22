"""Native bar-by-bar backtester for YAML strategies.

Why native (alongside backtesting.py): exact control over what matters for honest results.
- Signals on bar close → fill at NEXT bar open (no lookahead), with slippage.
- Stop and target checked intrabar; if both are touched in one bar the STOP is assumed first.
- Gaps through the stop fill at the open (worse than the stop).
- Risk-based sizing (risk % of equity ÷ stop distance), notional cap, lot rounding (IDX = 100).
- Fees per side on notional (asymmetric buy/sell supported), slippage in bps.
- One position at a time per symbol. R-multiples recorded for every trade.
- IDX auto-rejection: a session of one price at a limit-size jump has no other side. No buy fills on a limit-up lock, and
  an exit due on a limit-down lock waits for the open of the first session that trades (`_locks`).
- Optional management (`exit.manage`, 2026-11-28): partial take-profits at R multiples (intrabar, after the stop
  check), a break-even move, SL+ steps (`lock`: the stop moves into profit), an ATR trailing stop, and an early
  take-profit (`take_early`: a rule true on a close in profit exits at the next open). Stop moves use closed bars only
  and apply from the next bar.
  A trade stays one row: its pnl and R include every partial fill; `partials` counts them.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from edgewise.strategies.expr import Evaluator
from edgewise.strategies.spec import (
    StrategySpec,
    _stop_distance,
    build_signals,
    check_entry,
    target_distance,
)
from edgewise.ta.indicators import atr as atr_fn

ROOT = Path(__file__).resolve().parents[3]
R_LEVELS = (1, 2, 3, 4, 5, 6, 8, 10)  # each trade records the first bar (1 = entry bar) its best price reached k R


@dataclass
class Costs:
    buy_fee_pct: float = 0.1
    sell_fee_pct: float = 0.1
    slippage_bps: float = 5.0
    lot_size: float = 0.0  # 0 = fractional quantities allowed
    # crypto perpetuals: % of the position's notional per 8 hours held, charged to longs and shorts alike (conservative:
    # real funding often pays shorts, but a squeeze can charge them far more). 0 elsewhere.
    funding_pct_8h: float = 0.0
    # IDX: slippage in whole ticks of the price's band (config idx.slippage_ticks, D-182); 0 = the flat slippage_bps.
    # One tick is a median 48-61 bps of an IDX price, against the 10 bps charged before (round 12, 2026-12-10).
    slippage_ticks: float = 0.0

    def slip(self, price: float) -> float:
        """Slippage as a fraction of `price`: whole IDX ticks at that price when set, else the flat bps."""
        if self.slippage_ticks and price > 0:
            from edgewise.screener.hunt import idx_tick  # hunt imports this module

            return self.slippage_ticks * idx_tick(price) / price
        return self.slippage_bps / 10_000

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
                       float(m.get("lot_size", 100)), 0.0, float(m.get("slippage_ticks", 1)))
        if spec.market == "crypto":
            tier = spec.raw.get("crypto_tier", "majors")
            slip = (m.get("slippage_bps") or {}).get(tier, 5)
            fee = crypto_fee(str(spec.symbols[0]) if spec.symbols else "", fees)
            return cls(fee, fee, float(slip), 0.0, float(m.get("funding_pct_8h", 0.0)))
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
        return Costs(self.buy_fee_pct * k, self.sell_fee_pct * k, self.slippage_bps * k, self.lot_size,
                     self.funding_pct_8h * k, self.slippage_ticks * k)


def crypto_fee(symbol: str, fees: dict[str, Any]) -> float:
    """Taker fee % a side for this symbol: a `.P` perpetual pays its exchange's perp fee, anything else the spot fee."""
    s = symbol.upper()
    spot = float(fees.get("spot_taker_pct", 0.1))
    if not s.endswith(".P"):
        return spot
    perp = fees.get("perp_taker_pct", spot)
    return float(fees.get("perp_taker_pct_bybit", perp) if s.startswith("BYBIT:") else perp)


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


def perp_problem(symbol: str, costs: Costs | None = None) -> str | None:
    """Why a perpetual can't be backtested, or None. Perps pay or earn funding every 8 hours (CLAUDE.md: realistic
    costs). The engine charges `funding_pct_8h` on every crypto position (config/markets.yaml, a floor: real funding
    swings with positioning), so a perp runs whenever its costs carry funding (2026-11-28, D-096: the Tester's
    all-coins batches) and is refused only when they don't (a spec with its own `costs:` block, or funding set to 0)."""
    if not symbol.upper().endswith(".P"):
        return None
    if costs is None:
        m = (yaml.safe_load((ROOT / "config" / "markets.yaml").read_text(encoding="utf-8")) or {}).get("crypto") or {}
        funding = float(m.get("funding_pct_8h") or 0)
    else:
        funding = costs.funding_pct_8h
    if funding > 0:
        return None
    return (f"{symbol} is a perpetual contract and these costs charge no funding (funding_pct_8h is 0), so the "
            f"result would leave out a real cost. Set crypto funding in config/markets.yaml or test {symbol[:-2]}.")


@functools.lru_cache(maxsize=8)
def _ltf_bars(symbol: str, tf: str, start: str, end: str | None) -> pd.DataFrame:
    """Lower-timeframe bars for entry.confirm, kept in memory: run_backtest runs the engine twice (costs and 2x costs)."""
    from edgewise.data.market import load_ohlcv

    return load_ohlcv(symbol, tf, start, end)


def _confirm_arrays(cf: dict[str, Any], ltf: pd.DataFrame, short: bool) -> dict[str, Any]:
    """entry.confirm on the lower-timeframe bars: triggers (true at a bar's close) and stop distances, per side."""
    ev = Evaluator(ltf.copy())
    def dist(s: Any) -> np.ndarray:
        return _stop_distance(s if isinstance(s, dict) else {"type": "expr", "value": s}, ltf, ev).to_numpy(float)
    out = {"t": ltf.index, "o": ltf["open"].to_numpy(float), "h": ltf["high"].to_numpy(float),
           "l": ltf["low"].to_numpy(float), "trig": {1: ev.eval_bool(cf["trigger"]).to_numpy(bool)},
           "sd": {1: dist(cf["stop"])}}
    if short:
        out["trig"][-1] = ev.eval_bool(cf["trigger_short"]).to_numpy(bool)
        out["sd"][-1] = dist(cf.get("stop_short") or cf["stop"])
    return out


LOCK_MOVE = 0.065  # the narrowest limits: 7% down (2020-23, late 2026) and 10% either way on the watch-list board; ticks round it lower


def _locks(symbol: str, o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(limit-up, limit-down) lock per bar, IDX only: open = high = low, at least LOCK_MOVE from the previous close."""
    no = np.zeros(len(c), dtype=bool)
    if not symbol.upper().startswith("IDX:") or len(c) < 2:
        return no, no
    move = np.concatenate([[0.0], o[1:] / c[:-1] - 1])
    one = (o == h) & (h == l)
    return one & (move >= LOCK_MOVE), one & (move <= -LOCK_MOVE)


def run(spec: StrategySpec, df: pd.DataFrame, symbol: str, costs: Costs | None = None,
        ltf: pd.DataFrame | None = None) -> Result:
    """`ltf`: the lower-timeframe bars for entry.confirm (loaded from the symbol when not given)."""
    costs = costs or Costs.from_spec(spec)
    if why := perp_problem(symbol, costs):
        raise ValueError(why)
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
    man = spec.exit.get("manage") or {}
    partials = sorted(({"r": float(x["at_r"]), "pct": float(x["pct"]) / 100} for x in man.get("partials") or []),
                      key=lambda x: x["r"])
    be_r = man.get("breakeven_at_r")
    be_r = None if be_r is None else float(be_r)
    locks = [(float(x["at_r"]), float(x["to_r"])) for x in man.get("lock") or []]
    early_min = float((man.get("take_early") or {}).get("min_r", 0.5))
    tr = man.get("trail") or {}
    tr_mult, tr_after = float(tr.get("mult", 0) or 0), float(tr.get("after_r", 0) or 0)
    tr_atr = atr_fn(df, int(tr.get("length", 14))).to_numpy() if tr_mult > 0 else None

    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    lock_up, lock_dn = _locks(symbol, o, h, l, c)
    le, se = sig["long_entry"].to_numpy(bool), sig["short_entry"].to_numpy(bool)
    xl, xs = np.asarray(sig["exit_long"], bool), np.asarray(sig["exit_short"], bool)
    early = {1: np.asarray(sig["early_long"], bool), -1: np.asarray(sig["early_short"], bool)}
    sd = sig["stop_dist"].to_numpy(float)
    sd_short = sig["stop_dist_short"].to_numpy(float) if "stop_dist_short" in sig else sd
    lscore, sscore = sig["long_score"].to_numpy(float), sig["short_score"].to_numpy(float)
    slip = costs.slip  # a fraction of the fill price (whole ticks on IDX)
    idx = df.index
    # entry.limit (D-136): a sniper limit `at` of the way from the signal close to its stop, live `within_bars` bars.
    # The stop and the target keep the prices the signal set, so the stop distance shrinks and the R:R grows.
    lim = (spec.raw.get("entry") or {}).get("limit")
    lim_at, lim_bars = (float(lim["at"]), int(lim["within_bars"])) if lim else (0.0, 0)
    counts = {"placed": 0, "filled": 0, "expired": 0, "ran_to_target": 0, "gapped_past_stop": 0}
    # entry.stop (D-164): a buy stop one tick above the signal bar's high (short: a sell stop one tick below its low),
    # live `within_bars` bars. No fill, no trade. The stop and the target keep the signal's distances from the fill.
    stp = (spec.raw.get("entry") or {}).get("stop")
    if stp:
        if bad := check_entry(spec.raw["entry"], spec.short is not None):
            raise ValueError("; ".join(bad))
        from edgewise.screener.hunt import idx_tick

        tick = idx_tick if symbol.startswith("IDX:") else (lambda _p: 0.0)  # other markets: the high or low itself
        counts = {"placed": 0, "filled": 0, "expired": 0, "gap_fills": 0}
    # entry.confirm: after the signal bar closes, wait up to `within_bars` lower-timeframe bars for `trigger` at a bar's
    # close, then enter at the next lower-timeframe open with the stop from those bars (never wider than the signal's).
    # The target keeps the signal's price (none stays none).
    cf = (spec.raw.get("entry") or {}).get("confirm")
    if cf:
        if bad := check_entry(spec.raw["entry"], spec.short is not None):
            raise ValueError("; ".join(bad))
        if ltf is None:
            ltf = _ltf_bars(symbol, cf["tf"], f"{df.index[0]:%Y-%m-%d}", spec.end)
        lt = _confirm_arrays(cf, ltf, spec.short is not None)
        counts = {"signals": 0, "filled": 0, "expired": 0, "stopped_out": 0, "ran_to_target": 0,
                  "gapped_past_stop": 0, "no_data": 0}

    cash, pos, pend = equity0, None, None
    trades: list[dict[str, Any]] = []
    eq = np.empty(len(df))

    def take_part(i: int, price: float, q: float) -> None:
        nonlocal cash
        d = pos["dir"]
        fill = price * (1 - slip(price)) if d == 1 else price * (1 + slip(price))
        fee = abs(fill * q) * ((costs.sell_fee_pct if d == 1 else costs.buy_fee_pct) / 100)
        held_h = (idx[i] - idx[pos["i"]]).total_seconds() / 3600
        fund = abs(pos["entry"] * q) * costs.funding_pct_8h / 100 * held_h / 8
        got = d * (fill - pos["entry"]) * q - fee - fund
        cash += got
        pos["realized"] = pos.get("realized", 0.0) + got
        pos["funding"] = pos.get("funding", 0.0) + fund
        pos["qty"] -= q
        pos["parts"] = pos.get("parts", 0) + 1

    def open_pos(i: int, d: int, entry: float, stop: float, target: float, score: float) -> bool:
        """Size from the risk at the stop and open, paying the entry fee. False when nothing could be bought."""
        nonlocal cash, pos
        dist = d * (entry - stop)
        if not dist > 0:
            return False
        qty = min(cash * risk_pct / dist, cash * max_pos / entry)
        if costs.lot_size >= 1:
            qty = np.floor(qty / costs.lot_size) * costs.lot_size
        if qty <= 0:
            return False
        fee = entry * qty * ((costs.buy_fee_pct if d == 1 else costs.sell_fee_pct) / 100)
        cash -= fee
        pos = {"dir": d, "i": i, "entry": entry, "stop": stop, "target": target, "qty": qty, "risk_amt": dist * qty,
               "entry_fee": fee, "dist": dist, "stop0": stop, "qty0": qty, "next_part": 0, "best": entry, "score": score}
        return True

    def confirm_plan(i: int, d: int, sig_stop: float, target: float, score: float) -> dict[str, Any]:
        """Walk the lower-timeframe bars from the signal close (= this bar's open); the entry, or when it is cancelled.
        `at` is the bar (this timeframe) holding the moment it is decided, so nothing else trades before then."""
        t, lo_, lh, ll, nl = lt["t"], lt["o"], lt["h"], lt["l"], len(lt["t"])
        counts["signals"] += 1
        k0 = int(t.searchsorted(idx[i]))  # the first lower-timeframe bar that opens at or after the signal close
        if k0 >= nl or (i + 1 < len(idx) and t[k0] >= idx[i + 1]):  # no lower-timeframe bars in the next bar
            counts["no_data"] += 1
            return {"at": i}

        def at(k: int) -> int:  # the bar of this timeframe that holds lower-timeframe bar k's open
            return int(idx.searchsorted(t[k], side="right")) - 1 if k < nl else len(idx)

        def stop_here(k: int, why: str) -> dict[str, Any]:
            counts[why] += 1
            return {"at": at(k + 1)}

        for k in range(k0, min(k0 + int(cf["within_bars"]), nl)):
            if (ll[k] <= sig_stop) if d == 1 else (lh[k] >= sig_stop):  # the setup failed before it was confirmed
                return stop_here(k, "stopped_out")
            if np.isfinite(target) and ((lh[k] >= target) if d == 1 else (ll[k] <= target)):
                return stop_here(k, "ran_to_target")
            sdl = lt["sd"][d][k]
            if not (lt["trig"][d][k] and np.isfinite(sdl) and sdl > 0 and k + 1 < nl):
                continue
            e = lo_[k + 1] * (1 + d * slip(lo_[k + 1]))
            if (e <= sig_stop) if d == 1 else (e >= sig_stop):
                return stop_here(k, "gapped_past_stop")
            if np.isfinite(target) and ((e >= target) if d == 1 else (e <= target)):
                return stop_here(k, "ran_to_target")
            ie = at(k + 1)
            k2 = int(t.searchsorted(idx[ie + 1])) if ie + 1 < len(idx) else nl
            # the entry bar's open / high / low counted from the fill on: what came before it is not the trade's
            return {"at": ie, "dir": d, "entry": e, "score": score, "target": target,
                    "stop": max(e - sdl, sig_stop) if d == 1 else min(e + sdl, sig_stop),
                    "bar": (lo_[k + 1], float(lh[k + 1:k2].max()), float(ll[k + 1:k2].min()))}
        return stop_here(min(k0 + int(cf["within_bars"]), nl) - 1, "expired")

    def close_pos(i: int, price: float, reason: str) -> None:
        nonlocal cash, pos
        d = pos["dir"]
        if d == 1 and lock_dn[i] and reason != "end_of_data":  # no bids: out at the first open that trades
            pos.setdefault("stuck", "stop_gap" if reason == "stop" else reason)
            return
        fill = price * (1 - slip(price)) if d == 1 else price * (1 + slip(price))
        fee = abs(fill * pos["qty"]) * ((costs.sell_fee_pct if d == 1 else costs.buy_fee_pct) / 100)
        held_h = (idx[i] - idx[pos["i"]]).total_seconds() / 3600
        funding = abs(pos["entry"] * pos["qty"]) * costs.funding_pct_8h / 100 * held_h / 8
        pnl = d * (fill - pos["entry"]) * pos["qty"] - pos["entry_fee"] - fee - funding + pos.get("realized", 0.0)
        cash += d * (fill - pos["entry"]) * pos["qty"] - fee - funding
        funding += pos.get("funding", 0.0)
        # MFE / MAE: best and worst price while open, in R. An intrabar stop or target caps its side at the exit
        # price (the rest of that bar happened after the exit); an exit at the open leaves that bar out.
        hi, lo = pos.get("hi", pos["entry"]), pos.get("lo", pos["entry"])
        if reason in ("stop", "target"):
            hi, lo = (min(hi, price), lo) if (reason == "target") == (d == 1) else (hi, max(lo, price))
        per = pos["dist"]
        best, worst = (hi, lo) if d == 1 else (lo, hi)
        trades.append({"entry_time": idx[pos["i"]], "exit_time": idx[i], "side": "long" if d == 1 else "short",
                       "entry": pos["entry"], "exit": fill, "stop": pos["stop0"], "target": pos["target"],
                       "qty": pos["qty0"], "pnl": pnl, "funding": funding, "partials": pos.get("parts", 0),
                       "exit_stop": pos["stop"], **{f"bars_{k}r": pos.get(f"b{k}", np.nan) for k in R_LEVELS},
                       "r": pnl / pos["risk_amt"] if pos["risk_amt"] else 0.0,
                       "bars": i - pos["i"] + 1, "reason": reason, "score": pos["score"],
                       "mfe_r": d * (best - pos["entry"]) / per if per else 0.0,
                       "mae_r": d * (worst - pos["entry"]) / per if per else 0.0})
        pos = None

    for i in range(len(df)):
        # 1) entries from the previous bar's signal: at this bar's open, or a limit order (entry.limit)
        if pos is None and pend is None and i > 0:
            d = 1 if le[i - 1] else (-1 if se[i - 1] else 0)
            dist = sd[i - 1] if d == 1 else sd_short[i - 1]
            if d and np.isfinite(dist) and dist > 0:
                tdist = target_distance(tgt, dist, c[i - 1], atr14[i - 1] if np.isfinite(atr14[i - 1]) else None)
                score = float(lscore[i - 1] if d == 1 else sscore[i - 1])
                if cf:
                    ref = c[i - 1]
                    pend = confirm_plan(i, d, ref - d * dist, ref + d * tdist if np.isfinite(tdist) else np.nan, score)
                elif lim:
                    ref = c[i - 1]
                    pend = {"dir": d, "limit": ref - d * lim_at * dist, "stop": ref - d * dist, "until": i + lim_bars,
                            "target": ref + d * tdist if np.isfinite(tdist) else np.nan, "score": score}
                    counts["placed"] += 1
                elif stp:
                    sp = h[i - 1] + tick(h[i - 1]) if d == 1 else l[i - 1] - tick(l[i - 1])
                    pend = {"dir": d, "sp": sp, "dist": dist, "tdist": tdist, "score": score,
                            "until": i + int(stp["within_bars"])}
                    counts["placed"] += 1
                elif not (d == 1 and lock_up[i]):
                    entry = o[i] * (1 + slip(o[i])) if d == 1 else o[i] * (1 - slip(o[i]))
                    open_pos(i, d, entry, entry - d * dist, entry + d * tdist if np.isfinite(tdist) else np.nan, score)
        if cf and pend is not None and i >= pend["at"]:
            p, pend = pend, None
            if "entry" in p and open_pos(i, p["dir"], p["entry"], p["stop"], p["target"], p["score"]):
                pos["cf_bar"], counts["filled"] = p["bar"], counts["filled"] + 1
        if lim and pend is not None and pos is None:
            d, lv, st, tg = pend["dir"], pend["limit"], pend["stop"], pend["target"]
            if i >= pend["until"]:
                pend, counts["expired"] = None, counts["expired"] + 1
            elif (o[i] <= st) if d == 1 else (o[i] >= st):  # opened past the stop: the setup is gone, cancel
                pend, counts["gapped_past_stop"] = None, counts["gapped_past_stop"] + 1
            elif (l[i] <= lv) if d == 1 else (h[i] >= lv):
                score, pend = pend["score"], None  # a resting limit: no slippage, the open when it gapped through
                if open_pos(i, d, min(o[i], lv) if d == 1 else max(o[i], lv), st, tg, score):
                    pos["limit_bar"], counts["filled"] = True, counts["filled"] + 1
            elif np.isfinite(tg) and ((h[i] >= tg) if d == 1 else (l[i] <= tg)):  # ran away to the target unfilled
                pend, counts["ran_to_target"] = None, counts["ran_to_target"] + 1
        if stp and pend is not None and pos is None:
            d, sp = pend["dir"], pend["sp"]
            if (h[i] >= sp and not lock_up[i]) if d == 1 else (l[i] <= sp):
                p, pend = pend, None
                raw = max(o[i], sp) if d == 1 else min(o[i], sp)  # a triggered stop is a market order: slippage
                entry = raw * (1 + d * slip(raw))
                tg = entry + d * p["tdist"] if np.isfinite(p["tdist"]) else np.nan
                if open_pos(i, d, entry, entry - d * p["dist"], tg, p["score"]):
                    # the bar's open came before the fill (no exit at it); its far side may have too: a stop (worst case)
                    pos["cf_bar"] = (raw, h[i], l[i])
                    counts["filled"], counts["gap_fills"] = counts["filled"] + 1, counts["gap_fills"] + (raw != sp)
            elif i + 1 >= pend["until"]:
                pend, counts["expired"] = None, counts["expired"] + 1
        # 2) pending exits decided on the previous close (exit_when / time stop) → this open
        if pos is not None and i > pos["i"]:
            d = pos["dir"]
            if pos.get("stuck"):
                close_pos(i, o[i], pos["stuck"])
            elif (d == 1 and xl[i - 1]) or (d == -1 and xs[i - 1]):
                close_pos(i, o[i], "exit_rule")
            elif early[d][i - 1] and d * (c[i - 1] - pos["entry"]) >= early_min * pos["dist"]:
                close_pos(i, o[i], "early_profit")
            elif tstop and (i - 1 - pos["i"] + 1) >= int(tstop):
                close_pos(i, o[i], "time_stop")
            elif soft and (i - 1 - pos["i"] + 1) >= int(soft) and d * (c[i - 1] - pos["entry"]) > 0:
                close_pos(i, o[i], "soft_time_stop")
        # 3a) management: stop moves from bars closed before this one (break-even, ATR trail)
        if pos is not None and i > pos["i"] and (be_r is not None or locks or tr_atr is not None):
            d, e0, R = pos["dir"], pos["entry"], pos["dist"]
            reached = d * (pos["best"] - e0) / R  # best price up to the previous bar, in R
            if be_r is not None and reached >= be_r:
                be = e0 * (1 + d * (costs.buy_fee_pct + costs.sell_fee_pct) / 100 + d * 2 * slip(e0))  # costs covered
                pos["stop"] = max(pos["stop"], be) if d == 1 else min(pos["stop"], be)
            for at, to in locks:
                if reached >= at:
                    lk = e0 + d * to * R
                    pos["stop"] = max(pos["stop"], lk) if d == 1 else min(pos["stop"], lk)
            if tr_atr is not None and reached >= tr_after and np.isfinite(tr_atr[i - 1]):
                t = pos["best"] - d * tr_mult * tr_atr[i - 1]
                pos["stop"] = max(pos["stop"], t) if d == 1 else min(pos["stop"], t)
        # 3) intrabar stop / target (stop first when both touched), then partial take-profits
        if pos is not None:
            # a limit's fill bar: its high (long) or low (short) may have printed before the fill, so no target or
            # partial there and its best price is the close; its stop side still counts (worst case)
            fb = bool(pos.get("limit_bar")) and pos["i"] == i
            # an entry.confirm fill bar: only its lower-timeframe bars from the fill on
            oi, hi_, li_ = pos["cf_bar"] if "cf_bar" in pos and pos["i"] == i else (o[i], h[i], l[i])
            hb = max(c[i], pos["entry"]) if fb and pos["dir"] == 1 else hi_
            lb = min(c[i], pos["entry"]) if fb and pos["dir"] == -1 else li_
            pos["hi"], pos["lo"] = max(pos.get("hi", hb), hb), min(pos.get("lo", lb), lb)  # for MFE / MAE
            d, stop, target = pos["dir"], pos["stop"], pos["target"]
            hit_stop = (oi <= stop or li_ <= stop) if d == 1 else (oi >= stop or hi_ >= stop)
            while not hit_stop and not fb and pos["next_part"] < len(partials):
                pt = partials[pos["next_part"]]
                lvl = pos["entry"] + d * pt["r"] * pos["dist"]
                if not ((d == 1 and hi_ >= lvl) or (d == -1 and li_ <= lvl)):
                    break
                q = pos["qty0"] * pt["pct"]
                if costs.lot_size >= 1:
                    q = np.floor(q / costs.lot_size) * costs.lot_size
                q = min(q, pos["qty"])
                pos["next_part"] += 1
                if 0 < q < pos["qty"]:  # the last lot always rides to the stop, the target or an exit rule
                    take_part(i, max(lvl, oi) if d == 1 else min(lvl, oi), q)
            if d == 1:
                if oi <= stop:
                    close_pos(i, oi, "stop_gap")
                elif li_ <= stop:
                    close_pos(i, stop, "stop")
                elif not fb and np.isfinite(target) and hi_ >= target:
                    close_pos(i, max(target, oi) if oi >= target else target, "target")
            else:
                if oi >= stop:
                    close_pos(i, oi, "stop_gap")
                elif hi_ >= stop:
                    close_pos(i, stop, "stop")
                elif not fb and np.isfinite(target) and li_ <= target:
                    close_pos(i, min(target, oi) if oi <= target else target, "target")
        if pos is not None:
            pos["best"] = max(pos["best"], hb) if pos["dir"] == 1 else min(pos["best"], lb)
            got = pos["dir"] * (pos["best"] - pos["entry"]) / pos["dist"]
            for k in R_LEVELS:
                if got >= k and f"b{k}" not in pos:
                    pos[f"b{k}"] = i - pos["i"] + 1
        # 4) mark to market
        eq[i] = cash + (pos["dir"] * (c[i] - pos["entry"]) * pos["qty"] if pos else 0.0)

    if pos is not None:
        close_pos(len(df) - 1, c[-1], "end_of_data")
        eq[-1] = cash

    tdf = pd.DataFrame(trades)
    return Result(spec=spec, symbol=symbol, trades=tdf, equity=pd.Series(eq, index=idx, name="equity"),
                  signals=sig, costs=costs,
                  meta={"limit": counts} if lim else {"confirm": counts} if cf else {"stop": counts} if stp else {})
