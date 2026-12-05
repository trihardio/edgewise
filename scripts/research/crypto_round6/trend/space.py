"""Search space: every condition is one self-contained DSL expression, used both by the fast path (features.py
evaluates it with the repo's Evaluator) and by the spec writer (spec_dict puts it in a strategy's rules), so the fast
path and the engine read the same rule text.

A version = {"side", "conds": [entry condition names], "ms": confluence min score, "mkt": regime key,
             "stop": ATR mult, "xm": exit channel, "rx": regime exit 0/1, "man": management key, "cap": hold cap
             (0 = the app's 126 days), "uni": 40 | 100}.
"""

from __future__ import annotations

import hashlib
import json

# entry conditions, long side (L) and short side (S)
COND_L = {
    # triggers: breakouts
    "don10": "close > prev(donchian_upper(10), 1)",
    "don20": "close > prev(donchian_upper(20), 1)",
    "don30": "close > prev(donchian_upper(30), 1)",
    "don55": "close > prev(donchian_upper(55), 1)",
    "don100": "close > prev(donchian_upper(100), 1)",
    "don200": "close > prev(donchian_upper(200), 1)",
    "sq": "highest(prev(squeeze(20), 1), 10) > 0",
    "macx20": "crosses_above(ema(close, 20), ema(close, 80))",
    "macx50": "crosses_above(ema(close, 50), ema(close, 200))",
    # triggers: pullbacks inside a trend (buy weakness)
    "rsi3lo": "rsi(close, 3) < 15",
    "rsi2lo": "rsi(close, 2) < 10",
    "bblo": "close < bb_lower(close, 20, 2)",
    "dd5": "roc(close, 5) < -10",
    "under20": "close < ema(close, 20)",
    "back20": "crosses_above(close, ema(close, 20))",
    # coin trend filters
    "e50": "close > ema(close, 50)",
    "e100": "close > ema(close, 100)",
    "e200": "close > ema(close, 200)",
    "x50_200": "ema(close, 50) > ema(close, 200)",
    "slope50": "ema(close, 50) > prev(ema(close, 50), 10)",
    "notext": "close < 1.3 * ema(close, 20)",
    # selection: strength against BTC and the other coins
    "rs20": "close / btc('close') > sma(close / btc('close'), 20)",
    "rs50": "close / btc('close') > sma(close / btc('close'), 50)",
    "rs100": "close / btc('close') > sma(close / btc('close'), 100)",
    "rsroc30": "roc(close, 30) > btc('roc(close, 30)')",
    "rsroc90": "roc(close, 90) > btc('roc(close, 90)')",
    "xr30_10": "xrank('roc(close, 30)') <= 10",
    "xr30_5": "xrank('roc(close, 30)') <= 5",
    "xr90_10": "xrank('roc(close, 90)') <= 10",
    "xr7_10": "xrank('roc(close, 7)') <= 10",
    # volume
    "rvol2": "rvol(20) > 2",
    "lowvol": "atr(14) / close < sma(atr(14) / close, 100)",
}
COND_S = {
    "don10": "close < prev(donchian_lower(10), 1)",
    "don20": "close < prev(donchian_lower(20), 1)",
    "don30": "close < prev(donchian_lower(30), 1)",
    "don55": "close < prev(donchian_lower(55), 1)",
    "don100": "close < prev(donchian_lower(100), 1)",
    "sq": "highest(prev(squeeze(20), 1), 10) > 0",
    "macx20": "crosses_below(ema(close, 20), ema(close, 80))",
    "rsi3hi": "rsi(close, 3) > 85",
    "bbhi": "close > bb_upper(close, 20, 2)",
    "up5": "roc(close, 5) > 10",
    "over20": "close > ema(close, 20)",
    "back20": "crosses_below(close, ema(close, 20))",
    "e50": "close < ema(close, 50)",
    "e100": "close < ema(close, 100)",
    "e200": "close < ema(close, 200)",
    "x50_200": "ema(close, 50) < ema(close, 200)",
    "slope50": "ema(close, 50) < prev(ema(close, 50), 10)",
    "rs20": "close / btc('close') < sma(close / btc('close'), 20)",
    "rs50": "close / btc('close') < sma(close / btc('close'), 50)",
    "rsroc30": "roc(close, 30) < btc('roc(close, 30)')",
    "xr30_10": "xrank('roc(close, 30)') >= 31",
    "xr90_10": "xrank('roc(close, 90)') >= 31",
    "rvol2": "rvol(20) > 2",
    # one-step neighbours of the validation survivors' parameters (added after the validation pick, used only to
    # move a survivor's parameters one step; not searched)
    "over10": "close > ema(close, 10)", "over30": "close > ema(close, 30)",
    "bbhi15": "close > bb_upper(close, 20, 1.5)", "bbhi25": "close > bb_upper(close, 20, 2.5)",
    "bbhi14": "close > bb_upper(close, 14, 2)", "bbhi30": "close > bb_upper(close, 30, 2)",
    "rsroc20": "roc(close, 20) < btc('roc(close, 20)')", "rsroc60": "roc(close, 60) < btc('roc(close, 60)')",
    "xr30_5": "xrank('roc(close, 30)') >= 36", "xr30_15": "xrank('roc(close, 30)') >= 26",
    "xr20_10": "xrank('roc(close, 20)') >= 31", "xr60_10": "xrank('roc(close, 60)') >= 31",
}
# the parents' five confluences (v3), mirrored for shorts
CONF_L = [("ADX 14 > 20", "adx(14) > 20"), ("RVOL 20 > 1.5", "rvol(20) > 1.5"),
          ("Strong close", "(close - low) / (high - low) > 0.6"), ("Efficiency 20 > 0.3", "efficiency(close, 20) > 0.3"),
          ("BTC 20-day momentum up", "btc('roc(close, 20) > 0')")]
