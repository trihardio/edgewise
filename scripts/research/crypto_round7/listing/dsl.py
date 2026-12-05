"""Version dict -> strategy YAML in the app's DSL (docs/strategy-dsl.md), for the real-engine check and frozen finalists.

Listing age in the DSL, with no new input: a window of n bars is NaN until the series has n bars, so
`sma(close, k) > 0` is true exactly from the k-th bar of the loaded series. On a perp's own candles (the live scan loads
`BINANCE:XXXUSDT.P`, at most 499 daily bars) the k-th bar is perp age k-1 days. Age >= a is `sma(close, a+1) > 0`,
age <= b is `not (sma(close, b+2) > 0)`. Valid while b+2 <= 499 (an upper bound above that is dropped: the series
never holds more than 499 bars, so `age >= a` for a <= 498 still reads correctly).
"""

from __future__ import annotations

import yaml

BTC_EXPR = {"up200": "btc('close > sma(close, 200)')", "dn200": "btc('close < sma(close, 200)')",
            "up50": "btc('close > sma(close, 50)')", "dn50": "btc('close < sma(close, 50)')",
            "m20up": "btc('roc(close, 20) > 0')", "m20dn": "btc('roc(close, 20) < 0')",
            "crash7": "btc('roc(close, 7) < -8')"}
TRIG_EXPR = {"red": "close < open", "green": "close > open", "lower_close": "close < prev(close, 1)",
             "higher_close": "close > prev(close, 1)", "rvol_hi": "rvol(10) > 1.5", "rvol_lo": "rvol(10) < 1.0",
             "rsi_hi": "rsi(close, 14) > 70", "rsi_lo": "rsi(close, 14) < 30"}


def rules(v: dict, new_input: bool = False) -> list[str]:
    """new_input=True: spot-clock age as the new input `listing_age()` (days since the coin's first Binance spot bar)."""
    a, w = v["a"], v["w"]
    out = []
    if new_input:
        if a > 0:
            out.append(f"listing_age() >= {a}")
        out.append(f"listing_age() <= {a + w}")
    elif a > 0:
        out.append(f"sma(close, {a + 1}) > 0")                      # age >= a
    if not new_input and a + w + 2 <= 499:
        out.append(f"not (sma(close, {a + w + 2}) > 0)")            # age <= a + w
    if "roc" in v:
        n, op, x = v["roc"]
        out.append(f"roc(close, {n}) > {x:g}" if op == ">" else f"roc(close, {n}) < {-x:g}")
    if "off" in v:
        n, y, kd = v["off"]
        out.append(f"close <= highest(high, {n}) * {1 - y:g}" if kd == "below" else f"close >= highest(high, {n}) * {1 - y:g}")
    if "btc" in v:
        out.append(BTC_EXPR[v["btc"]])
    if "trig" in v:
        out.append(TRIG_EXPR[v["trig"]])
    return out


def stop_block(v: dict) -> dict:
    s = v["stop"]
    if s[0] == "pct":
        return {"type": "percent", "value": s[1]}
    if s[0] == "atr":
        return {"type": "expr", "value": f"max(atr(14) * {s[1]:g}, 0.05 * close)"}
    n, buf = s[1], s[2]
    pad = f" + {buf:g} * close" if buf else ""
    e = f"highest(high, {n}) - close{pad}" if v["side"] == -1 else f"close - lowest(low, {n}){pad}"
    return {"type": "expr", "value": f"max({e}, 0.05 * close)"}


def to_spec(v: dict, name: str, summary: str, header: str = "", new_input: bool = False) -> dict:
    side = "short" if v["side"] == -1 else "long"
    spec = {"name": name, "summary": summary, "status": "idea", "kind": "swing", "market": "crypto", "crypto_tier": "alts",
            "symbols": ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT"], "timeframe": "1d",
            "start": "2018-01-01", "end": None, "indicators": {},
            "long": {"rules": rules(v, new_input)} if side == "long" else None,
            "short": {"rules": rules(v, new_input)} if side == "short" else None,
            "exit": {"stop": stop_block(v),
                     "target": ({"type": "rr", "value": v["tgt"][1]} if v.get("tgt") else {"type": "none"}),
                     "time_stop_bars": v["hold"]},
            "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 20}, "costs": "market"}
    if v.get("man"):
        spec["exit"]["manage"] = v["man"]
    return spec


def dump(spec: dict, header: str = "") -> str:
    body = yaml.safe_dump(spec, sort_keys=False, width=120, default_flow_style=False)
    return ("".join(f"# {ln}\n" for ln in header.splitlines()) + body)
