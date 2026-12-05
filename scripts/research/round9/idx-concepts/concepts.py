"""IDX round 9, quant concepts on the buy-stop strategies (2026-12-05), DESIGN SET ONLY.

Parents (each already has `entry: {stop: {within_bars: 2}}`): idx-52w-high-hold-v10, idx-52w-high-hold-alt-v4,
idx-calm-uptrend-v5. Design = signal bar 2018-01-01 .. 2026-11-27; holdout rows are saved, never read here.

Fixed before any run (the main session's definitions; no parameter search):
  sigma   daily EWMA standard deviation of close-to-close log returns, lambda 0.94, variance seeded at bar 20 with the
          mean of the first 20 squared returns (zero-mean RiskMetrics form); sigma[t] uses returns up to and including
          bar t, so the value used for a signal is the one known at the signal bar's close.
  J1      gap guard: the buy stop is cancelled (no fill, order gone) when a session OPENS at or above
          order_price x (1 + sigma[signal]). Fills that trade up through the order intraday are unchanged.
  J1b     control: cancel every gap-open fill (open > order price).
  J2      jump-prone filter: jumps = sessions t in the 250 ending at the signal bar (inclusive) with
          |log return t| > 4 x sigma[t - 1]; NaN when any of those 250 sessions has no sigma[t - 1]. Skip the signal
          (an extra entry rule, as the engine treats rules) when jumps >= C or jumps is NaN.
          C = median of jumps over the parent's design signals.
  V1      EWMA stop: initial stop distance = k x sigma[signal] x fill price (the engine's entry price, slippage in);
          sizing, trailing exits and caps unchanged. k = median over the parent's design signals of
          3 x ATR14 / (sigma x close) at the signal bar (3 x ATR14 = the parent's stop distance, asserted).
  G1      IHSG GARCH gate: take a signal only when the ^JKSE GARCH(1,1) forecast of next-session variance made at the
          signal day's close is at or above the 33rd percentile (numpy/pandas linear) of its own forecasts over the
          previous 756 sessions (all 756 must exist, else no signal). Parameters re-fitted each 1 January with
          edgewise.quant.stochastic.fit_garch on ^JKSE log returns from 1996-01-02 (the clean start the codebase uses,
          quant/range.py) to the prior 31 December (at least 500 returns, else no forecast that year); the year's
          recursion runs over the whole history with that year's parameters and the fit sample's mean, so a forecast
          uses returns up to that day's close only. A stock date without an IHSG bar takes the last IHSG gate before it.
  "Parent's design signals" (for C and k) = the buy stops the parent places (P0, filled or not) whose signal bar is in
  the design set. Computed from P0's signals only, before any variant runs; saved to constants.json.
  Combination: if two or more of J1, J2, V1, G1 pass the design rule on one parent, ONE version with all of those
  that passed, run once (J1b is a control and is never combined).
  Design rule (the brief): median account over 200 reorderings (seed 7) >= parent's 75th percentile; median drawdown
  <= 1.25 x parent's; >= 100 design trades; expectancy >= +0.15R; profit factor >= 1.3; the few-stocks tests pass when
  the parent's do; median account without 2021 and 2025 entries above the parent's.

How it runs: `run_y` below is pack.py's research copy of engine.run (round 8, proved trade by trade against the
official engine's entry.stop: verify_engine.py) cut to the buy-stop path, with the round 9 changes behind flags.
P0 (no flag) must reproduce the official engine on the parent YAML trade by trade (`judge` prints the proof).

  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py gate          # ^JKSE GARCH gate -> ihsg_gate.csv
  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py base [stem..]  # P (official), P0, constants
  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py variants [stem..]
  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py judge          # proof, table, checks vs bars
  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py combo          # only parents with >= 2 passes
  .venv/bin/python scripts/research/round9/idx-concepts/concepts.py causality      # prefix tests + planted leaks
"""
from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # scripts/research
sys.path.insert(0, str(HERE.parents[1] / "round8" / "entry-pack"))
import idx_round6_harness as h6
import pack  # round 8: figs (200 reorderings, seed 7), year

from edgewise.backtest import batch, engine, pumps
from edgewise.data.market import load_ohlcv
from edgewise.quant.stochastic import fit_garch, garch_var
from edgewise.screener.hunt import idx_tick
from edgewise.strategies.spec import target_distance
from edgewise.ta.indicators import atr as atr_fn

RES = h6.ROOT / "data/results/research/round9/idx-concepts"
PARENTS = ["idx-52w-high-hold-v10", "idx-52w-high-hold-alt-v4", "idx-calm-uptrend-v5"]
SINGLES = ["J1", "J1b", "J2", "V1", "G1"]
COMBINABLE = ["J1", "J2", "V1", "G1"]
FIELDS = ("symbol", "entry_time", "exit_time", "entry", "stop", "pct", "r", "bars", "reason", "h")
LAM, SEED_N, JUMP_K, JUMP_WIN, GARCH_WIN, GARCH_Q = 0.94, 20, 4.0, 250, 756, 0.33
IHSG_START = "1996-01-01"
DESIGN_END = int(pd.Timestamp("2026-11-28", tz="Asia/Jakarta").timestamp())


