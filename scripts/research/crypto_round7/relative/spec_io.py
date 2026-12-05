"""Round 7 relative search: version dict -> strategy YAML in the app's DSL (real-engine check and frozen finalists).

Ratio features use `btc("close")` for the BTC leg, which the DSL already has. The other legs need new DSL inputs; this
module writes them as pair("ETHUSDT", "close"), basket("close", 20), hedge_z(...), pair_z(...) and
`dsl_ext.py` implements the same functions for the research engine runs only (never in src/).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402
import panel as PN  # noqa: E402

REF = {"b": 'btc("close")', "e": 'pair("ETHUSDT", "close")', "k": 'basket("close", 20)', "K": 'basket("close", 40)'}
EB = 'pair("ETHUSDT", "close") / btc("close")'
AB = 'basket_alt("close") / btc("close")'


def new_dsl(f: str) -> bool:
    sp = checks._split(f)
    if f.startswith(("eb_", "ab_", "alt_")):
        return True
    if sp is None:
        return False
    kind, ref, _ = sp
    return ref in ("e", "k", "K") or kind in ("h", "r", "zp", "padf", "phl", "pcor")


def dsl(f: str) -> str:
    if f in PN.EXPR:
        return PN.EXPR[f]
    if f.startswith(("eb_", "ab_", "alt_")):
        base = {"eb": EB, "ab": AB}.get(f.split("_")[0], "basket_alt(\"close\")")
        kind = f.split("_", 1)[1]
        if f.startswith("alt_"):
            base = 'basket_alt("close")'
        if kind.startswith("sma"):
            n = int(kind[3:])
            return f"({base}) / sma({base}, {n}) - 1"
        if kind.startswith("roc"):
            return f"roc({base}, {int(kind[3:])})"
        if kind.startswith("dd"):
            n = int(kind[2:])
            return f"({base}) / highest({base}, {n}) - 1"
        if kind.startswith("up"):
            n = int(kind[2:])
            return f"({base}) / lowest({base}, {n}) - 1"
        if kind.startswith("z"):
            return f"zscore({base}, {int(kind[1:])})"
        if kind.startswith("up50"):
            pass
        if f == "alt_up50":
            return f"({base}) / sma({base}, 50) - 1"
        if f == "alt_roc30":
            return f"roc({base}, 30)"
    sp = checks._split(f)
    if sp is None:
        raise KeyError(f)
    kind, ref, n = sp
    if kind in ("zp", "padf", "phl", "pcor"):
        return f"{kind}({n})"
    r = f"close / {REF[ref]}"
    if kind == "z":
        return f"zscore({r}, {n})"
    if kind == "roc":
        return f"roc({r}, {n})"
    if kind == "dd":
        return f"({r}) / highest({r}, {n}) - 1"
    if kind == "up":
        return f"({r}) / lowest({r}, {n}) - 1"
    if kind == "sma":
        return f"({r}) / sma({r}, {n}) - 1"
    if kind == "h":
        return f"hedge_z({REF[ref]}, {n})"
    if kind == "r":
        return f"hedge_ret_z({REF[ref]}, {n})"
    raise KeyError(f)


def cond_dsl(c) -> str:
    f, op, thr = c
    if f in ("b_up200", "b_up50", "b_up100"):
        return PN.EXPR[f] if op == ">" else f"not ({PN.EXPR[f]})"
    return f"{dsl(f)} {op} {thr!r}"


def _q(s: str) -> str:
    return '"' + s.replace('"', '\\"') + '"'


def to_yaml(v: dict[str, Any], name: str, summary: str, header: list[str]) -> str:
    L: list[str] = [f"# {x}" for x in header]
    L += [f"name: {name}", "summary: >-"] + [f"  {x}" for x in summary.split("\n")]
    L += ['spec_note: "[[Crypto Relative Value]]"', "status: idea   # round 7 relative search, frozen before any holdout look",
          "kind: swing", "market: crypto", "crypto_tier: alts", "symbols: [BINANCE:BTCUSDT, BINANCE:ETHUSDT, BINANCE:SOLUSDT]",
          "timeframe: 1d", "start: 2018-01-01", "end: null"]
    side = v["side"]
    L += ["long: null"] if side == "short" else []
    L += [f"{side}:", "  rules:"]
    L += [f"    - {_q(cond_dsl(c))}" for c in v["trig"]]
    if v.get("conf"):
        L += ["  confluences:", f"    min_score: {v['min']}", "    items:"]
        for k, c in enumerate(v["conf"], 1):
            L += [f"      - {{name: {_q('C%d' % k)}, when: {_q(cond_dsl(c))}, weight: 1}}"]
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
        key = "exit_short_when" if side == "short" else "exit_when"
        if xr[0] == "sma":
            e = f"close <= sma(close, {xr[1]})" if side == "short" else f"close >= sma(close, {xr[1]})"
        else:
            e = cond_dsl(xr[1:])
        L += [f"  {key}: {_q(e)}"]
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
        if man.get("trail"):
            t = man["trail"]
            L += [f"    trail: {{length: {t.get('length', 14)}, mult: {t['mult']}, after_r: {t['after_r']}}}"]
    L += ["risk:", "  initial_equity: 10000", "  risk_per_trade_pct: 1.0", "  max_position_pct: 20", "costs: market", ""]
    return "\n".join(L)
