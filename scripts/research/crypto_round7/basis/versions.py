"""Basis search: a version = side + entry conditions on panel features + an exit configuration (sim.exit_space) + a
point-in-time universe. Conditions are DSL expressions (features.EXPR), so every version writes as a strategy YAML.

  v = {"side": "L", "conds": [["zb90", "<", -2.0], ["roc7", "<", -10.0]], "x": {...}, "uni": "top250", "fam": "L1"}
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import features as F  # noqa: E402
import sim  # noqa: E402

# boolean features: the DSL text when true, and its complement (NaN reads false in both, as in the panel's >= 0.5)
BOOL = {"hi20": "close <= prev(highest(high, 20), 1)", "hi55": "close <= prev(highest(high, 55), 1)",
        "lo20": "close >= prev(lowest(low, 20), 1)", "lo55": "close >= prev(lowest(low, 55), 1)",
        "b_up200": "btc('close <= sma(close, 200)')", "b_up50": "btc('close <= sma(close, 50)')"}


def cond_text(c) -> str:
    f, op, thr = c
    e = F.EXPR[f]
    if f in BOOL:
        return e if thr else BOOL[f]
    return f"{e} {op} {thr:g}"


def cond_mask(P: sim.Panel, c) -> np.ndarray:
    f, op, thr = c
    x = P.X[f]
    if f in BOOL:
        return (x >= 0.5) if thr else (x < 0.5) & np.isfinite(x)
    with np.errstate(invalid="ignore"):
        return (x < thr) if op == "<" else (x > thr)


def entry_mask(P: sim.Panel, v: dict) -> np.ndarray:
    m = P.can.copy()
    for c in v["conds"]:
        m &= cond_mask(P, c)
    return m


def market_mask(P: sim.Panel, v: dict) -> np.ndarray:
    """The rule's market filter (its BTC conditions) for the any-day random check."""
    m = np.ones(P.n, bool)
    for c in v["conds"]:
        if c[0].startswith("b_"):
            m &= cond_mask(P, c)
    return m


def trades(P: sim.Panel, v: dict, R: np.ndarray, XK: np.ndarray) -> np.ndarray:
    """Taken signal rows over the whole panel (engine-equivalent: sequencing ignores membership and windows)."""
    return sim.sequence(np.flatnonzero(entry_mask(P, v)), R, XK)


def to_yaml(v: dict, name: str, summary: str = "") -> str:
    d = 1 if v["side"] == "L" else -1
    x = v["x"]
    target, man = sim.cfg_parts(x)
    rules = [cond_text(c) for c in v["conds"]]
    ex: dict = {"stop": {"type": "atr", "length": 14, "mult": x["m"]},
                "target": {"type": "rr", "value": target[1]} if target else {"type": "none"},
                "time_stop_bars": x["ts"]}
    if x["xr"]:
        ex["exit_when" if d == 1 else "exit_short_when"] = "zscore(basis(1), 90) > 0" if d == 1 else "zscore(basis(1), 90) < 0"
    if man:
        ex["manage"] = man
    spec = {"name": name, "summary": summary or name, "status": "idea", "kind": "swing", "market": "crypto",
            "crypto_tier": "alts", "symbols": ["BINANCE:BTCUSDT", "BINANCE:ETHUSDT", "BINANCE:SOLUSDT"],
            "timeframe": "1d", "start": "2018-01-01", "end": None,
            "long": {"rules": rules} if d == 1 else None, "short": {"rules": rules} if d == -1 else None,
            "exit": ex, "risk": {"initial_equity": 10000, "risk_per_trade_pct": 1.0, "max_position_pct": 20},
            "costs": "market"}
    return yaml.safe_dump(spec, sort_keys=False, width=200)