# ── the measures (each value at bar t uses bars up to t only; `causality` proves it) ──────────
def ewma_sigma(c: np.ndarray) -> np.ndarray:
    c = np.asarray(c, float)
    assert np.all(c > 0), "non-positive close"
    out = np.full(len(c), np.nan)
    if len(c) <= SEED_N:
        return out
    r = np.log(c[1:] / c[:-1])  # r[j] is bar j + 1's return
    v0 = float(np.mean(r[:SEED_N] ** 2))  # known at bar SEED_N's close
    v = lfilter([1.0], [1.0, -LAM], (1 - LAM) * r[SEED_N:] ** 2, zi=[LAM * v0])[0]
    out[SEED_N] = v0
    out[SEED_N + 1:] = v
    return np.sqrt(out)


def jump_count(c: np.ndarray, sig: np.ndarray) -> np.ndarray:
    c = np.asarray(c, float)
    r = np.full(len(c), np.nan)
    r[1:] = np.log(c[1:] / c[:-1])
    prev = np.full(len(c), np.nan)
    prev[1:] = sig[:-1]
    known = np.isfinite(prev)
    j = known & (np.abs(r) > JUMP_K * np.where(known, prev, 0.0))
    cj, ck = np.concatenate([[0], np.cumsum(j)]), np.concatenate([[0], np.cumsum(known)])
    out = np.full(len(c), np.nan)
    t = np.arange(JUMP_WIN - 1, len(c))
    full = (ck[t + 1] - ck[t + 1 - JUMP_WIN]) == JUMP_WIN
    out[t[full]] = (cj[t + 1] - cj[t + 1 - JUMP_WIN])[full]
    return out


def ihsg_close() -> pd.Series:
    """^JKSE closes (Yahoo through the app's cache), snapshot saved once so every worker and rerun reads the same."""
    f = RES / "ihsg_close.csv"
    if not f.exists():
        RES.mkdir(parents=True, exist_ok=True)
        load_ohlcv("IDX:COMPOSITE", "1d", IHSG_START, h6.END)["close"].rename("close").to_csv(f)
    s = pd.read_csv(f, index_col=0)["close"]
    s.index = pd.to_datetime(s.index, utc=True)
    return s


def garch_gate(close: pd.Series, leak: str | None = None) -> tuple[pd.DataFrame, dict[int, dict]]:
    """Per IHSG date: f = forecast variance of the next session made at that close, p33 of the previous 756 f, gate.
    `leak` plants a fault for the causality proof: 'fit_same_year' (the year's fit includes that year) or
    'next_return' (the forecast also uses the next session's return)."""
    idx = close.index
    lr = np.log(close.to_numpy(float))
    x_all = np.diff(lr)  # x_all[j] = return of bar j + 1
    yrs = idx.year.to_numpy()
    f = np.full(len(close), np.nan)
    params: dict[int, dict] = {}
    for y in sorted(set(yrs)):
        fit_upto = y + 1 if leak == "fit_same_year" else y
        rr = x_all[yrs[1:] < fit_upto]
        if len(rr) < 500:
            continue
        g, mu = fit_garch(rr), float(rr.mean())
        params[int(y)] = {**g, "mu": mu, "n": len(rr)}
        pos = np.flatnonzero(yrs == y)
        m = min(pos[-1] + 1, len(x_all))  # returns of bars 1..m; hh[t] depends on bars 1..t only
        hh = garch_var(x_all[:m] - mu, g["omega"], g["alpha"], g["beta"], g["start"])  # hh[t]: made at t's close
        if leak == "next_return":
            hh = np.append(hh[1:], np.nan)  # value at t now uses bar t+1's return
        f[pos] = hh[pos]
    fs = pd.Series(f, index=idx)
    p33 = fs.rolling(GARCH_WIN, min_periods=GARCH_WIN).quantile(GARCH_Q, interpolation="linear").shift(1)
    gate = (fs >= p33) & p33.notna() & fs.notna()
    return pd.DataFrame({"close": close, "f": fs, "p33": p33, "gate": gate}), params


@lru_cache(maxsize=1)
def gate_table() -> pd.Series:
    g = pd.read_csv(RES / "ihsg_gate.csv", index_col=0)
    g.index = pd.to_datetime(g.index, utc=True)
    return g["gate"].astype(bool)


def gate_on(index: pd.DatetimeIndex) -> np.ndarray:
    g = gate_table()
    return g.reindex(index, method="ffill").fillna(False).to_numpy(bool)


@lru_cache(maxsize=1)
def constants() -> dict[str, dict[str, float]]:
    return json.loads((RES / "constants.json").read_text())


