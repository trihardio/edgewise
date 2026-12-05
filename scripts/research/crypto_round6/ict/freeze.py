"""Version dict -> strategy YAML in the app's existing DSL, plus checks that the YAML gives the same signals as the arrays.

  .venv/bin/python -I scripts/research/crypto_round6/ict/freeze.py check <version-id>   (uses data < 2024-07-01 only)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import data as D  # noqa: E402
import versions as V  # noqa: E402

H = {"1h": 24, "4h": 6}
D200 = {"1h": 4800, "4h": 1200}
D50 = {"1h": 1200, "4h": 300}


def flag_expr(name: str, tf: str) -> str:
    m = re.match(r"^(swl|swh|cb|cs)(\d)$", name)
    if m:
        return {"swl": "sweep_low", "swh": "sweep_high", "cb": "cisd_bull", "cs": "cisd_bear"}[m.group(1)] + f"({m.group(2)})"
    if name.startswith("ses_"):
        return f"session('{name[4:]}')"
    return {"ob_bull": "in_ob_bull(3)", "ob_bear": "in_ob_bear(3)", "fvg_bull": "in_fvg_bull(20)", "fvg_bear": "in_fvg_bear(20)",
            "dem": "in_demand()", "sup": "in_supply()", "disc": "discount(50)", "prem": "premium(50)",
            "sw_pdl": "(low < pdl() and close > pdl())", "sw_pdh": "(high > pdh() and close < pdh())"}[name]


def num_expr(name: str, tf: str) -> str:
    return {"taker1": "taker(1)", "taker3": "taker(3)", "taker6": "taker(6)", "rsi14": "rsi(close, 14)", "rvol": "rvol(20)",
            "rpos50": "range_pos(50)", "rpos100": "range_pos(100)", "fib_up": "fib_retrace(5)", "fib_dn": "fib_retrace(5, 'down')",
            "e50": "(close / ema(close, 50) - 1)", "e200": "(close / ema(close, 200) - 1)",
            "e200_slope": f"(ema(close, 200) / prev(ema(close, 200), {H[tf]}) - 1)", "atrp": "(atr(14) / close * 100)",
            "btc_e200": "btc('close / ema(close, 200) - 1')", "btc_d50": f"btc('close / sma(close, {D50[tf]}) - 1')",
            "btc_d200": f"btc('close / sma(close, {D200[tf]}) - 1')", "btc_roc": f"btc('roc(close, {H[tf]})')",
            "btc_rsi": "btc('rsi(close, 14)')"}[name]


def atom_expr(a: str, tf: str) -> str:
    if "|" in a:
        return "(" + " or ".join(atom_expr(x, tf) for x in a.split("|")) + ")"
    neg, name, op, val = V.ATOM.match(a).groups()
    if op is None:
        e = flag_expr(name, tf)
        return f"not {e}" if neg else e
    return f"{num_expr(name, tf)} {op} {val}"


def recent_expr(flags: list[str], lb: int, tf: str) -> str:
    e = " or ".join(flag_expr(f, tf) for f in flags)
    return f"highest({e}, {lb}) > 0"


def side_rules(v: dict, side: str) -> tuple[list[str], list[dict]]:
    w = V.side_atoms(v, side)
    tf = v["tf"]
    rules = []
    if w.get("sweep"):
        rules.append(recent_expr(w["sweep"]["flags"], w["sweep"]["lb"], tf))
    if w.get("cisd"):
        rules.append(recent_expr(w["cisd"]["flags"], w["cisd"]["lb"], tf))
    if w.get("poi"):
        e = " or ".join(flag_expr(p, tf) for p in w["poi"])
        rules.append(f"highest({e}, {v['poi_lb']}) > 0" if v.get("poi_lb", 0) > 1 else f"({e})")
    for a in w.get("filters") or []:
        rules.append(atom_expr(a, tf))
    conf = [{"name": a.replace("|", " or "), "when": atom_expr(a, tf), "weight": 1} for a in (w.get("conf") or [])]
    return rules, conf


def to_yaml(v: dict, name: str, summary: str, ver_note: str = "") -> str:
    tf = v["tf"]
    out = [f"# ICT round 6 finalist ({ver_note}). Parents: strategies/ict-sweep-cisd-poi-v2..v5.yaml.",
           "# Concepts: [[Liquidity Sweep]] · [[CISD]] · [[Point of Interest]] · [[Kill Zones]]",
           f"name: {name}", "summary: >-"]
    out += [f"  {ln}" for ln in _wrap(summary)]
    out += ["spec_note: \"[[ICT Sweep CISD POI]]\"", "status: idea", "market: crypto",
            "symbols: [BINANCE:BTCUSDT]", f"timeframe: {tf}", "start: 2020-01-01", "end: null", ""]
    st = v["stop"]
    sides = ["long", "short"] if v["side"] == "both" else [v["side"]]
    for side in sides:
        rules, conf = side_rules(v, side)
        out.append(f"{side}:")
        out.append("  rules:")
        out += [f"    - {json.dumps(r)}" for r in rules] or ["    - \"true\""]
        if conf:
            out += ["  confluences:", f"    min_score: {int(v.get('min_conf', 1))}", "    items:"]
            out += [f"      - {{name: {json.dumps(c['name'])}, when: {json.dumps(c['when'])}, weight: 1}}" for c in conf]
        out.append("")
    out.append("exit:")
    if st["kind"] == "atr":
        out.append(f"  stop: {{type: atr, length: 14, mult: {st['m']:g}}}")
    else:
        L, k = st["L"], st["k"]
        if "long" in sides:
            out.append(f"  stop: {{type: expr, value: \"close - lowest(low, {L}) + {k:g} * atr(14)\"}}")
        else:
            out.append(f"  stop: {{type: expr, value: \"highest(high, {L}) - close + {k:g} * atr(14)\"}}")
        if v["side"] == "both":
            out.append(f"  stop_short: {{type: expr, value: \"highest(high, {L}) - close + {k:g} * atr(14)\"}}")
    out += [f"  target: {{type: rr, value: {v['rr']:g}}}", f"  time_stop_bars: {v['tstop']}"]
    if v.get("manage"):
        out.append(f"  manage: {json.dumps(v['manage'])}")
    out += ["", "risk: {initial_equity: 10000, risk_per_trade_pct: 0.5, max_position_pct: 100}", "costs: market", ""]
    return "\n".join(out)


def _wrap(s: str, w: int = 110) -> list[str]:
    words, ln, out = s.split(), "", []
    for x in words:
        if len(ln) + len(x) + 1 > w:
            out.append(ln)
            ln = x
        else:
            ln = f"{ln} {x}".strip()
    return out + [ln]


def check_yaml(path: str, v: dict, syms: list[str], n_win: int = 150, seed: int = 0) -> dict:
    """(a) the YAML's own signals (app code, `build_signals`) equal the arrays used in the search, bar for bar;
    (b) the last-499-bars window (what the live scan loads) gives the same latest signal as the full history."""
    from edgewise.backtest import batch
    from edgewise.strategies.spec import build_signals, load_spec
    spec = load_spec(path)
    res = {}
    rng = np.random.default_rng(seed)
    for sym in syms:
        F = core.load_features(sym, v["tf"])
        df = D.bars(sym, v["tf"])
        assert df.index.max() < D.HOLD
        name = f"BINANCE:{sym}.P"
        df = df[["open", "high", "low", "close", "volume", "taker"]].copy()
        df.attrs["symbol"] = name
        s = batch.stock_spec(spec, "intraday", name, None, None, None)
        sig = build_signals(s, df)
        le, se = V.entry_array(F, v, "long"), V.entry_array(F, v, "short")
        if v["side"] != "both":
            le, se = (le, np.zeros_like(se)) if v["side"] == "long" else (np.zeros_like(le), se)
        sd = V.stop_dist(F, v, "long"), V.stop_dist(F, v, "short")
        a = sig["long_entry"].to_numpy(bool)
        b = sig["short_entry"].to_numpy(bool)
        sdl = sig["stop_dist"].to_numpy(float)
        both = a & le
        res[sym] = {"long_diff": int((a != le).sum()), "short_diff": int((b != se).sum()), "long_n": int(le.sum()),
                    "short_n": int(se.sum()),
                    "stop_maxdiff": float(np.nanmax(np.abs(sdl[both] - sd[0][both]))) if both.any() else 0.0}
        # (b) 499-bar window: latest signal on the window equals the full-history signal at that bar
        hits = np.flatnonzero(le | se)
        picks = list(rng.choice(hits, size=min(n_win // 2, len(hits)), replace=False)) if len(hits) else []
        picks += list(rng.integers(600, len(df), size=n_win // 2))
        bad = 0
        for i in picks:
            w = df.iloc[max(0, i - 498): i + 1].copy()
            w.attrs["symbol"] = name
            g = build_signals(s, w)
            bad += int(bool(g["long_entry"].iloc[-1]) != bool(a[i]) or bool(g["short_entry"].iloc[-1]) != bool(b[i]))
        res[sym]["win499_mismatch"] = f"{bad}/{len(picks)}"
    return res


if __name__ == "__main__":
    print("use from the finalist script")
