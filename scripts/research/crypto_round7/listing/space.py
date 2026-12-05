"""Version space of the listing search (young-coin shorts and longs) and the function that turns a version into signals,
stop distances and exits on the Panel. Every feature reads only bars closed at the signal bar; a window of n bars is NaN
(rule false) until the listing has n bars, as in the DSL, so every rule here is expressible with the DSL (the age clock
is the number of bars loaded: `sma(close, k) > 0` is true from the k-th bar, see `dsl_age` below).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

A_START = [0, 1, 2, 3, 4, 5, 7, 10, 14, 21, 30, 45, 60, 90, 120, 180, 270]
A_WIDTH = [0, 1, 2, 4, 7, 14, 30, 60, 120]
ROC_N = [1, 2, 3, 5, 7, 10, 14, 20, 30]
ROC_X = [5, 10, 20, 30, 50, 100]
OFF_N = [5, 10, 20, 30, 50]
OFF_Y = [0.05, 0.1, 0.2, 0.3, 0.5]
BTC = ["up200", "dn200", "up50", "dn50", "m20up", "m20dn", "crash7"]
TRIG = ["red", "green", "lower_close", "higher_close", "rvol_hi", "rvol_lo", "rsi_hi", "rsi_lo"]
STOP_PCT = [8, 10, 15, 20, 25, 30, 40, 50]
STOP_ATR = [1.5, 2, 3, 4, 5]
STOP_SW = [5, 10, 20]
SW_BUF = [0.0, 0.02, 0.05]
HOLD = [2, 3, 5, 7, 10, 14, 21, 30, 45, 60, 90]
TARGET = [None, None, None, ("rr", 2), ("rr", 3), ("rr", 4)]
MANAGED = [None, {"trail": {"length": 14, "mult": 3, "after_r": 1}},
           {"trail": {"length": 14, "mult": 2, "after_r": 2}},
           {"partials": [{"at_r": 1, "pct": 50}], "breakeven_at_r": 1},
           {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]},
           {"partials": [{"at_r": 2, "pct": 50}], "lock": [{"at_r": 2, "to_r": 1}]}]
MIN_DIST = 0.05      # stop distance never under 5% of the close (a tighter daily stop is noise)


def sample(rng: np.random.Generator, side: int) -> dict:
    v: dict = {"side": side, "clock": str(rng.choice(["spot", "perp"])), "a": int(rng.choice(A_START)),
               "w": int(rng.choice(A_WIDTH))}
    if rng.random() < 0.35:
        v["roc"] = [int(rng.choice(ROC_N)), str(rng.choice([">", "<"])), float(rng.choice(ROC_X))]
    if rng.random() < 0.3:
        v["off"] = [int(rng.choice(OFF_N)), float(rng.choice(OFF_Y)), str(rng.choice(["below", "near"]))]
    if rng.random() < 0.4:
        v["btc"] = str(rng.choice(BTC))
    if rng.random() < 0.3:
        v["trig"] = str(rng.choice(TRIG))
    k = rng.random()
    if k < 0.45:
        v["stop"] = ["pct", float(rng.choice(STOP_PCT))]
    elif k < 0.7:
        v["stop"] = ["atr", float(rng.choice(STOP_ATR))]
    else:
        v["stop"] = ["swing", int(rng.choice(STOP_SW)), float(rng.choice(SW_BUF))]
    v["hold"] = int(rng.choice(HOLD))
    t = TARGET[int(rng.integers(len(TARGET)))]
    v["tgt"] = list(t) if t else None
    return v


def with_man(v: dict, m: dict | None) -> dict:
    return {**v, "man": m}


def signals(P, v: dict) -> tuple[np.ndarray, np.ndarray]:
    """(flat signal indices, stop distance per row) of a version over the whole panel."""
    X = P.X
    age = P.age_p if v["clock"] == "perp" else P.age.astype(float)
    m = P.perp_ok & (age >= v["a"]) & (age <= v["a"] + v["w"])
    c = X["c"]
    side = v["side"]
    if "roc" in v:
        n, op, x = v["roc"]
        r = X[f"roc{n}"]
        m &= (r > x) if op == ">" else (r < -x)
    if "off" in v:
        n, y, kind = v["off"]
        hh = X[f"hh{n}"]
        m &= (c <= hh * (1 - y)) if kind == "below" else (c >= hh * (1 - y))
    if "btc" in v:
        b = v["btc"]
        m &= {"up200": X["b_up200"] == 1, "dn200": X["b_up200"] == 0, "up50": X["b_up50"] == 1, "dn50": X["b_up50"] == 0,
              "m20up": X["b_roc20"] > 0, "m20dn": X["b_roc20"] < 0, "crash7": X["b_roc7"] < -8}[b]
    if "trig" in v:
        t = v["trig"]
        prevc = np.r_[np.nan, c[:-1]]
        m &= {"red": c < X["o"], "green": c > X["o"], "lower_close": c < prevc, "higher_close": c > prevc,
              "rvol_hi": X["rvol10"] > 1.5, "rvol_lo": X["rvol10"] < 1.0, "rsi_hi": X["rsi14"] > 70,
              "rsi_lo": X["rsi14"] < 30}[t]
    kind = v["stop"][0]
    if kind == "pct":
        dist = v["stop"][1] / 100 * c
    elif kind == "atr":
        dist = v["stop"][1] * X["atr14"]
    else:
        n, buf = v["stop"][1], v["stop"][2]
        with np.errstate(invalid="ignore"):
            dist = (X[f"hh{n}"] - c + buf * c) if side == -1 else (c - X[f"ll{n}"] + buf * c)
    dist = np.maximum(dist, MIN_DIST * c)          # NaN stays NaN (ATR before 14 bars): no trade
    ok = m & np.isfinite(dist) & (dist > 0)
    return np.flatnonzero(ok), dist