# ── the engine copy (pack.run_x's E2 path) ─────────────────────
def run_y(spec, df: pd.DataFrame, modes: dict[str, dict]) -> tuple[dict[str, list[dict]], dict[str, list[dict]]]:
    """Trades per mode, and per mode the buy stops placed (with the signal's measures) and the J1/J1b cancellations.
    mode keys: cancel None|'sigma'|'any', jmax C|None, k float|None, g1 bool."""
    costs = engine.Costs.from_spec(spec)
    assert spec.raw.get("entry") == {"stop": {"within_bars": 2}} and not spec.raw.get("orders") and spec.short is None
    assert costs.funding_pct_8h == 0
    assert (costs.buy_fee_pct, costs.sell_fee_pct, costs.slippage_bps, costs.lot_size) == (0.15, 0.25, 10.0, 100.0)
    assert spec.exit["stop"] == {"type": "atr", "length": 14, "mult": 3.0}
    sig = engine.build_signals(spec, df)
    assert not sig["short_entry"].to_numpy(bool).any()
    risk = spec.risk
    equity0 = float(risk.get("initial_equity", 10_000))
    risk_pct = float(risk.get("risk_per_trade_pct", 1.0)) / 100
    max_pos = float(risk.get("max_position_pct", 100)) / 100
    tstop, soft = spec.exit.get("time_stop_bars"), spec.exit.get("soft_time_stop_bars")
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
    le0, xl = sig["long_entry"].to_numpy(bool), np.asarray(sig["exit_long"], bool)
    early = np.asarray(sig["early_long"], bool)
    sd, lscore = sig["stop_dist"].to_numpy(float), sig["long_score"].to_numpy(float)
    slip = costs.slippage_bps / 10_000
    idx = df.index
    sgm = ewma_sigma(c)
    jumps = jump_count(c, sgm)
    gate = gate_on(idx)

    def loop(cancel: str | None = None, jmax: float | None = None, k: float | None = None, g1: bool = False):
        le = le0.copy()
        if jmax is not None:
            le &= np.isfinite(jumps) & (np.nan_to_num(jumps, nan=np.inf) < jmax)
        if g1:
            le &= gate
        cash, pos, pend = equity0, None, None
        trades: list[dict[str, Any]] = []
        placed: list[dict[str, Any]] = []
        cancels: list[dict[str, Any]] = []

        def take_part(i: int, price: float, q: float) -> None:
            nonlocal cash
            fill = price * (1 - slip)
            got = (fill - pos["entry"]) * q - abs(fill * q) * (costs.sell_fee_pct / 100)
            cash += got
            pos["realized"] = pos.get("realized", 0.0) + got
            pos["qty"] -= q

        def open_pos(i: int, entry: float, stop: float, target: float, score: float, x: dict) -> bool:
            nonlocal cash, pos
            dist = entry - stop
            if not dist > 0:
                return False
            qty = min(cash * risk_pct / dist, cash * max_pos / entry)
            if costs.lot_size >= 1:
                qty = np.floor(qty / costs.lot_size) * costs.lot_size
            if qty <= 0:
                return False
            fee = entry * qty * (costs.buy_fee_pct / 100)
            cash -= fee
            pos = {"i": i, "entry": entry, "stop": stop, "target": target, "qty": qty, "risk_amt": dist * qty,
                   "entry_fee": fee, "dist": dist, "stop0": stop, "qty0": qty, "next_part": 0, "best": entry,
                   "score": score, "x": x}
            return True

        def close_pos(i: int, price: float, reason: str) -> None:
            nonlocal cash, pos
            fill = price * (1 - slip)
            fee = abs(fill * pos["qty"]) * (costs.sell_fee_pct / 100)
            pnl = (fill - pos["entry"]) * pos["qty"] - pos["entry_fee"] - fee + pos.get("realized", 0.0)
            cash += (fill - pos["entry"]) * pos["qty"] - fee
            trades.append({"entry_time": idx[pos["i"]], "exit_time": idx[i], "entry": pos["entry"], "stop": pos["stop0"],
                           "qty": pos["qty0"], "pnl": pnl, "r": pnl / pos["risk_amt"] if pos["risk_amt"] else 0.0,
                           "bars": i - pos["i"] + 1, "reason": reason, "x": pos["x"]})
            pos = None

        for i in range(len(df)):
            # 1) a buy stop from the previous bar's signal (one tick above its high, live 2 sessions)
            if pos is None and pend is None and i > 0 and le[i - 1]:
                dist = sd[i - 1]
                if np.isfinite(dist) and dist > 0:
                    s = i - 1
                    tdist = target_distance(tgt, dist, c[s], atr14[s] if np.isfinite(atr14[s]) else None)
                    sp = h[s] + idx_tick(h[s])
                    m = {"s": s, "sig": float(sgm[s]), "jumps": float(jumps[s]), "ratio": float(dist / (sgm[s] * c[s])),
                         "atr_ok": bool(abs(dist - 3.0 * atr14[s]) <= 1e-9 * dist)}
                    placed.append({"t": int(idx[s].timestamp()), **m})
                    pend = {"sp": sp, "dist": dist, "tdist": tdist, "score": float(lscore[s]), "until": i + 2, "m": m}
            if pend is not None:  # the resting buy stop (live sessions i .. until-1)
                if h[i] >= pend["sp"]:
                    p, pend = pend, None
                    m, sp = p["m"], p["sp"]
                    gapped = (cancel == "sigma" and o[i] >= sp * (1 + m["sig"])) or (cancel == "any" and o[i] > sp)
                    if gapped:
                        cancels.append({"t": int(idx[i].timestamp()), "s": m["s"], "open_over": o[i] / sp - 1})
                    else:
                        raw = max(o[i], sp)
                        entry = raw * (1 + slip)
                        dist = k * m["sig"] * entry if k is not None else p["dist"]
                        x = {**m, "sp": sp, "open_over": o[i] / sp - 1, "gap": bool(o[i] > sp)}
                        if open_pos(i, entry, entry - dist, entry + p["tdist"] if np.isfinite(p["tdist"]) else np.nan,
                                    p["score"], x):
                            pos["fill_open"] = raw  # the bar's open was before the fill: no exit at it
                elif i + 1 >= pend["until"]:
                    pend = None
            # 2) pending exits decided on the previous close -> this open
            if pos is not None and i > pos["i"]:
                held = i - pos["i"]
                if xl[i - 1]:
                    close_pos(i, o[i], "exit_rule")
                elif early[i - 1] and (c[i - 1] - pos["entry"]) >= early_min * pos["dist"]:
                    close_pos(i, o[i], "early_profit")
                elif tstop and held >= int(tstop):
                    close_pos(i, o[i], "time_stop")
                elif soft and held >= int(soft) and c[i - 1] - pos["entry"] > 0:
                    close_pos(i, o[i], "soft_time_stop")
            # 3a) management from bars closed before this one
            if pos is not None and i > pos["i"] and (be_r is not None or locks or tr_atr is not None):
                e0, R = pos["entry"], pos["dist"]
                reached = (pos["best"] - e0) / R
                if be_r is not None and reached >= be_r:
                    pos["stop"] = max(pos["stop"], e0 * (1 + (costs.buy_fee_pct + costs.sell_fee_pct) / 100 + 2 * slip))
                for at, to in locks:
                    if reached >= at:
                        pos["stop"] = max(pos["stop"], e0 + to * R)
                if tr_atr is not None and reached >= tr_after and np.isfinite(tr_atr[i - 1]):
                    pos["stop"] = max(pos["stop"], pos["best"] - tr_mult * tr_atr[i - 1])
            # 3) intrabar stop / target (stop first), partial take-profits
            if pos is not None:
                oi = pos["fill_open"] if pos["i"] == i and "fill_open" in pos else o[i]
                stop, target = pos["stop"], pos["target"]
                hit_stop = oi <= stop or l[i] <= stop
                while not hit_stop and pos["next_part"] < len(partials):
                    pt = partials[pos["next_part"]]
                    lvl = pos["entry"] + pt["r"] * pos["dist"]
                    if not h[i] >= lvl:
                        break
                    q = pos["qty0"] * pt["pct"]
                    if costs.lot_size >= 1:
                        q = np.floor(q / costs.lot_size) * costs.lot_size
                    q = min(q, pos["qty"])
                    pos["next_part"] += 1
                    if 0 < q < pos["qty"]:
                        take_part(i, max(lvl, oi), q)
                if oi <= stop:
                    close_pos(i, oi, "stop_gap")
                elif l[i] <= stop:  # a fill bar's low may predate the fill: counted as a stop (worst case)
                    close_pos(i, stop, "stop")
                elif np.isfinite(target) and h[i] >= target:
                    close_pos(i, max(target, oi) if oi >= target else target, "target")
            if pos is not None:
                pos["best"] = max(pos["best"], h[i])
        if pos is not None:
            close_pos(len(df) - 1, c[-1], "end_of_data")
        return trades, placed, cancels

    out_t, out_o = {}, {}
    for name, f in modes.items():
        t, p, cx = loop(**f)
        out_t[name], out_o[name] = t, {"placed": p, "cancels": cx}
    return out_t, out_o


