"""Round 7 relative search: version dict -> signals -> trades. A version (JSON-safe, lists not tuples):
  side  'long' | 'short'
  uni   'top40'|'top100'|'top150'|'top250'|'perp'   point-in-time membership of the entry bar's month
  qv    min mean daily USDT volume over the prior 30 bars, 0 = none
  trig  [[feat, op, thr], ...]   all must hold on the signal bar (bar close; entry = next open)
  conf  [[feat, op, thr], ...], min   at least `min` of the confluences hold
  stop  ['atr', m] | ['pct', p] | ['low', k] (close - low + k ATR) | ['high', k] (shorts)   distance from the entry
  xr    None | ['f', feat, op, thr] | ['sma', n]    exit at the next open when true on the prior close
  ts    time stop bars | tgt None | ['rr', m] | ['atr', m] | man  exit.manage dict or None
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402
import sim  # noqa: E402

_P: sim.Panel | None = None
_SUB: dict[tuple, np.ndarray] = {}
_XL: dict[tuple, np.ndarray] = {}
_BUF: dict[str, np.ndarray] = {}


def panel() -> sim.Panel:
    global _P
    if _P is None:
        _P = sim.Panel()
    return _P


def cond(X: dict, c, ix: np.ndarray | None) -> np.ndarray:
    f, op, thr = c
    a = X[f] if ix is None else X[f][ix]
    return a < thr if op == "<" else a > thr


def lib_window(P: sim.Panel, win: str) -> np.ndarray:
    return {"train": P.in_train, "val": P.in_val, "all": P.in_train | P.in_val, "full": np.ones(P.n, bool)}[win]


def rows(P: sim.Panel, uni: str, win: str, qv: float) -> np.ndarray:
    """Signal rows j whose entry bar j+1 is in the same listing, inside the universe's month and the window."""
    key = (uni, win, qv)
    if key not in _SUB:
        ok = P.X[uni] & lib_window(P, win)
        m = np.r_[ok[1:], False] & ~P.is_last
        if qv:
            m &= P.X["qv30"] >= qv
        _SUB[key] = np.flatnonzero(m)
    return _SUB[key]


def exit_arrays(P: sim.Panel, v: dict):
    xr = v.get("xr")
    key = ("xr", tuple(xr) if xr else None, v["side"])
    if key not in _XL:
        X = P.X
        if xr is None:
            _XL[key] = None
        elif xr[0] == "sma":
            _XL[key] = (X["close"] <= X[f"sma{xr[1]}"]) if v["side"] == "short" else (X["close"] >= X[f"sma{xr[1]}"])
        else:
            _XL[key] = cond(X, xr[1:], None)
    return _XL[key], None


def stop_dist(P: sim.Panel, v: dict, ix: np.ndarray) -> np.ndarray:
    kind, val = v["stop"]
    X = P.X
    if kind == "low":
        return np.abs(X["close"][ix] - X["low"][ix] + val * X["atr14"][ix])
    if kind == "high":
        return np.abs(X["high"][ix] - X["close"][ix] + val * X["atr14"][ix])
    if kind == "atr":
        return val * X["atr14"][ix]
    return X["close"][ix] * val / 100


def signals(P: sim.Panel, v: dict, win: str, engine_equiv: bool = False) -> np.ndarray:
    ix = np.flatnonzero(~P.is_last) if engine_equiv else rows(P, v["uni"], win, v.get("qv", 0.0))
    X = P.X
    m = np.ones(len(ix), bool)
    for c in v["trig"]:
        m &= cond(X, c, ix)
    if v.get("conf"):
        s = np.zeros(len(ix), np.int16)
        for c in v["conf"]:
            s += cond(X, c, ix)
        m &= s >= v["min"]
    return ix[m]


def run(P: sim.Panel, v: dict, win: str, cm: float = 1.0, engine_equiv: bool = False) -> dict[str, np.ndarray]:
    sig = signals(P, v, win, engine_equiv)
    if len(sig) == 0:
        return {"i": np.zeros(0, np.int64), "k": np.zeros(0, np.int64), "r": np.zeros(0), "why": np.zeros(0, np.int8)}
    if "sd" not in _BUF:
        _BUF["sd"] = np.full(P.n, np.nan)
    sd = _BUF["sd"]
    sd[sig] = stop_dist(P, v, sig)
    xl, early = exit_arrays(P, v)
    tg = v.get("tgt")
    target = None if tg is None else {"type": tg[0], "value": tg[1]}
    fn = sim.simulate_short if v["side"] == "short" else sim.simulate
    out = fn(P, sig, sd, xl, v["ts"], v.get("man"), early, target, cm)
    sd[sig] = np.nan
    return out
