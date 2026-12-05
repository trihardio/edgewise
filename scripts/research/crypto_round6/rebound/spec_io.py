"""Rebound search: version dict -> strategy YAML (the app's DSL) for the real-engine check and the frozen finalists."""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import features as F  # noqa: E402  (EXPR: feature -> DSL expression)

NEEDS_NEW_DSL = {"br_below20", "br_crash15", "br_crash25", "br_med_roc7", "br_n"}


def dsl(f: str) -> str:
    if f == "green":
        return "(close - open)"        # used as `> 0`
    if f == "uwick":
        return "(high - max(open, close)) / (high - low)"
    if f == "dvol30":
        return "prev(sma(close * volume, 30), 1)"
    if f == "dvol_ratio":
        return "volume / sma(volume, 20)"
    return F.EXPR[f]


def cond_dsl(c: tuple) -> str:
    f, op, thr = c
    if f in ("b_up200", "b_up50"):  # float 0/1 in the panel; the DSL value is a boolean
        return F.EXPR[f] if thr in (0.5, 0) and op == ">" else f"not ({F.EXPR[f]})"
    if f == "green":
        return "close > open" if op == ">" else "close <= open"
    return f"{dsl(f)} {op} {thr!r}"


def _q(s: str) -> str:
    return '"' + s.replace('"', '\\"') + '"'


def to_yaml(v: dict[str, Any], name: str, summary: str, header: list[str], parent: str = "Crypto Crash Rebound v2") -> str:
    L: list[str] = [f"# {x}" for x in header]
    L += [f"name: {name}", "summary: >-"] + [f"  {x}" for x in summary.split("\n")]
    L += ['spec_note: "[[Crypto Crash Rebound]]"', "status: idea   # round 6 finalist, frozen before any holdout look",
          "kind: swing", "market: crypto", "crypto_tier: alts", "symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]",
          "timeframe: 1d", "start: 2018-01-01", "end: null"]
    side = "short" if v.get("side") == "short" else "long"
    L += ["long: null"] if side == "short" else []
    L += [f"{side}:", "  rules:"]
    L += [f"    - {_q(cond_dsl(c))}" for c in v["trig"]]
    if v.get("conf"):
        L += ["  confluences:", f"    min_score: {v['min']}", "    items:"]
        for k, c in enumerate(v["conf"], 1):
            L += [f"      - {{name: {_q('C%d ' % k + cond_dsl(c)[:60].replace(chr(34), ''))}, when: {_q(cond_dsl(c))}, weight: 1}}"]
    L += ["short: null"] if side == "long" else []
    L += ["exit:"]
    kind, val = v["stop"]
    L += [{"low": f"  stop:   {{type: expr, value: {_q(f'close - low + {val} * atr(14)')}}}",
           "high": f"  stop:   {{type: expr, value: {_q(f'high - close + {val} * atr(14)')}}}",
           "atr": f"  stop:   {{type: atr, length: 14, mult: {val}}}",
           "pct": f"  stop:   {{type: percent, value: {val}}}"}[kind]]
    tg = v.get("tgt")
    L += ["  target: {type: none}" if tg is None else (f"  target: {{type: atr, mult: {tg[1]}}}" if tg[0] == "atr" else f"  target: {{type: rr, value: {tg[1]}}}")]
    xr = v.get("xr")
    if xr:
        if side == "short":
            L += [f"  exit_short_when: {_q(f'close <= sma(close, {xr[1]})')}"]
        else:
            L += [f"  exit_when: {_q(f'close >= sma(close, {xr[1]})' if xr[0] == 'sma' else f'rsi(close, 14) > {xr[1]}')}"]
    L += [f"  time_stop_bars: {v['ts']}"]
    man = v.get("man")
    if man:
        L += ["  manage:"]
        if man.get("partials"):
            L += ["    partials: [" + ", ".join(f"{{at_r: {p['at_r']}, pct: {p['pct']}}}" for p in man["partials"]) + "]"]
        if man.get("breakeven_at_r") is not None:
            L += [f"    breakeven_at_r: {man['breakeven_at_r']}"]
        if man.get("lock"):
            L += ["    lock: [" + ", ".join(f"{{at_r: {p['at_r']}, to_r: {p['to_r']}}}" for p in man["lock"]) + "]"]
        if man.get("take_early"):
            te = man["take_early"]
            L += [f"    take_early: {{{side}: {_q(cond_dsl(te['rule']))}, min_r: {te['min_r']}}}"]
        if man.get("trail"):
            t = man["trail"]
            L += [f"    trail: {{length: {t.get('length', 14)}, mult: {t['mult']}, after_r: {t['after_r']}}}"]
    L += ["risk:", "  initial_equity: 10000", "  risk_per_trade_pct: 1.0", "  max_position_pct: 20", "costs: market", ""]
    return "\n".join(L)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