def mode_flags(tag: str, stem: str) -> dict:
    k = constants()[stem]
    one = {"P0": {}, "J1": {"cancel": "sigma"}, "J1b": {"cancel": "any"}, "J2": {"jmax": k["C"]},
           "V1": {"k": k["k"]}, "G1": {"g1": True}}
    if tag in one:
        return one[tag]
    out: dict = {}
    for part in tag.split("+"):  # a combination, e.g. J1+V1
        out.update(one[part])
    return out


def _stock(a: tuple[str, str, str, tuple[str, ...]]) -> dict[str, Any]:
    path, stem, sym, tags = a
    try:
        df = h6.bars(sym)
        if len(df) < batch.MIN_BARS:
            return {"t": {m: [] for m in tags}, "o": {m: {"placed": [], "cancels": []} for m in tags}}
        cap, soft = (int(batch.MODES[h6.MODE][k]) for k in ("cap_days", "soft_days"))
        s = batch.stock_spec(h6._spec(path), h6.MODE, sym, cap, pumps.filter_rules("idx", 1), soft)
        modes = {m: ({} if m == "P0" else mode_flags(m, stem)) for m in tags}
        ts, os_ = run_y(s, df, modes)
        out: dict[str, Any] = {"t": {}, "o": {}}
        for m, rows in ts.items():
            out["t"][m] = []
            for x in rows:
                cost = abs(x["entry"] * x["qty"])
                if cost:
                    sig_t = int(df.index[x["x"]["s"]].timestamp())
                    out["t"][m].append({"symbol": sym, "entry_time": int(x["entry_time"].timestamp()),
                                        "exit_time": int(x["exit_time"].timestamp()), "entry": float(x["entry"]),
                                        "stop": float(x["stop"]), "pct": 100 * float(x["pnl"]) / cost, "r": float(x["r"]),
                                        "bars": int(x["bars"]), "reason": str(x["reason"]), "h": sig_t < h6.SPLIT,
                                        "x": {**{k: v for k, v in x["x"].items() if k != "s"}, "sig_t": sig_t}})
            o = os_[m]
            out["o"][m] = {"placed": [{**p, "symbol": sym, "h": p["t"] < h6.SPLIT} for p in o["placed"]],
                           "cancels": [{**cx, "symbol": sym, "h": int(df.index[cx["s"]].timestamp()) < h6.SPLIT}
                                       for cx in o["cancels"]]}
        return out
    except Exception as e:  # noqa: BLE001 - counted and printed (the harness's silent [] would hide a bug)
        return {"err": f"{type(e).__name__}: {str(e)[:80]}"}


