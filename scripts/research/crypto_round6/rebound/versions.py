"""Rebound search: version dict -> signals -> trades. A version:
  uni   'top40'|'top100'|'top150'|'top250'|'perp'          point-in-time membership of the entry bar's month
  qv    min mean daily USDT volume over the prior 30 bars (liquidity floor), 0 = none
  trig  [(feat, op, thr), ...]     all must hold on the signal bar (bar close; entry = next open)
  conf  [(feat, op, thr), ...], min  at least `min` of the confluences hold
  stop  ('low', k): close - low + k*ATR14 | ('atr', m): m*ATR14 | ('pct', p): p% of close   (distance from entry)
  xr    exit rule at the next open: None | ('sma', n) close >= sma_n | ('rsi', thr) rsi14 > thr
  ts    time stop bars | tgt None | ('atr', m) | ('rr', m) | man  exit.manage dict or None
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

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
        X = _P.X
        X["green"] = (X["close"] > X["open"]).astype(float)
        X["gap_dn"] = X["open"] / np.r_[np.nan, X["close"][:-1]] - 1
        X["uwick"] = (X["high"] - np.maximum(X["open"], X["close"])) / (X["high"] - X["low"])
    return _P


def cond(X: dict, c: tuple, ix: np.ndarray | None) -> np.ndarray:
    f, op, thr = c
    a = X[f] if ix is None else X[f][ix]
    return a < thr if op == "<" else a > thr


def rows(P: sim.Panel, uni: str, win: str, qv: float) -> np.ndarray:
    """Signal rows j whose entry bar j+1 is in the same listing, inside the universe's month and the window."""
    key = (uni, win, qv)
    if key not in _SUB:
        flag = P.X[uni]
        ok = flag & lib_window(P, win)
        nxt_ok = np.r_[ok[1:], False]
        m = nxt_ok & ~P.is_last
        if qv:
            m &= P.X["qv30"] >= qv
        _SUB[key] = np.flatnonzero(m)
    return _SUB[key]


def lib_window(P: sim.Panel, win: str) -> np.ndarray:
    return {"train": P.in_train, "val": P.in_val, "all": P.in_train | P.in_val, "full": np.ones(P.n, bool)}[win]


def exit_arrays(P: sim.Panel, v: dict) -> tuple[np.ndarray | None, np.ndarray | None]:
    xr = v.get("xr")
    key = ("xr", xr, v.get("side"))
    if key not in _XL:
        X = P.X
        if xr is None:
            _XL[key] = None
        elif xr[0] == "sma":
            _XL[key] = (X["close"] <= X[f"sma{xr[1]}"]) if v.get("side") == "short" else (X["close"] >= X[f"sma{xr[1]}"])
        elif xr[0] == "rsi":
            _XL[key] = X["rsi14"] > xr[1]
        else:
            raise ValueError(xr)
    early = None
    te = (v.get("man") or {}).get("take_early")
    if te:
        ekey = ("early", te["rule"])
        if ekey not in _XL:
            _XL[ekey] = cond(P.X, te["rule"], None)
        early = _XL[ekey]
    return _XL[key], early


def stop_dist(P: sim.Panel, v: dict, ix: np.ndarray) -> np.ndarray:
    kind, val = v["stop"]
    X = P.X
    if kind == "low":
        return np.abs(X["close"][ix] - X["low"][ix] + val * X["atr14"][ix])
    if kind == "high":   # short: distance above the signal close to the day's high, plus val ATR
        return np.abs(X["high"][ix] - X["close"][ix] + val * X["atr14"][ix])
    if kind == "atr":
        return val * X["atr14"][ix]
    return X["close"][ix] * val / 100


def signals(P: sim.Panel, v: dict, win: str, engine_equiv: bool = False) -> np.ndarray:
    ix = rows(P, "perp" if False else v["uni"], win, v.get("qv", 0.0)) if not engine_equiv else np.flatnonzero(~P.is_last)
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
    fn = sim.simulate_short if v.get("side") == "short" else sim.simulate
    out = fn(P, sig, sd, xl, v["ts"], v.get("man"), early, target, cm)
    sd[sig] = np.nan
    return out