CONF_S = [("ADX 14 > 20", "adx(14) > 20"), ("RVOL 20 > 1.5", "rvol(20) > 1.5"),
          ("Weak close", "(close - low) / (high - low) < 0.4"), ("Efficiency 20 > 0.3", "efficiency(close, 20) > 0.3"),
          ("BTC 20-day momentum down", "btc('roc(close, 20) < 0')")]
# market regimes: (long rules, short rules); market data only (BTC, breadth, alt basket, stablecoins)
MKT = {
    "none": ([], []),
    "b200": (["btc('close > sma(close, 200)')"], ["btc('close < sma(close, 200)')"]),
    "b100": (["btc('close > sma(close, 100)')"], ["btc('close < sma(close, 100)')"]),
    "b50": (["btc('close > sma(close, 50)')"], ["btc('close < sma(close, 50)')"]),
    "b30": (["btc('close > sma(close, 30)')"], ["btc('close < sma(close, 30)')"]),
    "b70": (["btc('close > sma(close, 70)')"], ["btc('close < sma(close, 70)')"]),
    "br50_4": (["cbreadth(50) > 0.4"], ["cbreadth(50) < 0.4"]),
    "br50_5": (["cbreadth(50) > 0.5"], ["cbreadth(50) < 0.5"]),
    "br50_6": (["cbreadth(50) > 0.6"], ["cbreadth(50) < 0.3"]),
    "br200_5": (["cbreadth(200) > 0.5"], ["cbreadth(200) < 0.5"]),
    "alt50": (["altbtc() > sma(altbtc(), 50)"], ["altbtc() < sma(altbtc(), 50)"]),
    "st30": (["roc(stable(), 30) > 0"], ["roc(stable(), 30) < 0"]),
    "b200_br50": (["btc('close > sma(close, 200)')", "cbreadth(50) > 0.5"],
                  ["btc('close < sma(close, 200)')", "cbreadth(50) < 0.5"]),
    "b200_alt": (["btc('close > sma(close, 200)')", "altbtc() > sma(altbtc(), 50)"],
                 ["btc('close < sma(close, 200)')", "altbtc() < sma(altbtc(), 50)"]),
    "b200_st": (["btc('close > sma(close, 200)')", "roc(stable(), 30) > 0"],
                ["btc('close < sma(close, 200)')", "roc(stable(), 30) < 0"]),
}
MANAGE = {
    "none": None,
    "be1": {"breakeven_at_r": 1},
    "be05": {"breakeven_at_r": 0.5},
    "guard": {"partials": [{"at_r": 1, "pct": 33}], "breakeven_at_r": 1, "lock": [{"at_r": 2, "to_r": 1}]},
    "p50": {"partials": [{"at_r": 2, "pct": 50}]},
    "p33x2": {"partials": [{"at_r": 2, "pct": 33}, {"at_r": 4, "pct": 33}], "breakeven_at_r": 1},
    "trail": {"trail": {"length": 14, "mult": 3, "after_r": 2}},
    "lock": {"lock": [{"at_r": 3, "to_r": 1}, {"at_r": 5, "to_r": 3}]},
    "te": {"take_early": {"long": "rsi(close, 14) > 80", "short": "rsi(close, 14) < 20", "min_r": 2}},
    "p50be05": {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 0.5},
}
EXIT_KEYS = ("side", "stop", "xm", "rx", "mkt", "man", "cap")
DEFAULT = {"side": "L", "conds": ["don20", "e100"], "ms": 3, "mkt": "b200", "stop": 1.5, "xm": 10, "rx": 1,
           "man": "none", "cap": 0, "uni": 40}