def xtrades(stem: str, tags: tuple[str, ...]) -> tuple[dict, dict, dict]:
    path = str((h6.ROOT / "strategies" / f"{stem}.yaml").resolve())
    errs: dict[str, int] = defaultdict(int)
    ts: dict[str, list] = {m: [] for m in tags}
    os_: dict[str, dict] = {m: {"placed": [], "cancels": []} for m in tags}
    with ProcessPoolExecutor(6) as ex:
        for r in ex.map(_stock, [(path, stem, s, tags) for s in h6.universe()], chunksize=8):
            if "err" in r:
                errs[r["err"]] += 1
                continue
            for m in tags:
                ts[m] += r["t"][m]
                os_[m]["placed"] += r["o"][m]["placed"]
                os_[m]["cancels"] += r["o"][m]["cancels"]
    return ts, os_, dict(errs)


def save(stem: str, tag: str, ts: list[dict], orders: dict | None = None) -> None:
    for d in ("all", "extra", "orders"):
        (RES / d).mkdir(parents=True, exist_ok=True)
    (RES / "all" / f"{stem}--{tag}.json").write_text(json.dumps([{k: t[k] for k in FIELDS} for t in ts]))
    if ts and "x" in ts[0]:
        (RES / "extra" / f"{stem}--{tag}.json").write_text(json.dumps([t["x"] for t in ts]))
    if orders is not None:
        (RES / "orders" / f"{stem}--{tag}.json").write_text(json.dumps(orders))


# ── commands ──────────────────────────────────────────────────
def cmd_gate() -> None:
    t0 = time.monotonic()
    g, params = garch_gate(ihsg_close())
    g.to_csv(RES / "ihsg_gate.csv")
    (RES / "ihsg_garch_params.json").write_text(json.dumps(params, indent=1))
    d = g[g.index >= pd.Timestamp("2018-01-01", tz="UTC")]
    print(f"gate: {g.index[0].date()}..{g.index[-1].date()}, fits {min(params)}..{max(params)}, first gate value "
          f"{g['p33'].first_valid_index().date()}; design-period share open {100 * d['gate'].mean():.1f}% "
          f"[{time.monotonic() - t0:.0f}s]")
    for y in (2018, 2022, 2026):
        p = params[y]
        print(f"  fit for {y}: alpha {p['alpha']:.4f} beta {p['beta']:.4f} long-run daily sd {np.sqrt(p['long_run']):.4f} n {p['n']}")


def official_with_sig_h(stem: str, p0: list[dict]) -> tuple[list[dict], int]:
    """Official engine rows; `h` copied from P0 by (symbol, entry time), because a buy stop's signal can be 1 or 2
    bars before the entry (the harness's `h` is by entry date). Returns rows and the count without a P0 match."""
    ts = h6.trades(str(h6.ROOT / "strategies" / f"{stem}.yaml"))
    hk = {(t["symbol"], t["entry_time"]): t["h"] for t in p0}
    miss = 0
    for t in ts:
        k = (t["symbol"], t["entry_time"])
        if k in hk:
            t["h"] = hk[k]
        else:
            miss += 1
    return ts, miss


def cmd_base(stems: list[str]) -> None:
    consts = json.loads((RES / "constants.json").read_text()) if (RES / "constants.json").exists() else {}
    for stem in stems:
        t0 = time.monotonic()
        res, ords, errs = xtrades(stem, ("P0",))
        save(stem, "P0", res["P0"], ords["P0"])
        p, miss = official_with_sig_h(stem, res["P0"])
        save(stem, "P", p)
        # C and k from the parent's design signals (buy stops placed), before any variant runs
        d = [o for o in ords["P0"]["placed"] if not o["h"] and o["t"] < DESIGN_END]
        jm = np.array([o["jumps"] for o in d])
        rt = np.array([o["ratio"] for o in d])
        bad_atr = sum(not o["atr_ok"] for o in d)
        consts[stem] = {"C": float(np.median(jm[np.isfinite(jm)])), "k": float(np.median(rt[np.isfinite(rt)])),
                        "n_signals": len(d), "jumps_nan": int((~np.isfinite(jm)).sum()),
                        "ratio_nan": int((~np.isfinite(rt)).sum()), "not_3atr": bad_atr,
                        "jumps_quartiles": [float(x) for x in np.percentile(jm[np.isfinite(jm)], [25, 50, 75])],
                        "fixed_at": time.strftime("%Y-%m-%d %H:%M:%S")}
        (RES / "constants.json").write_text(json.dumps(consts, indent=1))
        print(f"{stem}: P0 errors {sum(errs.values())} {dict(list(errs.items())[:2])}; official rows {len(p)} "
              f"(no P0 match {miss}), P0 rows {len(res['P0'])}; design signals {len(d)}: C {consts[stem]['C']} "
              f"k {consts[stem]['k']:.4f} (jumps NaN {consts[stem]['jumps_nan']}, stop not 3 ATR {bad_atr}) "
              f"[{time.monotonic() - t0:.0f}s]", flush=True)


def cmd_variants(stems: list[str], tags: tuple[str, ...] = tuple(SINGLES)) -> None:
    constants.cache_clear()
    for stem in stems:
        t0 = time.monotonic()
        res, ords, errs = xtrades(stem, tags)
        for m in tags:
            save(stem, m, res[m], ords[m])
        print(f"{stem}: {', '.join(f'{m} {len(res[m])}' for m in tags)} rows; errors {sum(errs.values())} "
              f"{dict(list(errs.items())[:2])} [{time.monotonic() - t0:.0f}s]", flush=True)


# ── judging (design rows only: `h` rows are dropped on load) ──────
def load(stem: str, tag: str) -> list[dict]:
    ts = json.loads((RES / "all" / f"{stem}--{tag}.json").read_text())
    xf = RES / "extra" / f"{stem}--{tag}.json"
    xs = json.loads(xf.read_text()) if xf.exists() else [{}] * len(ts)
    return [{**t, "x": x} for t, x in zip(ts, xs, strict=True) if not t["h"]]


def load_orders(stem: str, tag: str) -> dict:
    o = json.loads((RES / "orders" / f"{stem}--{tag}.json").read_text())
    return {k: [x for x in v if not x["h"]] for k, v in o.items()}


def fails(v: dict, p: dict) -> list[str]:
    out = []
    if v["demo_med"] < p["demo_p75"]:
        out.append("1 account below parent p75")
    if v["dd_med"] > 1.25 * p["dd_med"]:
        out.append("2 drawdown")
    if v["trades"] < 100:
        out.append("3 under 100 trades")
    if v["exp_r"] < 0.15 or (v["pf"] or 0) < 1.3 or (p["robust"] and not v["robust"]):
        out.append("4 gates (exp/pf/few stocks)")
    if not v["calm_med"] > p["calm_med"]:
        out.append("5 not ahead without 2021/2025")
    return out


def line(tag: str, x: dict, why: str = "") -> str:
    return (f"{tag:11} n {x['trades']:4} ({x['days']} days) win {x['win']:.1f}% exp {x['exp_r']:+.3f}R pf {x['pf']} | "
            f"acct {x['demo_med']:+.0f}% [{x['demo_p25']:+.0f}, {x['demo_p75']:+.0f}] dd {x['dd_med']:.1f}% | "
            f"ex21/25 {x['calm_med']:+.0f}% robust {x['robust']} {why}")


def proof(stem: str) -> str:
    p, q = load(stem, "P"), load(stem, "P0")
    kp = {(t["symbol"], t["entry_time"]): t for t in p}
    kq = {(t["symbol"], t["entry_time"]): t for t in q}
    both = kp.keys() & kq.keys()
    same = sum(1 for k in both if kq[k]["exit_time"] == kp[k]["exit_time"] and abs(kq[k]["r"] - kp[k]["r"]) <= 1e-9
               and abs(kq[k]["entry"] - kp[k]["entry"]) <= 1e-9 * kp[k]["entry"])
    md = max((abs(kq[k]["r"] - kp[k]["r"]) for k in both), default=0.0)
    me = max((abs(kq[k]["entry"] - kp[k]["entry"]) for k in both), default=0.0)
    n_all = {t: len(json.loads((RES / "all" / f"{stem}--{t}.json").read_text())) for t in ("P", "P0")}
    return (f"{stem}: design official {len(p)} copy {len(q)} identical {same} (entry, exit, R); max |dR| {md:.2e} "
            f"max |d entry| {me:.2e}; only official {len(kp.keys() - kq.keys())} only copy {len(kq.keys() - kp.keys())}; "
            f"all-row counts official {n_all['P']} copy {n_all['P0']}")