def full(v: dict) -> dict:
    v = {**DEFAULT, **v}
    v["conds"] = sorted(v["conds"])
    return v


def vid(v: dict) -> str:
    return hashlib.sha1(json.dumps(full(v), sort_keys=True).encode()).hexdigest()[:12]


def exit_cfg(v: dict) -> dict:
    """What a trade's outcome depends on (entry day aside). Without the regime exit the regime does not matter."""
    v = full(v)
    x = {k: v[k] for k in EXIT_KEYS}
    if not x["rx"]:
        x["mkt"] = "-"
    return x


def xid(x: dict) -> str:
    return hashlib.sha1(json.dumps(x, sort_keys=True).encode()).hexdigest()[:10]


def exit_when(x: dict) -> str:
    L = x["side"] == "L"
    on = MKT[x["mkt"]][0 if L else 1] if x["rx"] and x["mkt"] not in ("-", "none") else []
    base = f"close < prev(donchian_lower({x['xm']}), 1)" if L else f"close > prev(donchian_upper({x['xm']}), 1)"
    return base + (f" or not ({' and '.join(on)})" if on else "")


def spec_dict(v: dict, name: str | None = None) -> dict:
    v = full(v)
    L = v["side"] == "L"
    conds, conf = (COND_L, CONF_L) if L else (COND_S, CONF_S)
    rules = [conds[c] for c in v["conds"]] + MKT[v["mkt"]][0 if L else 1]
    side = {"rules": rules, "confluences": {"min_score": v["ms"],
                                            "items": [{"name": n, "when": w, "weight": 1} for n, w in conf]}}
    ex = {"stop": {"type": "atr", "length": 14, "mult": v["stop"]}, "target": {"type": "none"},
          ("exit_when" if L else "exit_short_when"): exit_when(exit_cfg(v))}
    if MANAGE[v["man"]]:
        ex["manage"] = MANAGE[v["man"]]
    if v["cap"]:
        ex["time_stop_bars"] = int(v["cap"])
    return {"name": name or f"Crypto Trend R6 {vid(v)}", "summary": json.dumps(v, sort_keys=True), "status": "idea",
            "kind": "swing", "market": "crypto", "crypto_tier": "alts", "symbols": ["BINANCE:BTCUSDT"],
            "timeframe": "1d", "start": "2017-08-17", "indicators": {},
            "long": side if L else None, "short": None if L else side, "exit": ex,
            "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 20}, "costs": "market"}