def check_rules(stem: str, tag: str) -> str:
    """Independent check of each variant's rule against the bars (sigma by a plain loop, jumps by a plain loop,
    gate from the CSV): violations per rule. Run on P0 too, to show the check can fail."""
    k = constants()[stem]
    flags = {"cancel": "both", "jmax": k["C"], "k": k["k"], "g1": True} if tag == "P0" else mode_flags(tag, stem)
    bad: dict[str, int] = defaultdict(int)
    gate = gate_table()
    by: dict[str, list[dict]] = defaultdict(list)
    for t in load(stem, tag):
        by[t["symbol"]].append(t)
    for sym, ts in by.items():
        df = h6.bars(sym)
        stamps = df.index.as_unit("s").astype("int64").to_numpy()
        o, c = df["open"].to_numpy(float), df["close"].to_numpy(float)
        sg = slow_sigma(c)
        for t in ts:
            s, e = int(stamps.searchsorted(t["x"]["sig_t"])), int(stamps.searchsorted(t["entry_time"]))
            sp = t["x"]["sp"]
            if flags.get("cancel") in ("sigma", "both"):
                bad["J1 gap fill kept"] += bool(o[e] >= sp * (1 + sg[s]))
            if flags.get("cancel") in ("any", "both"):
                bad["J1b gap fill kept"] += bool(o[e] > sp)
            if "jmax" in flags:
                bad["J2 jumpy signal kept"] += not slow_jumps(c, sg, s) < flags["jmax"]
            if "k" in flags:
                want = flags["k"] * sg[s] * t["entry"]
                bad["V1 stop width"] += abs((t["entry"] - t["stop"]) - want) > 1e-6 * t["entry"]
            if flags.get("g1"):
                g = gate[gate.index <= df.index[s]]
                bad["G1 closed gate"] += not (len(g) and bool(g.iloc[-1]))
    return ", ".join(f"{k} {v}" for k, v in bad.items())


def slow_sigma(c: np.ndarray) -> np.ndarray:
    """The same definition as ewma_sigma written as a plain loop (an independent implementation for the checks)."""
    out = [float("nan")] * len(c)
    v = None
    for t in range(1, len(c)):
        r2 = np.log(c[t] / c[t - 1]) ** 2
        if t == SEED_N:
            v = sum(np.log(c[j] / c[j - 1]) ** 2 for j in range(1, SEED_N + 1)) / SEED_N
        elif t > SEED_N:
            v = LAM * v + (1 - LAM) * r2
        if v is not None:
            out[t] = float(np.sqrt(v))
    return np.array(out)


def slow_jumps(c: np.ndarray, sg: np.ndarray, s: int) -> float:
    if s - JUMP_WIN + 1 < 1:
        return float("nan")
    n = 0
    for t in range(s - JUMP_WIN + 1, s + 1):
        if not np.isfinite(sg[t - 1]):
            return float("nan")
        n += abs(np.log(c[t] / c[t - 1])) > JUMP_K * sg[t - 1]
    return float(n)


def judge(extra_tags: list[str] | None = None) -> dict[str, list[str]]:
    print("REPRODUCTION (official engine on the parent YAML vs the research copy P0), design rows:")
    for stem in PARENTS:
        print("  " + proof(stem))
    print("\nCONSTANTS (from P0's design signals):", json.dumps({s: {k: v for k, v in constants()[s].items()
                                                                     if k in ("C", "k", "n_signals", "jumps_quartiles", "jumps_nan", "not_3atr")}
                                                                 for s in PARENTS}))
    passed: dict[str, list[str]] = {}
    table = []
    for stem in PARENTS:
        p = pack.figs(load(stem, "P"))
        p0 = load(stem, "P0")
        print(f"\n== {stem}\n  {line('P', p)}" + ("" if p["robust"] else " (parent fails the few-stocks tests)"))
        table.append({"stem": stem, "tag": "P", **p})
        stop_rate = lambda d: 100 * sum(t["reason"] in ("stop", "stop_gap") for t in d) / len(d)
        passed[stem] = []
        tags = [t for t in SINGLES + (extra_tags or []) if (RES / "all" / f"{stem}--{t}.json").exists()]
        for tag in tags:
            d = load(stem, tag)
            v = pack.figs(d)
            f = fails(v, p)
            if not f:
                passed[stem].append(tag)
            print("  " + line(tag, v, "PASS" if not f else "fail: " + "; ".join(f)))
            table.append({"stem": stem, "tag": tag, **v, "fails": f})
            print(f"     check vs bars: {check_rules(stem, tag) or 'nothing to check'}")
            if tag in ("J1", "J1b"):
                cond = (lambda t: t["x"]["open_over"] >= t["x"]["sig"]) if tag == "J1" else (lambda t: t["x"]["open_over"] > 0)
                rem = [t for t in p0 if cond(t)]
                cx = load_orders(stem, tag)["cancels"]
                print(f"     parent fills this rule removes: {len(rem)} of {len(p0)} ({100 * len(rem) / len(p0):.0f}%), "
                      f"their mean R {np.mean([t['r'] for t in rem]):+.3f}, win {100 * np.mean([t['r'] > 0 for t in rem]):.1f}%; "
                      f"cancellations in the run {len(cx)}")
            if "V1" in tag.split("+"):
                print(f"     stop-out rate {stop_rate(d):.1f}% vs parent {stop_rate(p0):.1f}%; median stop width "
                      f"{np.median([(t['entry'] - t['stop']) / t['entry'] for t in d]) * 100:.2f}% vs parent "
                      f"{np.median([(t['entry'] - t['stop']) / t['entry'] for t in p0]) * 100:.2f}% of entry")
        print(f"     check vs bars on P0 (must find breaks, so the check can fail): {check_rules(stem, 'P0')}")
    (RES / "judge_table.json").write_text(json.dumps(table, indent=1, default=str))
    print("\nPASSED on design:", json.dumps(passed))
    return passed


def cmd_combo() -> None:
    passed = judge()
    todo = {s: "+".join(t for t in COMBINABLE if t in v) for s, v in passed.items()
            if sum(t in COMBINABLE for t in v) >= 2}
    (RES / "combo_plan.json").write_text(json.dumps({"fixed_at": time.strftime("%Y-%m-%d %H:%M:%S"), "plan": todo}))
    print("COMBINATIONS fixed before running:", todo or "none (no parent has two passing single variants)")
    for stem, tag in todo.items():
        cmd_variants([stem], (tag,))
    if todo:
        judge(sorted(set(todo.values())))


# ── causality: every measure at bar t equals the one computed on bars up to t only; planted leaks are caught ──
def prefix_mismatch(fn, c: np.ndarray, at: np.ndarray) -> int:
    full = fn(c)
    bad = 0
    for t in at:
        a, b = fn(c[:t + 1])[t], full[t]
        bad += not ((np.isnan(a) and np.isnan(b)) or abs(a - b) <= 1e-12 * max(1.0, abs(b)))
    return bad


def cmd_causality() -> None:
    rng = np.random.default_rng(7)
    syms = ["IDX:BBCA", "IDX:BUMI", "IDX:TLKM", "IDX:ANTM"]
    ahead = lambda x, n: np.append(x[n:], [np.nan] * n)  # planted: the value n bars ahead
    tests = {"sigma": ewma_sigma, "sigma LEAK next bar": lambda c: ahead(ewma_sigma(c), 1),
             "jumps": lambda c: jump_count(c, ewma_sigma(c)),
             # a jump test against sigma one bar ahead only reaches the tested bar's own close (not the future), so the
             # future leak planted here is sigma two bars ahead; the same-bar fault is caught by the plain loop below
             "jumps LEAK sigma 2 bars ahead": lambda c: jump_count(c, ahead(ewma_sigma(c), 2))}
    for sym in syms:
        c = h6.bars(sym)["close"].to_numpy(float)
        at = np.sort(rng.choice(np.arange(300, len(c) - 1), 40, replace=False))
        row = [f"{name}: {prefix_mismatch(fn, c, at)}/40" for name, fn in tests.items()]
        sg = slow_sigma(c)
        row.append(f"sigma vs plain loop max diff {np.nanmax(np.abs(ewma_sigma(c) - sg)):.1e}")
        jc, jsame = jump_count(c, ewma_sigma(c)), jump_count(c, ahead(ewma_sigma(c), 1))
        row.append(f"jumps vs plain loop (prior-close sigma) differ {sum(jc[t] != slow_jumps(c, sg, t) for t in at)}/40, "
                   f"same-bar-sigma fault differs {sum(jsame[t] != slow_jumps(c, sg, t) for t in at)}/40")
        print(f"{sym}: " + "; ".join(row))
    close = ihsg_close()
    full, _ = garch_gate(close)
    pos = np.sort(rng.choice(np.flatnonzero(close.index >= pd.Timestamp("2015-01-01", tz="UTC")), 6, replace=False))
    for leak in (None, "fit_same_year", "next_return"):
        lf = full if leak is None else garch_gate(close, leak)[0]
        bad_f = bad_g = 0
        for t in pos:
            pre, _ = garch_gate(close.iloc[:t + 1], leak)
            a, b = pre["f"].iloc[t], lf["f"].iloc[t]
            bad_f += not abs(a - b) <= 1e-12 * abs(b)
            bad_g += bool(pre["gate"].iloc[t]) != bool(lf["gate"].iloc[t])
        print(f"IHSG GARCH {leak or 'as built'}: forecast differs from the prefix-only value on {bad_f}/6 dates, "
              f"gate differs on {bad_g}/6")
    saved = gate_table()
    print(f"saved ihsg_gate.csv equals a fresh build: {bool((saved == full['gate'].reindex(saved.index)).all())}")


if __name__ == "__main__":
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "gate":
        cmd_gate()
    elif cmd == "base":
        cmd_base(rest or PARENTS)
    elif cmd == "variants":
        cmd_variants(rest or PARENTS)
    elif cmd == "judge":
        judge()
    elif cmd == "combo":
        cmd_combo()
    elif cmd == "causality":
        cmd_causality()
